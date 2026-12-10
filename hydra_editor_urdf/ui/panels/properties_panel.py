# =============================================================================
# HYDRA-UMC EDITOR-URDF - ui/panels/properties_panel.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
#
# The "editar al vuelo: colores, tamano, cinematica" panel - the 3 live-
# edit capabilities the owner's own spec calls out as genuinely NEW (not
# something any past manual robot-porting session in this ecosystem ever
# did), applied to whichever link is currently selected in
# viewport_panel.py's own link tree. Every edit here mutates the loaded
# Robot tree IN PLACE, then calls EditorController.notify_tree_changed()
# once at the end - the controller re-validates DOF and the viewport
# rebuilds its GPU buffers off that single signal, so this panel never
# has to know about either directly.
# =============================================================================
from __future__ import annotations

from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from hydra_editor_urdf.app import EditorController
from hydra_editor_urdf.i18n import _
from hydra_editor_urdf.inertia_calc import estimate_inertial, inertial_origin
from hydra_editor_urdf.models import Inertial, JointLimit, JointType, Material, MeshGeometry, Origin, Robot


class _AxisSpinRow(QWidget):
    """3 QDoubleSpinBox in a row (X/Y/Z) - used for both mesh scale and
    joint axis, the 2 places this panel needs a plain 3-vector editor."""

    def __init__(self, value: tuple[float, float, float], step: float, minimum: float, parent=None):
        super().__init__(parent)
        layout = QFormLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.spins: list[QDoubleSpinBox] = []
        for axis_name, v in zip(("X", "Y", "Z"), value, strict=False):
            spin = QDoubleSpinBox()
            spin.setRange(minimum, 1e6)
            spin.setSingleStep(step)
            spin.setDecimals(4)
            spin.setValue(v)
            layout.addRow(axis_name, spin)
            self.spins.append(spin)

    def value(self) -> tuple[float, float, float]:
        return (self.spins[0].value(), self.spins[1].value(), self.spins[2].value())


class PropertiesPanel(QWidget):
    def __init__(self, controller: EditorController, parent=None):
        super().__init__(parent)
        self._controller = controller
        self._robot: Robot | None = None
        self._link_name: str | None = None

        outer = QVBoxLayout(self)
        self._title = QLabel(_("PROPS_NO_SELECTION"))
        outer.addWidget(self._title)

        self._color_group = QGroupBox(_("PROPS_COLOR_GROUP"))
        color_layout = QVBoxLayout(self._color_group)
        self._color_button = QPushButton(_("PROPS_PICK_COLOR"))
        self._color_button.clicked.connect(self._on_pick_color)
        color_layout.addWidget(self._color_button)
        outer.addWidget(self._color_group)

        self._scale_group = QGroupBox(_("PROPS_SCALE_GROUP"))
        scale_layout = QVBoxLayout(self._scale_group)
        self._scale_row: _AxisSpinRow | None = None
        self._scale_apply = QPushButton(_("PROPS_APPLY_SCALE"))
        self._scale_apply.clicked.connect(self._on_apply_scale)
        self._scale_layout = scale_layout
        scale_layout.addWidget(self._scale_apply)
        outer.addWidget(self._scale_group)

        self._joint_group = QGroupBox(_("PROPS_JOINT_GROUP"))
        joint_form = QFormLayout(self._joint_group)
        self._joint_type_combo = QComboBox()
        for jt in JointType:
            self._joint_type_combo.addItem(jt.value, jt)
        joint_form.addRow(_("PROPS_JOINT_TYPE"), self._joint_type_combo)

        self._joint_lower = QDoubleSpinBox()
        self._joint_lower.setRange(-1e6, 1e6)
        self._joint_lower.setDecimals(4)
        joint_form.addRow(_("PROPS_JOINT_LOWER"), self._joint_lower)

        self._joint_upper = QDoubleSpinBox()
        self._joint_upper.setRange(-1e6, 1e6)
        self._joint_upper.setDecimals(4)
        joint_form.addRow(_("PROPS_JOINT_UPPER"), self._joint_upper)

        self._joint_apply = QPushButton(_("PROPS_APPLY_JOINT"))
        self._joint_apply.clicked.connect(self._on_apply_joint)
        joint_form.addRow(self._joint_apply)
        outer.addWidget(self._joint_group)

        # Mass/inertia tensor (requested: "calculador automático de
        # centros de masa e inercias, aproximado"). "Auto-calculate"
        # only FILLS these fields from the selected link's own geometry
        # (inertia_calc.py's real closed-form formulas) - it doesn't
        # write to the model until "Apply", same 2-step pattern as Scale/
        # Joint above, so an operator can eyeball or hand-tweak a
        # computed value before it's committed.
        self._inertial_group = QGroupBox(_("PROPS_INERTIAL_GROUP"))
        inertial_form = QFormLayout(self._inertial_group)

        self._inertial_mass = QDoubleSpinBox()
        self._inertial_mass.setRange(0.0, 1e6)
        self._inertial_mass.setDecimals(4)
        self._inertial_mass.setSuffix(" kg")
        inertial_form.addRow(_("PROPS_INERTIAL_MASS"), self._inertial_mass)

        self._inertial_ixx = QDoubleSpinBox()
        self._inertial_iyy = QDoubleSpinBox()
        self._inertial_izz = QDoubleSpinBox()
        for spin, label in ((self._inertial_ixx, "Ixx"), (self._inertial_iyy, "Iyy"), (self._inertial_izz, "Izz")):
            spin.setRange(0.0, 1e6)
            spin.setDecimals(8)
            inertial_form.addRow(label, spin)

        self._inertial_note = QLabel("")
        self._inertial_note.setWordWrap(True)
        inertial_form.addRow(self._inertial_note)

        self._inertial_calc = QPushButton(_("PROPS_CALC_INERTIAL"))
        self._inertial_calc.clicked.connect(self._on_calc_inertial)
        inertial_form.addRow(self._inertial_calc)

        self._inertial_apply = QPushButton(_("PROPS_APPLY_INERTIAL"))
        self._inertial_apply.clicked.connect(self._on_apply_inertial)
        inertial_form.addRow(self._inertial_apply)
        outer.addWidget(self._inertial_group)

        outer.addStretch(1)

        self._selected_material: Material | None = None
        self._selected_mesh_geometry: MeshGeometry | None = None
        self._selected_joint_name: str | None = None
        self._selected_visual_geometry = None
        self._selected_visual_origin = Origin.identity()
        self._selected_visual_count = 0
        # the inertial frame of the values of the last calculation; None while the fields show what the link already had
        self._calculated_origin: Origin | None = None

        controller.robot_loaded.connect(lambda robot, _report: self._on_robot_loaded(robot))
        controller.selected_link_changed.connect(self._on_selection_changed)
        self._set_editors_enabled(False)

    def _on_robot_loaded(self, robot: Robot) -> None:
        self._robot = robot
        self._link_name = None
        self._set_editors_enabled(False)
        self._title.setText(_("PROPS_NO_SELECTION"))

    def _set_editors_enabled(self, enabled: bool) -> None:
        self._color_group.setEnabled(enabled)
        self._scale_group.setEnabled(enabled)
        self._joint_group.setEnabled(enabled)
        self._inertial_group.setEnabled(enabled)

    def _on_selection_changed(self, link_name: str | None) -> None:
        self._link_name = link_name
        if self._robot is None or link_name is None or link_name not in self._robot.links:
            self._set_editors_enabled(False)
            self._title.setText(_("PROPS_NO_SELECTION"))
            return

        self._title.setText(_("PROPS_SELECTED_LINK", link=link_name))
        self._set_editors_enabled(True)

        link = self._robot.links[link_name]
        first_visual = link.visuals[0] if link.visuals else None
        self._selected_material = first_visual.material if first_visual is not None else None
        self._color_button.setEnabled(first_visual is not None)

        self._rebuild_scale_row(first_visual)

        self._selected_visual_geometry = first_visual.geometry if first_visual is not None else None  # type: ignore[assignment]
        self._selected_visual_origin = first_visual.origin if first_visual is not None else Origin.identity()
        self._selected_visual_count = len(link.visuals)
        self._calculated_origin = None
        self._inertial_group.setEnabled(first_visual is not None)
        self._inertial_note.setText("")
        existing = link.inertial
        self._inertial_mass.setValue(existing.mass if existing is not None else 0.0)
        self._inertial_ixx.setValue(existing.ixx if existing is not None else 0.0)
        self._inertial_iyy.setValue(existing.iyy if existing is not None else 0.0)
        self._inertial_izz.setValue(existing.izz if existing is not None else 0.0)

        owning_joint = next((j for j in self._robot.joints.values() if j.child == link_name), None)
        self._selected_joint_name = owning_joint.name if owning_joint is not None else None
        self._joint_group.setEnabled(owning_joint is not None)
        if owning_joint is not None:
            index = self._joint_type_combo.findData(owning_joint.type)
            self._joint_type_combo.setCurrentIndex(max(0, index))
            if owning_joint.limit is not None:
                self._joint_lower.setValue(owning_joint.limit.lower)
                self._joint_upper.setValue(owning_joint.limit.upper)
            else:
                self._joint_lower.setValue(0.0)
                self._joint_upper.setValue(0.0)

    def _rebuild_scale_row(self, visual) -> None:
        if self._scale_row is not None:
            self._scale_layout.removeWidget(self._scale_row)
            self._scale_row.deleteLater()
            self._scale_row = None

        is_mesh = visual is not None and isinstance(visual.geometry, MeshGeometry)
        self._selected_mesh_geometry = visual.geometry if is_mesh else None
        self._scale_group.setEnabled(is_mesh)
        if is_mesh:
            self._scale_row = _AxisSpinRow(visual.geometry.scale, step=0.1, minimum=0.001)
            self._scale_layout.insertWidget(0, self._scale_row)

    def _on_pick_color(self) -> None:
        if self._selected_material is None or self._robot is None or self._link_name is None:
            return
        r, g, b, a = self._selected_material.rgba
        initial = QColor.fromRgbF(r, g, b, a)
        chosen = QColorDialog.getColor(initial, self, _("PROPS_PICK_COLOR"), QColorDialog.ColorDialogOption.ShowAlphaChannel)
        if not chosen.isValid():
            return
        new_rgba = (chosen.redF(), chosen.greenF(), chosen.blueF(), chosen.alphaF())
        link = self._robot.links[self._link_name]
        selected = self._selected_material

        def mutate() -> None:
            for visual in link.visuals:
                # Every visual sharing the SAME material object (a top-level
                # <material name> referenced by more than one link) recolors
                # together, matching what a real URDF's own shared-material
                # semantics mean - a single visual's own inline, unshared
                # material recolors alone.
                if visual.material is selected:
                    visual.material.rgba = new_rgba
                elif visual.material is not None and visual.material.name and visual.material.name == selected.name:
                    visual.material.rgba = new_rgba

        self._controller.edit(_("EDIT_COLOR"), mutate)

    def _on_apply_scale(self) -> None:
        if self._scale_row is None or self._selected_mesh_geometry is None:
            return
        geometry = self._selected_mesh_geometry
        scale = self._scale_row.value()

        def mutate() -> None:
            geometry.scale = scale

        self._controller.edit(_("EDIT_SCALE"), mutate)

    def _on_apply_joint(self) -> None:
        if self._robot is None or self._selected_joint_name is None:
            return
        joint = self._robot.joints[self._selected_joint_name]
        self._controller.edit(_("EDIT_JOINT"), lambda: self._apply_joint(joint))

    def _apply_joint(self, joint) -> None:
        joint.type = JointType(self._joint_type_combo.currentData())
        if joint.type in (JointType.REVOLUTE, JointType.PRISMATIC):
            joint.limit = JointLimit(
                lower=self._joint_lower.value(),
                upper=self._joint_upper.value(),
                effort=joint.limit.effort if joint.limit is not None else 100.0,
                velocity=joint.limit.velocity if joint.limit is not None else 1.0,
            )
        else:
            # BUG: retyping a joint AWAY from REVOLUTE/
            # PRISMATIC (e.g. to FIXED) used to leave the previous
            # JointLimit object sitting on joint.limit untouched - urdf/
            # writer.py emits a <limit> element whenever joint.limit is
            # not None, regardless of type, so a FIXED joint that used to
            # be REVOLUTE would round-trip back out with a meaningless
            # <limit lower=... upper=.../> a real URDF consumer has no
            # use for on a joint with no motion. CONTINUOUS is the one
            # exception that keeps whatever limit it had (the URDF spec
            # allows an optional <limit> there too, and this app's own
            # jog slider - ui/panels/viewport_panel.py's own
            # _JointSlider - already treats a CONTINUOUS joint with no
            # limit as a full-turn default, so clearing it here would
            # just lose real user-entered data for no benefit).
            if joint.type != JointType.CONTINUOUS:
                joint.limit = None

    def _on_calc_inertial(self) -> None:
        if self._selected_visual_geometry is None:
            return
        geometry = self._selected_visual_geometry
        mesh_bbox_size: tuple[float, float, float] | None = None
        center = (0.0, 0.0, 0.0)
        if isinstance(geometry, MeshGeometry):
            # Resolve the real mesh file the same way the viewport already
            # does (controller.mesh_resolver), then load it to get real
            # vertex data for a bounding box - lazy import, this is the
            # one path in this panel that ever needs numpy/stl at all.
            resolved = self._controller.mesh_resolver(geometry.filename)
            if resolved is None:
                self._inertial_note.setText(_("PROPS_INERTIAL_MESH_UNRESOLVED"))
                return
            try:
                from hydra_editor_urdf.render.mesh import load_mesh_file
                mesh = load_mesh_file(resolved, fallback=geometry.scale == (1.0, 1.0, 1.0)).scaled(geometry.scale)
                mins = mesh.vertices.min(axis=0)
                maxs = mesh.vertices.max(axis=0)
                extents = maxs - mins
                mesh_bbox_size = (float(extents[0]), float(extents[1]), float(extents[2]))
                middle = (maxs + mins) / 2
                center = (float(middle[0]), float(middle[1]), float(middle[2]))
            except Exception:
                self._inertial_note.setText(_("PROPS_INERTIAL_MESH_LOAD_FAILED"))
                return

        known_mass = self._inertial_mass.value() or None
        result = estimate_inertial(geometry, known_mass=known_mass, mesh_bbox_size=mesh_bbox_size)
        if result is None:
            self._inertial_note.setText(_("PROPS_INERTIAL_MESH_UNRESOLVED"))
            return

        self._inertial_mass.setValue(result.mass)
        self._inertial_ixx.setValue(result.ixx)
        self._inertial_iyy.setValue(result.iyy)
        self._inertial_izz.setValue(result.izz)
        self._calculated_origin = inertial_origin(self._selected_visual_origin, center)

        notes = []
        if result.mass_is_assumed:
            notes.append(_("PROPS_INERTIAL_MASS_ASSUMED"))
        if result.is_mesh_approximation:
            notes.append(_("PROPS_INERTIAL_MESH_APPROX"))
        if self._selected_visual_count > 1:
            notes.append(_("PROPS_INERTIAL_FIRST_SHAPE_ONLY"))
        self._inertial_note.setText(" ".join(notes))

    def _on_apply_inertial(self) -> None:
        if self._robot is None or self._link_name is None:
            return
        link = self._robot.links[self._link_name]
        existing = link.inertial
        calculated = self._calculated_origin
        # a calculated tensor is about the principal axes of the shape, at its centre; values typed by hand keep the frame and the products of inertia the link had
        if calculated is not None:
            origin, products = calculated, (0.0, 0.0, 0.0)
        elif existing is not None:
            origin, products = existing.origin, (existing.ixy, existing.ixz, existing.iyz)
        else:
            origin, products = Origin.identity(), (0.0, 0.0, 0.0)
        inertial = Inertial(
            mass=self._inertial_mass.value(),
            origin=Origin(xyz=origin.xyz, rpy=origin.rpy),
            ixx=self._inertial_ixx.value(),
            ixy=products[0],
            ixz=products[1],
            iyy=self._inertial_iyy.value(),
            iyz=products[2],
            izz=self._inertial_izz.value(),
        )

        def mutate() -> None:
            link.inertial = inertial

        self._controller.edit(_("EDIT_INERTIAL"), mutate)
