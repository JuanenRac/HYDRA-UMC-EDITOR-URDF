# =============================================================================
# HYDRA-UMC EDITOR-URDF - tests/test_self_collision_edges.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
#
# The boxes of every kind of geometry, the options of the check and the words of its warnings.
# =============================================================================
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from hydra_editor_urdf.models import (
    BoxGeometry,
    Collision,
    CylinderGeometry,
    Joint,
    JointLimit,
    JointType,
    Link,
    MeshGeometry,
    Origin,
    Robot,
    SphereGeometry,
    Visual,
)
from hydra_editor_urdf.urdf import self_collision as sc
from hydra_editor_urdf.urdf.self_collision import SelfCollision, collision_warnings, find_self_collisions, link_local_boxes


def span(corners: np.ndarray) -> tuple[list[float], list[float]]:
    return [float(v) for v in corners.min(axis=0)], [float(v) for v in corners.max(axis=0)]


def test_every_kind_of_geometry_has_a_box_that_contains_it() -> None:
    robot = Robot(name="r")
    robot.links["box"] = Link("box", collisions=[Collision(geometry=BoxGeometry(size=(2.0, 4.0, 6.0)))])
    robot.links["cyl"] = Link("cyl", collisions=[Collision(geometry=CylinderGeometry(radius=1.0, length=3.0))])
    robot.links["sph"] = Link("sph", collisions=[Collision(geometry=SphereGeometry(radius=0.5))])
    robot.links["none"] = Link("none")
    boxes = link_local_boxes(robot)
    assert sorted(boxes) == ["box", "cyl", "sph"]
    assert span(boxes["box"]) == ([-1.0, -2.0, -3.0], [1.0, 2.0, 3.0])
    assert span(boxes["cyl"]) == ([-1.0, -1.0, -1.5], [1.0, 1.0, 1.5])
    assert span(boxes["sph"]) == ([-0.5] * 3, [0.5] * 3)
    assert all(len(corners) == 8 for corners in boxes.values())


def test_a_geometry_that_is_not_finite_or_not_known_has_no_box() -> None:
    robot = Robot(name="r")
    robot.links["nan"] = Link("nan", collisions=[Collision(geometry=BoxGeometry(size=(float("nan"), 1.0, 1.0)))])
    robot.links["inf"] = Link("inf", collisions=[Collision(geometry=SphereGeometry(radius=float("inf")))])
    robot.links["odd"] = Link("odd", collisions=[Collision(geometry=object())])  # type: ignore[arg-type]
    assert link_local_boxes(robot) == {}


def test_the_collision_geometry_wins_over_the_visual_one_and_the_visual_is_the_fallback() -> None:
    robot = Robot(name="r")
    robot.links["both"] = Link("both", visuals=[Visual(geometry=BoxGeometry(size=(10, 10, 10)))], collisions=[Collision(geometry=BoxGeometry(size=(2, 2, 2)))])
    robot.links["visual"] = Link("visual", visuals=[Visual(geometry=BoxGeometry(size=(4, 4, 4)))])
    boxes = link_local_boxes(robot)
    assert span(boxes["both"]) == ([-1.0] * 3, [1.0] * 3)
    assert span(boxes["visual"]) == ([-2.0] * 3, [2.0] * 3)


def test_the_origin_of_each_shape_moves_and_turns_its_box_and_several_shapes_are_joined() -> None:
    robot = Robot(name="r")
    robot.links["l"] = Link("l", collisions=[
        Collision(origin=Origin(xyz=(5.0, 0.0, 0.0)), geometry=BoxGeometry(size=(2.0, 2.0, 2.0))),
        Collision(origin=Origin(xyz=(0.0, 0.0, 0.0), rpy=(0.0, 0.0, np.pi / 2)), geometry=BoxGeometry(size=(4.0, 2.0, 2.0))),
    ])
    low, high = span(link_local_boxes(robot)["l"])
    assert low == pytest.approx([-1.0, -2.0, -1.0], abs=1e-9)
    assert high == pytest.approx([6.0, 2.0, 1.0], abs=1e-9)  # the turned box is 2 wide in x and 4 in y


def write_obj(path: Path, points: list[tuple[float, float, float]]) -> None:
    lines = [f"v {x} {y} {z}" for x, y, z in points] + ["f 1 2 3"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_a_mesh_is_boxed_from_its_vertices_scaled_and_even_when_the_scale_is_negative(tmp_path: Path) -> None:
    mesh = tmp_path / "part.obj"
    write_obj(mesh, [(0, 0, 0), (2, 0, 0), (0, 1, 3)])
    robot = Robot(name="r")
    robot.links["plain"] = Link("plain", collisions=[Collision(geometry=MeshGeometry(filename="part.obj"))])
    robot.links["scaled"] = Link("scaled", collisions=[Collision(geometry=MeshGeometry(filename="part.obj", scale=(0.5, 2.0, -1.0)))])
    robot.links["lost"] = Link("lost", collisions=[Collision(geometry=MeshGeometry(filename="gone.obj"))])
    robot.links["bad"] = Link("bad", collisions=[Collision(geometry=MeshGeometry(filename="bad.obj"))])
    (tmp_path / "bad.obj").write_text("not a mesh at all", encoding="utf-8")
    robot.links["empty"] = Link("empty", collisions=[Collision(geometry=MeshGeometry(filename="empty.obj"))])
    (tmp_path / "empty.obj").write_text("# no vertices\n", encoding="utf-8")

    def resolver(name: str) -> Path | None:
        path = tmp_path / name
        return path if path.is_file() or name == "gone.obj" else None

    boxes = link_local_boxes(robot, resolver)
    assert span(boxes["plain"]) == ([0.0, 0.0, 0.0], [2.0, 1.0, 3.0])
    assert span(boxes["scaled"]) == ([0.0, 0.0, -3.0], [1.0, 2.0, 0.0])
    assert "bad" not in boxes and "empty" not in boxes
    assert "lost" not in boxes
    assert link_local_boxes(robot, None).keys() == set()  # without a resolver a mesh has no box


def two_links(offset: float, joint_type: JointType = JointType.FIXED, limit: JointLimit | None = None) -> Robot:
    robot = Robot(name="r")
    robot.links["a"] = Link("a", collisions=[Collision(geometry=BoxGeometry(size=(1.0, 1.0, 1.0)))])
    robot.links["b"] = Link("b", collisions=[Collision(geometry=BoxGeometry(size=(1.0, 1.0, 1.0)))])
    robot.links["c"] = Link("c", collisions=[Collision(geometry=BoxGeometry(size=(1.0, 1.0, 1.0)))])
    robot.joints["j1"] = Joint("j1", joint_type, "a", "b", Origin(xyz=(5.0, 0.0, 0.0)), (0.0, 0.0, 1.0), limit)
    robot.joints["j2"] = Joint("j2", JointType.FIXED, "a", "c", Origin(xyz=(offset, 0.0, 0.0)))
    return robot


def test_the_tolerance_decides_what_is_touching_and_a_bad_tolerance_falls_back_to_the_default() -> None:
    robot = two_links(0.0)  # c sits on a (joined to it); b is 5 m away
    assert find_self_collisions(robot) == []
    robot.joints["j1"].origin = Origin(xyz=(0.9995, 0.0, 0.0))  # b overlaps c by half a millimeter
    assert find_self_collisions(robot) == []  # below the default tolerance of a millimeter: touching
    assert [(c.link_a, c.link_b, round(c.depth, 6)) for c in find_self_collisions(robot, tolerance=0.0)] == [("b", "c", 0.0005)]
    robot.joints["j1"].origin = Origin(xyz=(0.0, 0.0, 0.0))  # b on top of c
    overlap = find_self_collisions(robot)
    assert [(c.link_a, c.link_b, round(c.depth, 6)) for c in overlap] == [("b", "c", 1.0)]
    assert find_self_collisions(robot, tolerance=1.0) == []  # a depth equal to the tolerance is touching
    for bad in (float("nan"), -1.0, float("-inf")):
        assert find_self_collisions(robot, tolerance=bad) == overlap  # the default tolerance is used


def test_fewer_than_two_boxes_cannot_collide() -> None:
    robot = Robot(name="r")
    robot.links["only"] = Link("only", collisions=[Collision(geometry=BoxGeometry())])
    robot.links["bare"] = Link("bare")
    assert find_self_collisions(robot) == []


def test_a_collision_found_while_jogging_is_reported_once_with_the_first_value() -> None:
    limit = JointLimit(lower=0.0, upper=4.0, effort=1.0, velocity=1.0)
    robot = Robot(name="r")
    for name in ("a", "b", "c"):
        robot.links[name] = Link(name, collisions=[Collision(geometry=BoxGeometry(size=(1.0, 1.0, 1.0)))])
    robot.joints["slide"] = Joint("slide", JointType.PRISMATIC, "a", "b", Origin(xyz=(-3.0, 0.0, 0.0)), (1.0, 0.0, 0.0), limit)
    robot.joints["fix"] = Joint("fix", JointType.FIXED, "a", "c", Origin(xyz=(0.0, 0.0, 0.0)))
    found = find_self_collisions(robot, steps=5)  # b is at x = -3 + value: it covers c at 3 and only touches it at 2 and 4
    assert [(c.link_a, c.link_b, c.joint, c.value) for c in found] == [("b", "c", "slide", 3.0)]
    assert found[0].depth == pytest.approx(1.0)
    assert find_self_collisions(robot, steps=9)[0].value == pytest.approx(2.5)  # a finer jog meets it sooner
    assert find_self_collisions(robot, steps=0) == find_self_collisions(robot, steps=2) == []  # fewer than two steps is two (the ends)


def test_the_result_lists_the_home_pose_first_and_then_by_name() -> None:
    robot = Robot(name="r")
    for name in ("a", "b", "c", "d"):
        robot.links[name] = Link(name, collisions=[Collision(geometry=BoxGeometry(size=(2.0, 2.0, 2.0)))])
    robot.joints["j1"] = Joint("j1", JointType.FIXED, "a", "b", Origin(xyz=(10.0, 0.0, 0.0)))
    robot.joints["j2"] = Joint("j2", JointType.FIXED, "a", "c", Origin(xyz=(20.0, 0.0, 0.0)))
    robot.joints["j3"] = Joint("j3", JointType.FIXED, "a", "d", Origin(xyz=(20.5, 0.0, 0.0)))
    found = find_self_collisions(robot)
    assert [(c.link_a, c.link_b, c.joint) for c in found] == [("c", "d", None)]
    assert found[0].value is None and found[0].depth == pytest.approx(1.5)


def test_the_warnings_say_where_and_by_how_much() -> None:
    lines = collision_warnings([SelfCollision("a", "b", 0.0123, None, None), SelfCollision("b", "c", 0.5, "j1", 0.3333333)])
    assert lines[0] == "Links 'a' and 'b' may collide in the home pose (their boxes overlap by 12.3 mm)."
    assert lines[1] == "Links 'b' and 'c' may collide when joint 'j1' is at 0.333 (their boxes overlap by 500.0 mm)."
    assert collision_warnings([]) == []


def test_a_box_of_a_link_the_kinematics_does_not_place_is_left_out() -> None:
    local = {"a": np.array([[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]), "ghost": np.array([[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]])}
    boxes = sc._world_boxes(local, {"a": np.eye(4)})
    assert list(boxes) == ["a"]
    low, high = boxes["a"]
    assert list(low) == [0.0, 0.0, 0.0] and list(high) == [1.0, 1.0, 1.0]
