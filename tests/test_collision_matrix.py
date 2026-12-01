# =============================================================================
# HYDRA-UMC EDITOR-URDF - tests/test_collision_matrix.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
#
# The matrix of self-collisions: the pairs a planner may skip, and the check of a matrix written by hand.
# =============================================================================
from __future__ import annotations

import json
from pathlib import Path

import pytest

from hydra_editor_urdf.app import EditorController
from hydra_editor_urdf.models import Joint, JointType, Origin
from hydra_editor_urdf.urdf.collision_matrix import (
    generate_collision_matrix,
    matrix_to_dict,
    matrix_warnings,
    pairs_from_dict,
    verify_collision_matrix,
)
from tests.test_editor_checks import _arm, _box_link

P = frozenset


def _swinging_arm():
    """base -j1-> a ; b hangs from a 0.3 m aside; c hangs from base and waits where b arrives when j1 turns; d is far from everything."""
    robot = _arm(second_offset=0.0)
    robot.joints["j2"].origin = Origin(xyz=(0.0, 0.3, 0.0))
    robot.joints["j3"].origin = Origin(xyz=(-0.25, 0.15, 0.5))
    robot.links["d"] = _box_link("d")
    robot.joints["j4"] = Joint("j4", JointType.FIXED, "base", "d", Origin(xyz=(5.0, 5.0, 0.0)))
    return robot


def test_linked_links_are_adjacent_and_far_links_never_collide() -> None:
    matrix = generate_collision_matrix(_swinging_arm())
    assert P(("base", "a")) in matrix.adjacent and P(("a", "b")) in matrix.adjacent
    assert P(("a", "d")) in matrix.never and P(("b", "d")) in matrix.never
    assert P(("b", "c")) in matrix.sometimes  # they meet only while j1 turns
    assert P(("b", "c")) not in matrix.never and P(("b", "c")) not in matrix.disabled()


def test_links_that_overlap_at_home_are_always_and_are_not_skipped() -> None:
    matrix = generate_collision_matrix(_arm(second_offset=0.05))
    assert P(("a", "c")) in matrix.always
    assert P(("a", "c")) not in matrix.disabled()


def test_the_matrix_is_deterministic_and_the_seed_is_recorded() -> None:
    robot = _swinging_arm()
    first = matrix_to_dict(generate_collision_matrix(robot, samples=50, seed=7))
    again = matrix_to_dict(generate_collision_matrix(robot, samples=50, seed=7))
    assert first == again and first["seed"] == 7 and first["samples"] == 50 and first["schema_version"] == 1


def test_a_hostile_number_of_samples_is_clamped_and_never_crashes() -> None:
    robot = _swinging_arm()
    assert generate_collision_matrix(robot, samples=-5).samples == 0
    assert generate_collision_matrix(robot, samples=3, tolerance=float("nan")).samples == 3


def test_a_robot_with_one_link_has_no_pairs() -> None:
    robot = _arm(second_offset=2.0)
    for name in ("a", "b", "c"):
        robot.links.pop(name)
        for joint in [j for j in robot.joints.values() if name in (j.parent, j.child)]:
            robot.joints.pop(joint.name)
    matrix = generate_collision_matrix(robot)
    assert matrix.adjacent == set() and matrix.never == set() and matrix.always == set()


def test_the_written_file_round_trips_into_the_skipped_pairs() -> None:
    matrix = generate_collision_matrix(_swinging_arm())
    data = json.loads(json.dumps(matrix_to_dict(matrix)))
    assert pairs_from_dict(data) == matrix.disabled()


def test_a_clean_matrix_passes_its_own_check() -> None:
    robot = _swinging_arm()
    matrix = generate_collision_matrix(robot)
    assert verify_collision_matrix(robot, matrix.disabled()) == []


def test_skipping_a_pair_that_collides_is_reported() -> None:
    robot = _swinging_arm()
    disabled = generate_collision_matrix(robot).disabled() | {P(("b", "c"))}
    issues = verify_collision_matrix(robot, disabled)
    assert [(i.kind, i.link_a, i.link_b) for i in issues] == [("skipped_but_collides", "b", "c")]
    assert "overlap" in matrix_warnings(issues)[0]


def test_an_unknown_link_and_a_missing_adjacent_pair_are_reported() -> None:
    robot = _swinging_arm()
    disabled = (generate_collision_matrix(robot).disabled() - {P(("base", "a"))}) | {P(("a", "ghost"))}
    kinds = {(i.kind, i.link_a, i.link_b) for i in verify_collision_matrix(robot, disabled)}
    assert ("unknown_link", "a", "ghost") in kinds and ("adjacent_not_listed", "a", "base") in kinds


def test_a_false_self_collision_at_home_is_reported_when_not_skipped() -> None:
    robot = _arm(second_offset=0.05)
    issues = verify_collision_matrix(robot, generate_collision_matrix(robot).disabled())
    assert [(i.kind, i.link_a, i.link_b) for i in issues] == [("always_colliding", "a", "c")]


@pytest.mark.parametrize(
    "bad",
    [[], {"schema_version": 2, "disabled_pairs": []}, {"schema_version": 1}, {"schema_version": 1, "disabled_pairs": [{"link1": "a"}]},
     {"schema_version": 1, "disabled_pairs": [{"link1": "a", "link2": "a"}]}, {"schema_version": 1, "disabled_pairs": ["a b"]}],
)
def test_a_malformed_matrix_file_is_refused_not_guessed(bad: object) -> None:
    with pytest.raises(ValueError):
        pairs_from_dict(bad)


# --- the switch in the configuration ---------------------------------------------------------------------------------


def _controller(monkeypatch: pytest.MonkeyPatch, config: dict) -> EditorController:
    monkeypatch.setattr("hydra_editor_urdf.i18n.load_config", lambda: config)
    return EditorController()


def test_the_check_is_off_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    controller = _controller(monkeypatch, {})
    assert not any("Collision matrix" in w for w in controller._report(_arm(second_offset=0.05)).warnings)


def test_with_the_switch_on_and_no_file_only_the_home_pose_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    controller = _controller(monkeypatch, {"collision_matrix_check": True})
    lines = [w for w in controller._report(_arm(second_offset=0.05)).warnings if "Collision matrix" in w]
    assert len(lines) == 1 and "always_colliding" in lines[0]


def test_with_a_file_it_is_checked_and_a_broken_file_is_one_warning(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    robot = _swinging_arm()
    good = tmp_path / "m.json"
    good.write_text(json.dumps(matrix_to_dict(generate_collision_matrix(robot))), encoding="utf-8")
    controller = _controller(monkeypatch, {"collision_matrix_check": True, "collision_matrix_file": str(good)})
    assert [w for w in controller._report(robot).warnings if "Collision matrix" in w] == []
    broken = tmp_path / "bad.json"
    broken.write_text("{not json", encoding="utf-8")
    controller = _controller(monkeypatch, {"collision_matrix_check": True, "collision_matrix_file": str(broken)})
    lines = [w for w in controller._report(robot).warnings if "Collision matrix" in w]
    assert len(lines) == 1 and "cannot be used" in lines[0]
    missing = _controller(monkeypatch, {"collision_matrix_check": True, "collision_matrix_file": str(tmp_path / "none.json")})
    assert any("cannot be used" in w for w in missing._report(robot).warnings)
