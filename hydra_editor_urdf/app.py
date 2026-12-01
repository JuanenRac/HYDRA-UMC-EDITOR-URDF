# =============================================================================
# HYDRA-UMC EDITOR-URDF - app.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
#
# EditorController - the single owner of "what URDF is currently loaded
# and where did it come from", same role HYDRA-UMC-SUITE's own
# hydra_suite/app.py SuiteController plays there: every UI panel reads/
# mutates state through this object and listens to its Qt signals,
# instead of panels reaching into each other directly. Not itself a
# QWidget - ui/main_window.py owns the actual window and hands this
# controller to every panel's constructor.
# =============================================================================
from __future__ import annotations

import copy
import dataclasses
import os
import shutil
import sys
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, Signal

from hydra_editor_urdf import i18n
from hydra_editor_urdf.models import Robot
from hydra_editor_urdf.source.github_fetcher import GithubFetchError, fetch_github_repo
from hydra_editor_urdf.source.licenses import LicenseGate
from hydra_editor_urdf.source.local_folder import LocalFolderError, validate_local_folder
from hydra_editor_urdf.source.scan import build_mesh_resolver, find_urdf_files
from hydra_editor_urdf.urdf.dof import DofReport, validate
from hydra_editor_urdf.urdf.parser import UrdfParseError, parse_urdf_file
from hydra_editor_urdf.urdf.physical_view import PhysicalRow, build_rows
from hydra_editor_urdf.urdf.save_check import UrdfSaveError, check_before_save
from hydra_editor_urdf.urdf.writer import robot_to_urdf_string
from hydra_editor_urdf.urdf.xacro_expand import XacroError, expand_xacro, looks_like_xacro
from hydra_editor_urdf.urdf.parser import parse_urdf_string

# Where fetched-from-GitHub repos land - a real subfolder of this app's
# own install/checkout, NOT a bare OS temp dir, so a fetch survives a
# crash/restart for inspection and isn't silently swept by an unrelated
# OS temp-cleanup pass mid-session (a full GitHub fetch can be tens of
# MB and take real time - losing it to a temp sweep between "fetch" and
# "review the result" would be a bad surprise). See .gitignore's own
# `work/` entry - never meant to be committed.
#
# BUG: plain `Path(__file__).resolve().parent.parent`
# is only "this app's own install/checkout" when running from source.
# build_exe.bat packages this app with PyInstaller's own --onefile mode
# (see that script's own [5/6] step) - under --onefile, every bundled
# module's __file__ resolves inside the PyInstaller run's own extraction
# temp dir (sys._MEIPASS, a fresh path under the OS temp folder EVERY
# launch), not next to the real .exe. The old code would have put
# WORK_DIR exactly in the bare OS temp dir this comment says it
# deliberately avoids, and silently lost it the moment the .exe process
# exits (PyInstaller cleans up _MEIPASS on normal exit) - the opposite of
# "survives a crash/restart for inspection" for every packaged build.
# i18n.py's own LANGUAGE_FOLDER/CONFIG_FILE_PATH already solve this
# exact problem (see its own header comment) by keying off
# `sys.executable`'s directory when frozen instead of `__file__` -
# reusing that same pattern here rather than inventing a second one.
if getattr(sys, "frozen", False):
    _base_dir = Path(sys.executable).resolve().parent
else:
    _base_dir = Path(__file__).resolve().parent.parent
WORK_DIR = _base_dir / "work"

UNDO_LIMIT = 100  # edits that can be undone; older ones are dropped


def _capture(robot: Robot) -> tuple:
    """A copy of everything an edit can change. The links, the joints and the shared materials are copied together, so a material
    that several links share is still one object in the copy."""
    return copy.deepcopy((robot.name, robot.links, robot.joints, robot.materials))


def _edit_command_class():
    """The class of the undo step. It is built on first use: QtGui needs the graphics libraries of the machine (libEGL on Linux), and the controller
    is also used, and tested, on machines that have only QtCore."""
    from PySide6.QtGui import QUndoCommand

    class _RobotEditCommand(QUndoCommand):
        """One edit of the loaded robot, as the state before it and the state after it. The first redo() is a no-op: the edit has already been applied."""

        def __init__(self, controller: "EditorController", text: str, before: tuple, after: tuple) -> None:
            super().__init__(text)
            self._controller = controller
            self._before = before
            self._after = after
            self._applied = True

        def undo(self) -> None:
            self._controller._restore(self._before)
            self._applied = False

        def redo(self) -> None:
            if self._applied:
                return
            self._controller._restore(self._after)
            self._applied = True

    return _RobotEditCommand


class EditorController(QObject):
    robot_loaded = Signal(object, object)  # (Robot, DofReport) - emitted on every successful import, even an infeasible one (the report itself carries why)
    load_failed = Signal(str)  # human-readable error - GithubFetchError/LocalFolderError/UrdfParseError message
    status_message = Signal(str)  # short progress text for the status bar, e.g. "Fetching owner/repo..."
    urdf_candidates_found = Signal(list, object)  # (list[Path], mesh_search_root: Path) - every .urdf/.xacro found under a fetched/opened folder, before auto-picking one
    selected_link_changed = Signal(object)  # str | None
    joint_values_changed = Signal(dict)  # str -> float, current preview pose
    tree_changed = Signal()  # emitted after any edit that changes geometry/material/joint-type - viewport must rebuild_buffers()

    def __init__(self):
        super().__init__()
        self.robot: Robot | None = None
        self.dof_report: DofReport | None = None
        self.mesh_resolver: Callable[[str], "Path | None"] = lambda _name: None
        self.selected_link: str | None = None
        self.joint_values: dict[str, float] = {}
        self._source_description: str = ""
        # Rebuilt on every load_urdf_file() call, and reused by
        # add_mesh_search_folder() below to rebuild the resolver with an
        # extra operator-picked search folder without needing the whole
        # URDF to be re-parsed.
        self._mesh_search_root: Path | None = None
        self._urdf_file_dir: Path | None = None
        self._extra_mesh_roots: list[Path] = []
        self._undo_stack = None  # created on first use, see undo_stack
        self._origin_drag_before: tuple | None = None  # the state when the gizmo drag began, see begin_origin_drag

    @property
    def undo_stack(self):
        """The QUndoStack of the edits (QtGui is imported on first use)."""
        if self._undo_stack is None:
            from PySide6.QtGui import QUndoStack

            self._undo_stack = QUndoStack(self)
            self._undo_stack.setUndoLimit(UNDO_LIMIT)
        return self._undo_stack

    # --- loading ---------------------------------------------------------------

    def load_from_github(self, url: str) -> None:
        self.status_message.emit(f"Fetching {url}...")
        try:
            extracted_root = fetch_github_repo(url, WORK_DIR)
        except GithubFetchError as e:
            self.load_failed.emit(str(e))
            return
        self._source_description = f"GitHub: {url}"
        self._load_from_folder(extracted_root)

    def load_from_local_folder(self, path: str) -> None:
        try:
            folder = validate_local_folder(path)
        except LocalFolderError as e:
            self.load_failed.emit(str(e))
            return
        self._source_description = f"Local folder: {folder}"
        self._load_from_folder(folder)

    def _load_from_folder(self, folder: Path) -> None:
        urdf_files = find_urdf_files(folder)
        if not urdf_files:
            self.load_failed.emit(f"No .urdf or .xacro files found under {folder}.")
            return
        self.urdf_candidates_found.emit(urdf_files, folder)
        # Several real robot description repos ship more than one .urdf
        # (a bare arm + a "with gripper" variant is common) - picking the
        # largest by file size is a cheap, usually-right heuristic for
        # "the main/most complete one" without asking the operator to
        # choose blind before they've seen any of them; ui/panels/
        # source_panel.py lists every candidate found (via the signal
        # just above) so switching away from this default pick is always
        # one double-click, not a re-fetch.
        chosen = max(urdf_files, key=lambda p: p.stat().st_size)
        self.load_urdf_file(chosen, folder)

    def load_urdf_file(self, urdf_path: str | Path, mesh_search_root: str | Path | None = None) -> None:
        urdf_path = Path(urdf_path)
        try:
            robot = self._parse_with_optional_xacro(urdf_path)
        except (UrdfParseError, XacroError) as e:
            self.load_failed.emit(f"{urdf_path.name}: {e}")
            return

        search_root = Path(mesh_search_root) if mesh_search_root is not None else urdf_path.parent
        self._mesh_search_root = search_root
        self._urdf_file_dir = urdf_path.parent
        self._extra_mesh_roots = []  # a fresh load starts over - an extra folder picked for a previous URDF isn't assumed relevant to this one
        self.mesh_resolver = build_mesh_resolver(search_root, urdf_path.parent)
        self.robot = robot
        self.dof_report = self._report(robot)
        self.joint_values = {}  # render/kinematics.default_joint_values() fills this in once the viewport asks for a pose
        self.selected_link = None
        if self._undo_stack is not None:
            self._undo_stack.clear()  # the edits of the previous robot do not apply to this one
        self.robot_loaded.emit(robot, self.dof_report)

    # --- optional checks, each behind a switch in hydra_editor_urdf_config.json (all off by default) ----------------------

    @staticmethod
    def _switch(name: str, default: bool = False) -> bool:
        value = i18n.load_config().get(name, default)
        return value if isinstance(value, bool) else default

    @staticmethod
    def _number(name: str, default: float) -> float:
        value = i18n.load_config().get(name, default)
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else default

    def _parse_with_optional_xacro(self, urdf_path: Path) -> Robot:
        """The robot of the file. A xacro file is expanded with the xacro tool of the machine only when `xacro_expand` is
        true in the configuration; otherwise (the default) it is refused with the explanation, as before."""
        if self._switch("xacro_expand"):
            try:
                text = urdf_path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                text = ""
            if looks_like_xacro(text):
                return parse_urdf_string(expand_xacro(urdf_path, timeout=self._number("xacro_timeout_seconds", 60.0)))
        return parse_urdf_file(urdf_path)

    def _report(self, robot: Robot) -> DofReport:
        """The DOF report, plus the warnings of the optional checks whose switch is on (`self_collision_check`,
        `license_check`, `physical_check`). They are warnings only: they never make a robot infeasible."""
        report = validate(robot)
        if self._switch("self_collision_check"):
            from hydra_editor_urdf.urdf.self_collision import collision_warnings, find_self_collisions

            found = find_self_collisions(
                robot,
                self.mesh_resolver,
                steps=int(self._number("self_collision_steps", 9)),
                tolerance=self._number("self_collision_tolerance_m", 0.001),
            )
            report.warnings.extend(collision_warnings(found))
        if self._switch("collision_matrix_check"):
            report.warnings.extend(self.collision_matrix_warning_lines(robot))
        if self._switch("license_check") and self._mesh_search_root is not None:
            from hydra_editor_urdf.source.licenses import check_mesh_licenses, license_warnings

            report.warnings.extend(license_warnings(check_mesh_licenses(robot, self.mesh_resolver, self._mesh_search_root)))
        if self._switch("physical_check"):
            report.warnings.extend(self.physical_warning_lines(robot))
        return report

    def collision_matrix_warning_lines(self, robot: Robot) -> list[str]:
        """The warnings of the collision matrix check: the file named by `collision_matrix_file` (a JSON list of the pairs a
        planner skips) is checked against the model; with no file, only the pairs that overlap in the home pose are named.
        A file that cannot be read is one warning, never a failure of the load."""
        import json

        from hydra_editor_urdf.urdf.collision_matrix import matrix_warnings, pairs_from_dict, verify_collision_matrix

        disabled: set = set()
        path = i18n.load_config().get("collision_matrix_file")
        if isinstance(path, str) and path.strip():
            try:
                disabled = pairs_from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
            except (OSError, ValueError) as exc:
                return [f"Collision matrix: the file {path!r} cannot be used: {exc}"]
        issues = verify_collision_matrix(
            robot,
            disabled,
            self.mesh_resolver,
            samples=int(self._number("collision_matrix_samples", 200)),
            seed=int(self._number("collision_matrix_seed", 0)),
            tolerance=self._number("self_collision_tolerance_m", 0.001),
        )
        if not disabled:  # no file to compare with: only the home pose is a finding, the rest would be noise
            issues = [i for i in issues if i.kind == "always_colliding"]
        return matrix_warnings(issues)

    def physical_warning_lines(self, robot: Robot | None = None) -> list[str]:
        """The warnings of the physical check of the loaded robot, one line each in the language of the app. Computed on
        request; the DOF report carries them only when `physical_check` is true in the configuration (off by default)."""
        target = robot if robot is not None else self.robot
        if target is None:
            return []
        from hydra_editor_urdf.urdf.physical_check import PhysicalLimits, physical_warning_lines

        return physical_warning_lines(target, i18n._, self.mesh_resolver, PhysicalLimits.from_config(i18n.load_config()))

    def physical_check_enabled(self) -> bool:
        """True when `physical_check` is true in the configuration (off by default); the panel of the physical check
        exists only then. Read from the file on each call, so that "Check again" sees a change of the setting."""
        return self._switch("physical_check")

    def physical_rows(self) -> list[PhysicalRow]:
        """The rows of the physical-validation panel for the loaded robot (empty when the switch is off or no robot is
        loaded). Computed on request and read-only: nothing here changes the robot or the DOF report."""
        if self.robot is None or not self.physical_check_enabled():
            return []
        from hydra_editor_urdf.urdf.physical_check import PhysicalLimits, check_robot

        limits = PhysicalLimits.from_config(i18n.load_config())
        return build_rows(check_robot(self.robot, self.mesh_resolver, limits), i18n._)

    def push_license_gate(self) -> tuple[LicenseGate, Path | None]:
        """The license gate of a push to the server (`push_license_gate` in the configuration; off unless asked for) and the
        folder the meshes are searched for license files under."""
        return LicenseGate.from_config(i18n.load_config()), self._mesh_search_root

    def attribution_text(self) -> str | None:
        """An ATTRIBUTION text for the meshes of the loaded robot (the license files found beside them), or None."""
        if self.robot is None or self._mesh_search_root is None:
            return None
        from hydra_editor_urdf.source.licenses import attribution_text, check_mesh_licenses

        entries = check_mesh_licenses(self.robot, self.mesh_resolver, self._mesh_search_root)
        return attribution_text(self.robot.name, entries, self._mesh_search_root)

    def add_mesh_search_folder(self, folder: str | Path) -> None:
        """Adds `folder` as an extra place to look up a mesh by basename,
        on top of the automatic heuristic resolution in source/scan.py
        (relative-to-URDF, absolute, then basename search under the
        originally fetched/opened folder). Meant to be called from the
        UI's "Locate Missing Meshes..." dialog after that automatic
        resolution couldn't find one or more `<mesh filename="package://...">`
        references on its own - typically because the referenced ROS
        package lives in a separate checkout the original fetch/open
        never saw. Rebuilds the resolver and asks every panel listening
        to tree_changed to retry every geometry, including ones that
        previously failed."""
        if self.robot is None or self._mesh_search_root is None or self._urdf_file_dir is None:
            return
        folder = Path(folder)
        if folder not in self._extra_mesh_roots:
            self._extra_mesh_roots.append(folder)
        self.mesh_resolver = build_mesh_resolver(
            self._mesh_search_root, self._urdf_file_dir, extra_roots=self._extra_mesh_roots  # type: ignore[arg-type]
        )
        self.tree_changed.emit()

    # --- editing (each of these re-validates and re-emits, so every panel
    #     stays consistent without polling) --------------------------------

    def set_selected_link(self, link_name: str | None) -> None:
        self.selected_link = link_name
        self.selected_link_changed.emit(link_name)

    def set_joint_value(self, joint_name: str, value: float) -> None:
        self.joint_values[joint_name] = value
        self.joint_values_changed.emit(dict(self.joint_values))

    def edit(self, text: str, mutate: Callable[[], None]) -> bool:
        """Applies `mutate` (which changes self.robot in place) as one step that can be undone and redone with the undo stack. Returns False
        when there is no robot or the edit changed nothing (nothing is put on the stack then). The panels listen to tree_changed as before."""
        if self.robot is None:
            return False
        before = _capture(self.robot)
        mutate()
        after = _capture(self.robot)
        changed = before != after
        if changed:
            self.undo_stack.push(_edit_command_class()(self, text, before, after))
        self.notify_tree_changed()
        return changed

    def _restore(self, state: tuple) -> None:
        """Puts a captured state back into the loaded robot (the object stays the same one) and tells every panel."""
        if self.robot is None:
            return
        name, links, joints, materials = copy.deepcopy(state)
        self.robot.name = name
        self.robot.links = links
        self.robot.joints = joints
        self.robot.materials = materials
        if self.selected_link is not None and self.selected_link not in links:
            self.selected_link = None
        self.notify_tree_changed()
        self.selected_link_changed.emit(self.selected_link)  # the panels read the objects of the selected link again

    # --- the translation gizmo of the 3D view: a drag is previewed live and becomes ONE step of the undo stack ---

    def begin_origin_drag(self) -> None:
        """The operator grabbed an axis of the gizmo: remember the state to undo to."""
        if self.robot is not None:
            self._origin_drag_before = _capture(self.robot)

    def preview_joint_origin(self, joint_name: str, xyz: tuple[float, float, float]) -> bool:
        """Moves the origin of a joint while the drag goes on. The robot changes in place and the panels are not told
        (the viewport redraws by itself); finish_origin_drag() puts the whole move on the undo stack."""
        joint = self.robot.joints.get(joint_name) if self.robot is not None else None
        if joint is None:
            return False
        joint.origin = dataclasses.replace(joint.origin, xyz=(float(xyz[0]), float(xyz[1]), float(xyz[2])))
        return True

    def finish_origin_drag(self, text: str | None = None) -> bool:
        """The drag ended: one undoable step when something moved. Returns whether a step was pushed."""
        text = text or i18n._("EDIT_GIZMO_MOVE")
        before, self._origin_drag_before = self._origin_drag_before, None
        if self.robot is None or before is None:
            return False
        changed = before != _capture(self.robot)
        if changed:
            self.undo_stack.push(_edit_command_class()(self, text, before, _capture(self.robot)))
        self.notify_tree_changed()
        return changed

    def notify_tree_changed(self) -> None:
        """Called by a properties-editing panel after mutating
        self.robot in place (recolor/rescale/retype/rename) - re-runs DOF
        validation (a joint retype can change the DOF count or introduce
        an unsupported type) and tells every listener (mainly the
        viewport, whose GPU buffers may now be stale) to refresh."""
        if self.robot is None:
            return
        self.dof_report = self._report(self.robot)
        self.tree_changed.emit()

    # --- export ------------------------------------------------------------

    def export_urdf_string(self, keep_unsupported: bool = False, y_up: bool = False) -> str | None:
        """The URDF text of the robot. With `keep_unsupported` the elements the model has no field for (transmissions,
        gazebo, joint dynamics, ...) are written back as the source file had them; off by default."""
        if self.robot is None:
            return None
        robot = self.robot
        if y_up:
            # The Y-up convention of a Three.js scene (off by default: the file stays in the Z-up convention of URDF).
            from hydra_editor_urdf.urdf.yup import to_y_up

            robot = to_y_up(robot, scale=self._number("y_up_scale", 1.0))
        return robot_to_urdf_string(robot, keep_unsupported=keep_unsupported)

    def unsupported_count(self) -> int:
        """How many elements of the source file the model has no field for (they are lost on export unless kept)."""
        return sum(self.robot.dropped_elements.values()) if self.robot is not None else 0

    def export_urdf_file(self, path: str | Path, mesh_root: str | Path | None = None, keep_unsupported: bool = False, y_up: bool = False) -> None:
        options = {k: True for k, on in (("keep_unsupported", keep_unsupported), ("y_up", y_up)) if on}
        text = self.export_urdf_string(**options)
        if text is None:
            raise ValueError("No robot loaded to export.")
        path = Path(path)
        # Refuse a robot with impossible limits, a non-direction axis, empty
        # geometry or a missing mesh before anything is written; the error
        # lists every problem so it can all be fixed in one pass.
        issues = check_before_save(self.robot, Path(mesh_root) if mesh_root is not None else None)  # type: ignore[arg-type]
        if issues:
            raise UrdfSaveError(issues)
        # BUG: this used to call write_text() directly
        # over whatever file the operator picked - if that path already
        # existed (the overwhelmingly common case: "Export" onto the same
        # .urdf just imported, after a live edit) and the process died
        # mid-write (disk full, power loss, OS kill), write_text()'s own
        # open(mode="w") had already truncated the original file to 0
        # bytes before writing a single new byte, so the operator's
        # original source file - not just the new export - was the thing
        # actually at risk. Back up the existing file first (a single
        # `.bak` copy, not a versioned history - matches the scope of a
        # crash-safety net, not a full undo mechanism, which remains real,
        # deferred future work) so a failed write still leaves a
        # recoverable copy of what was there before.
        # The backup keeps the FIRST original: a later export never overwrites
        # it, so a bad edit exported twice cannot destroy the source file. The
        # new text goes to a temporary file in the same folder and replaces
        # the destination atomically, so a failed write leaves it untouched.
        backup = path.with_name(path.name + ".bak")
        if path.exists() and not backup.exists():
            shutil.copy2(path, backup)
        temporary = path.with_name(path.name + ".tmp")
        try:
            temporary.write_text(text, encoding="utf-8")
            os.replace(temporary, path)
        finally:
            if temporary.exists():
                temporary.unlink()

    @property
    def source_description(self) -> str:
        return self._source_description
