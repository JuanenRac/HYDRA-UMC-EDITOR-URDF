# =============================================================================
# HYDRA-UMC EDITOR-URDF - urdf/dof.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
#
# DOF counting and feasibility validation against HYDRA-UMC-STUDIO's own
# real, current support - the automated version of the exact judgment
# call this ecosystem's own sessions made by hand for every robot added
# to STUDIO's catalog so far: STUDIO models 3, 4, 5, and 6-DOF serial
# chains (src/store.tsx's own RobotState.joints is a fixed j1..j6 map;
# see that project's own kinematics code for the real, current ceiling)
# - a handful of real, license-clear candidate arms researched during
# that work were 7/8/9-DOF and were discarded for exactly this reason,
# not hypothetically. MIN/MAX_SUPPORTED_DOF below is this app's own single
# source of truth for that number - if STUDIO's own real ceiling changes
# later, update it HERE, not by re-deriving the number from scratch again.
# =============================================================================
from __future__ import annotations

from dataclasses import dataclass, field

from hydra_editor_urdf.models import JointType, Robot
from hydra_editor_urdf.finite import is_finite

MIN_SUPPORTED_DOF = 3
MAX_SUPPORTED_DOF = 6

# Joint types HYDRA-UMC-STUDIO's own kinematics has no representation for
# at all today, regardless of how many of them a chain has - a single
# FLOATING or PLANAR joint anywhere in the chain makes the whole robot
# infeasible the same way too many/too few revolute/prismatic joints does,
# since STUDIO's own joint model has no concept of either.
UNSUPPORTED_JOINT_TYPES = (JointType.FLOATING, JointType.PLANAR)


@dataclass
class DofReport:
    """Everything ui/panels/dof_panel.py needs to render the feasibility
    verdict in one pass, without re-walking the tree itself."""

    dof_count: int
    movable_joint_names: list[str] = field(default_factory=list)
    unsupported_joint_names: list[str] = field(default_factory=list)  # FLOATING/PLANAR found, by name
    is_feasible: bool = False
    reasons: list[str] = field(default_factory=list)  # human-readable, one entry per problem found - empty iff is_feasible
    # None if the tree has no single root (broken/forked/cyclic parent-
    # child graph) - see models.Robot.root_link_name() for the exact rule.
    root_link_name: str | None = None
    orphan_link_names: list[str] = field(default_factory=list)  # links reachable from no joint at all
    disconnected_link_names: list[str] = field(default_factory=list)  # a real chain of >1 link, but reachable from no root
    multi_parent_link_names: list[str] = field(default_factory=list)  # appear as <child> of >1 <joint> - invalid per the URDF spec (a link has at most one parent)
    unknown_link_names: list[str] = field(default_factory=list)  # named as a joint's parent/child but no <link> with that name exists at all
    # Things worth knowing that do not make the robot infeasible (a joint whose range is a single point can never
    # move, for one); shown after the reasons and never counted in `is_feasible`.
    warnings: list[str] = field(default_factory=list)
    locked_joint_names: list[str] = field(default_factory=list)  # REVOLUTE/PRISMATIC with lower == upper
    follower_joint_names: list[str] = field(default_factory=list)  # joints with <mimic>: they follow another and are not a DOF


def issue_lines(report: DofReport, warning_prefix: str, nothing: str) -> list[str]:
    """The lines the DOF screen lists: the reasons the robot is not feasible, then the warnings (each with
    `warning_prefix`), or `nothing` when there is neither."""
    lines = list(report.reasons) + [warning_prefix + warning for warning in report.warnings]
    return lines or [nothing]


def _reachable_from(robot: Robot, root: str) -> set[str]:
    reachable = {root}
    frontier = [root]
    by_parent = robot.joints_by_parent()
    while frontier:
        current = frontier.pop()
        for joint in by_parent.get(current, []):
            if joint.child not in reachable:
                reachable.add(joint.child)
                frontier.append(joint.child)
    return reachable


def validate(robot: Robot) -> DofReport:
    all_movable = robot.movable_joints()
    # A joint that follows another (<mimic>) is not a degree of freedom of its own: counting it made a 5-DOF arm with a mimic joint
    # look like a 6-DOF one.
    movable = [j for j in all_movable if j.mimic_of is None]
    followers = [j for j in all_movable if j.mimic_of is not None]
    unsupported = [j.name for j in robot.joints.values() if j.type in UNSUPPORTED_JOINT_TYPES]
    root = robot.root_link_name()

    reasons: list[str] = []

    # A joint's own <parent>/<child> naming a link that has no
    # matching <link> element at all (a real typo, or a link deleted
    # without updating the joints pointing at it) used to get a "viable"
    # verdict. root_link_name()/_reachable_from() below only ever walk
    # names already present in robot.links, so a fictitious child name
    # just gets silently added to the "reachable" set (see
    # _reachable_from()) without ever being checked against a real link
    # - it never shows up in disconnected/orphan/multi_parent either,
    # since all three also only iterate robot.links. Checked here, first
    # and independently of every other structural check, since it can
    # otherwise stay completely invisible when the rest of the tree
    # happens to look fine.
    unknown_links = sorted(
        {j.parent for j in robot.joints.values() if j.parent not in robot.links}
        | {j.child for j in robot.joints.values() if j.child not in robot.links}
    )
    if unknown_links:
        reasons.append(
            f"{len(unknown_links)} link name(s) are referenced by a joint's parent/child but have no matching "
            f"<link> element at all: {', '.join(unknown_links)}."
        )

    if root is None:
        child_names = {j.child for j in robot.joints.values()}
        candidate_roots = [name for name in robot.links if name not in child_names]
        if len(candidate_roots) == 0:
            reasons.append("No root link found - every link is some joint's child (the parent/child graph has a cycle, or references a link that doesn't exist).")
        else:
            reasons.append(f"Found {len(candidate_roots)} candidate root links ({', '.join(candidate_roots)}) - a URDF must have exactly one, this looks like more than one disconnected tree.")

    reachable = _reachable_from(robot, root) if root is not None else set()
    disconnected = sorted(set(robot.links) - reachable) if root is not None else []
    # A link with no visual/collision geometry at all AND not referenced
    # by any joint as parent or child is very likely leftover/unused, not
    # a real modeling error - reported separately from "disconnected"
    # (which implies it WAS meant to be part of the chain but the joint
    # linking it in is missing/broken).
    referenced = {j.parent for j in robot.joints.values()} | {j.child for j in robot.joints.values()}
    orphans = sorted(name for name in robot.links if name not in referenced and name != root)

    if disconnected:
        reasons.append(f"{len(disconnected)} link(s) not reachable from the root link by any joint chain: {', '.join(disconnected)}.")

    # The URDF spec requires a link to be the <child> of at most one
    # <joint> (it's a tree, every node has one parent). A link that's the
    # child of two-or-more joints doesn't crash render/kinematics.py's own
    # compute_link_world_transforms() - it just lets whichever joint gets
    # processed last silently "win" that link's world transform, with no
    # signal to the operator that the URDF is structurally invalid.
    child_joint_counts: dict[str, int] = {}
    for joint in robot.joints.values():
        child_joint_counts[joint.child] = child_joint_counts.get(joint.child, 0) + 1
    multi_parent = sorted(name for name, count in child_joint_counts.items() if count > 1)

    if multi_parent:
        reasons.append(
            f"{len(multi_parent)} link(s) are the <child> of more than one <joint> - invalid per the URDF spec "
            f"(a link may have at most one parent joint): {', '.join(multi_parent)}."
        )

    if unsupported:
        reasons.append(
            f"{len(unsupported)} joint(s) use a type HYDRA-UMC-STUDIO's kinematics doesn't support at all "
            f"(FLOATING/PLANAR): {', '.join(unsupported)}."
        )

    dof_count = len(movable)
    if dof_count < MIN_SUPPORTED_DOF:
        reasons.append(f"{dof_count} DOF is below HYDRA-UMC-STUDIO's supported range ({MIN_SUPPORTED_DOF}-{MAX_SUPPORTED_DOF} DOF).")
    elif dof_count > MAX_SUPPORTED_DOF:
        reasons.append(
            f"{dof_count} DOF exceeds HYDRA-UMC-STUDIO's supported range ({MIN_SUPPORTED_DOF}-{MAX_SUPPORTED_DOF} DOF) - "
            f"this is the same reason several real 7/8/9-DOF candidate arms were discarded from STUDIO's catalog in the past."
        )

    for joint in all_movable:
        if joint.type != JointType.CONTINUOUS and joint.limit is None:
            reasons.append(f"Joint {joint.name!r} ({joint.type.value}) has no <limit> - required by the URDF spec for anything but a CONTINUOUS joint.")
        # An inverted range (lower > upper) is not a finiteness
        # problem (parser.py's own equivalent fix already rejects NaN/inf), but
        # it is just as physically meaningless - no real joint position
        # exists between two bounds that don't overlap - and was
        # previously never checked at all here.
        elif joint.limit is not None and not all(
            is_finite(v) for v in (joint.limit.lower, joint.limit.upper, joint.limit.effort, joint.limit.velocity)
        ):
            reasons.append(f"Joint {joint.name!r} has a <limit> with a value that is not a finite number.")
        elif joint.limit is not None and joint.limit.lower > joint.limit.upper:
            reasons.append(
                f"Joint {joint.name!r} has an invalid <limit>: lower ({joint.limit.lower}) is greater than "
                f"upper ({joint.limit.upper})."
            )

    # BUG: a link's <inertial><mass value="..."/> was
    # parsed as a plain float (urdf/parser.py's own _parse_inertial())
    # with no check anywhere in this file that it's non-negative. A
    # negative mass isn't just physically meaningless - real ROS tooling
    # built on top of a URDF (robot_state_publisher, MoveIt, Gazebo/
    # ros2_control's own inertia-based dynamics) either rejects it
    # outright or produces silently-wrong dynamics (a negative mass
    # flips the sign of every inertial force term downstream), so an
    # operator re-exporting a URDF that came in with one would hand
    # HYDRA-UMC-STUDIO's own catalog a file that's broken for any real
    # ROS consumer even though this app's own viewport (which never
    # reads Inertial at all - see render/viewport.py) shows nothing
    # wrong. Reported the same way every other structural issue here is
    # (a reason string, not an exception) - this app has no inertial
    # editor yet, so the only way this fires is a source URDF that
    # already shipped a bad value; nothing about this app's own editing
    # features can introduce one.
    negative_mass_links = sorted(
        link.name for link in robot.links.values() if link.inertial is not None and link.inertial.mass < 0.0
    )
    if negative_mass_links:
        reasons.append(
            f"{len(negative_mass_links)} link(s) have a negative <inertial><mass>, which is physically invalid and "
            f"breaks real ROS consumers (robot_state_publisher/Gazebo/MoveIt): {', '.join(negative_mass_links)}."
        )

    # A REVOLUTE/PRISMATIC joint with lower == upper is accepted (it is a valid, if odd, URDF) but it can never move:
    # a slider over it has no span and a scale that depends on it degenerates. Said as a warning, never a refusal.
    locked = [
        j.name
        for j in movable
        if j.type != JointType.CONTINUOUS
        and j.limit is not None
        and all(is_finite(v) for v in (j.limit.lower, j.limit.upper))
        and j.limit.lower == j.limit.upper
    ]
    warnings = [
        f"Joint {name!r} has lower equal to upper in its <limit>: it can never move (it counts as a DOF but behaves as a fixed joint)."
        for name in locked
    ]
    for joint in followers:
        warnings.append(
            f"Joint {joint.name!r} follows {joint.mimic_of!r} (<mimic>): it is not counted as a degree of freedom, and this editor does not "
            f"keep the element, so the follower is written back without it."
        )
    for element, count in sorted(robot.dropped_elements.items()):
        if element == "<joint><mimic>":
            continue  # said above, per joint
        warnings.append(
            f"The file has {count} {element} element(s) that this editor does not keep: saving or sending the model leaves them out."
        )

    return DofReport(
        dof_count=dof_count,
        warnings=warnings,
        locked_joint_names=locked,
        movable_joint_names=[j.name for j in movable],
        follower_joint_names=[j.name for j in followers],
        unsupported_joint_names=unsupported,
        is_feasible=not reasons,
        reasons=reasons,
        root_link_name=root,
        orphan_link_names=orphans,
        disconnected_link_names=disconnected,
        multi_parent_link_names=multi_parent,
        unknown_link_names=unknown_links,
    )
