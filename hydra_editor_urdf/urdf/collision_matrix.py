# =============================================================================
# HYDRA-UMC EDITOR-URDF - urdf/collision_matrix.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The matrix of self-collisions: which pairs of links may be left out of a collision check, and a check of a matrix somebody wrote.

A planner that checks every pair of links against every other wastes time on pairs that cannot touch, and one that skips a pair
that CAN touch lets the arm hit itself. This module builds the list of pairs that are safe to skip and checks a list that
was written by hand (or by another tool) against the model.

- ``adjacent``: two links joined by a joint. They touch by design.
- ``never``: not joined, and their boxes did not overlap in any of the sampled poses (the home pose, every joint at each end of
  its range, and ``samples`` random poses from a fixed seed). A sample cannot prove a negative, so this is a proposal; the boxes
  contain the real shapes (see ``self_collision.py``), so a near miss is counted as an overlap and a real overlap is not missed
  in a sampled pose.
- ``always``: not joined and overlapping in the home pose. This is usually a false self-collision (a link modelled too fat, two
  boxes that share a corner): the check should be fixed or the pair allowed on purpose, never left to stop every plan.

Nothing is written and nothing is refused: the result is data and warnings.
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from hydra_editor_urdf.models import Robot
from hydra_editor_urdf.render.kinematics import default_joint_values, jog_range
from hydra_editor_urdf.urdf.self_collision import DEFAULT_TOLERANCE, _adjacent_pairs, _colliding, link_local_boxes
from hydra_editor_urdf.finite import is_finite

DEFAULT_SAMPLES = 200
MAX_SAMPLES = 5000
SCHEMA_VERSION = 1

Pair = frozenset  # frozenset[str] of two link names


@dataclass
class CollisionMatrix:
    links: tuple[str, ...]
    adjacent: set[Pair] = field(default_factory=set)
    never: set[Pair] = field(default_factory=set)
    always: set[Pair] = field(default_factory=set)
    sometimes: set[Pair] = field(default_factory=set)  # overlapped in some sampled pose but not at home: keep checking these
    samples: int = 0
    seed: int = 0

    def disabled(self) -> set[Pair]:
        """The pairs a planner may skip: the adjacent ones and the ones that never overlapped."""
        return self.adjacent | self.never


@dataclass(frozen=True)
class MatrixIssue:
    kind: str  # unknown_link | skipped_but_collides | always_colliding | adjacent_not_listed
    link_a: str
    link_b: str
    detail: str


def _pair_key(pair: Pair) -> tuple[str, str]:
    a, b = sorted(pair)
    return a, b


def _poses(robot: Robot, samples: int, seed: int) -> list[dict[str, float]]:
    home = default_joint_values(robot)
    joints = list(robot.movable_joints())
    poses = [home]
    for pick in (0, 1):  # every joint at its lower end, then every joint at its upper end
        pose = dict(home)
        for joint in joints:
            pose[joint.name] = jog_range(joint)[pick]
        poses.append(pose)
    rng = random.Random(seed)
    for _ in range(samples):
        pose = dict(home)
        for joint in joints:
            lower, upper = jog_range(joint)
            pose[joint.name] = rng.uniform(lower, upper)
        poses.append(pose)
    return poses


def generate_collision_matrix(
    robot: Robot,
    resolver: Callable[[str], "Path | None"] | None = None,
    samples: int = DEFAULT_SAMPLES,
    seed: int = 0,
    tolerance: float = DEFAULT_TOLERANCE,
) -> CollisionMatrix:
    """Classifies every pair of links that have geometry. Deterministic: the same robot, samples and seed give the same matrix."""
    if not is_finite(tolerance) or tolerance < 0:
        tolerance = DEFAULT_TOLERANCE
    samples = max(0, min(MAX_SAMPLES, int(samples)))
    local = link_local_boxes(robot, resolver)
    names = tuple(sorted(local))
    adjacent_all = _adjacent_pairs(robot)
    matrix = CollisionMatrix(links=names, samples=samples, seed=seed)
    all_pairs = {frozenset(p) for p in itertools.combinations(names, 2)}
    matrix.adjacent = {p for p in all_pairs if p in adjacent_all}
    candidates = all_pairs - matrix.adjacent
    touched: set[Pair] = set()
    for index, pose in enumerate(_poses(robot, samples, seed)):
        found = set(_colliding(robot, local, pose, tolerance, adjacent_all))
        touched |= found
        if index == 0:
            matrix.always = found
    matrix.sometimes = touched - matrix.always
    matrix.never = candidates - touched
    return matrix


def matrix_to_dict(matrix: CollisionMatrix) -> dict:
    """A plain structure for a JSON file: the pairs a planner may skip, with the reason, and how the proposal was made."""

    def rows(pairs: set[Pair], reason: str) -> list[dict]:
        return [{"link1": a, "link2": b, "reason": reason} for a, b in sorted(_pair_key(p) for p in pairs)]

    return {
        "schema_version": SCHEMA_VERSION,
        "samples": matrix.samples,
        "seed": matrix.seed,
        "disabled_pairs": rows(matrix.adjacent, "adjacent") + rows(matrix.never, "never"),
        "always_colliding": rows(matrix.always, "always"),
        "check_always": rows(matrix.sometimes, "sometimes"),
    }


def pairs_from_dict(data: object) -> set[Pair]:
    """The pairs of ``disabled_pairs`` of a file. Anything that is not the expected shape raises ValueError (nothing is guessed)."""
    if not isinstance(data, dict):
        raise ValueError("a collision matrix must be an object")
    version = data.get("schema_version")
    if version != SCHEMA_VERSION:
        raise ValueError(f"unsupported collision matrix schema_version {version!r}")
    rows = data.get("disabled_pairs")
    if not isinstance(rows, list):
        raise ValueError("disabled_pairs must be a list")
    pairs: set[Pair] = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("link1"), str) or not isinstance(row.get("link2"), str):
            raise ValueError(f"a disabled pair needs link1 and link2 as text, got {row!r}")
        if row["link1"] == row["link2"]:
            raise ValueError(f"a link cannot be paired with itself: {row['link1']!r}")
        pairs.add(frozenset((row["link1"], row["link2"])))
    return pairs


def verify_collision_matrix(
    robot: Robot,
    disabled: set[Pair],
    resolver: Callable[[str], "Path | None"] | None = None,
    samples: int = DEFAULT_SAMPLES,
    seed: int = 0,
    tolerance: float = DEFAULT_TOLERANCE,
) -> list[MatrixIssue]:
    """Checks a list of skipped pairs against the model.

    - ``unknown_link``: a pair names a link the robot does not have (typo, or a matrix of another robot).
    - ``skipped_but_collides``: a pair that is skipped overlaps in a sampled pose. This is the dangerous one: the plan would let
      the arm hit itself. Adjacent pairs are not reported (they touch by design).
    - ``always_colliding``: a pair that overlaps in the home pose and is not skipped: likely a false self-collision.
    - ``adjacent_not_listed``: two linked links that the matrix does not skip, so a planner would refuse every pose.
    """
    issues: list[MatrixIssue] = []
    known = set(robot.links)
    for pair in sorted(disabled, key=_pair_key):
        a, b = _pair_key(pair)
        for name in (a, b):
            if name not in known:
                issues.append(MatrixIssue("unknown_link", a, b, f"the robot has no link {name!r}"))
    fresh = generate_collision_matrix(robot, resolver, samples, seed, tolerance)
    for pair in sorted(disabled & (fresh.sometimes | fresh.always), key=_pair_key):
        a, b = _pair_key(pair)
        where = "in the home pose" if pair in fresh.always else "in a sampled pose"
        issues.append(MatrixIssue("skipped_but_collides", a, b, f"skipped, but the boxes of the two links overlap {where}"))
    for pair in sorted(fresh.always - disabled, key=_pair_key):
        a, b = _pair_key(pair)
        issues.append(MatrixIssue("always_colliding", a, b, "the boxes overlap in the home pose: a false self-collision or a link modelled too large"))
    for pair in sorted(fresh.adjacent - disabled, key=_pair_key):
        a, b = _pair_key(pair)
        issues.append(MatrixIssue("adjacent_not_listed", a, b, "joined by a joint, so they touch by design; they should be skipped"))
    return issues


def matrix_warnings(issues: list[MatrixIssue]) -> list[str]:
    return [f"Collision matrix: links {i.link_a!r} and {i.link_b!r}: {i.detail} ({i.kind})." for i in issues]
