"""Takes the screenshots of the README: the real window of the editor with a made-up robot loaded.

Usage: python tools/capture_screenshots.py OUT_DIR
The window is placed outside the visible desktop and never takes the focus, the mouse or the keyboard.
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtWidgets import QApplication, QDockWidget, QHeaderView, QSlider, QTreeWidget

from hydra_editor_urdf.render.viewport import UrdfViewport
from hydra_editor_urdf.ui.main_window import MainWindow
from hydra_editor_urdf.ui.panels.viewport_panel import _JointSlider
from hydra_editor_urdf.ui.theme import apply_theme

COLORS = {"dark": "0.20 0.23 0.28 1", "blue": "0.10 0.55 0.85 1", "grey": "0.75 0.77 0.80 1", "orange": "0.95 0.55 0.10 1"}

# name, geometry, origin of the visual, colour
LINKS = [
    ("base", '<cylinder radius="0.16" length="0.10"/>', "0 0 0.05", "dark"),
    ("turret", '<cylinder radius="0.11" length="0.16"/>', "0 0 0.08", "blue"),
    ("upper_arm", '<box size="0.11 0.09 0.44"/>', "0 0 0.22", "grey"),
    ("forearm", '<box size="0.09 0.08 0.36"/>', "0 0 0.18", "blue"),
    ("wrist", '<cylinder radius="0.055" length="0.14"/>', "0 0 0.07", "grey"),
    ("tool", '<box size="0.04 0.14 0.07"/>', "0 0 0.04", "orange"),
]
# name, parent, child, origin, axis, lower, upper
JOINTS = [
    ("base_yaw", "base", "turret", "0 0 0.10", "0 0 1", -3.1, 3.1),
    ("shoulder", "turret", "upper_arm", "0 0 0.16", "0 1 0", -1.9, 1.9),
    ("elbow", "upper_arm", "forearm", "0 0 0.44", "0 1 0", -2.4, 2.4),
    ("wrist_roll", "forearm", "wrist", "0 0 0.36", "0 0 1", -3.1, 3.1),
    ("wrist_pitch", "wrist", "tool", "0 0 0.14", "0 1 0", -1.8, 1.8),
]


def robot_urdf() -> str:
    parts = ['<?xml version="1.0"?>', '<robot name="sample_arm">']
    for name, geometry, origin, color in LINKS:
        parts.append(
            f'<link name="{name}"><inertial><origin xyz="{origin}"/><mass value="1.2"/>'
            '<inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/></inertial>'
            f'<visual><origin xyz="{origin}"/><geometry>{geometry}</geometry>'
            f'<material name="{color}"><color rgba="{COLORS[color]}"/></material></visual>'
            f'<collision><origin xyz="{origin}"/><geometry>{geometry}</geometry></collision></link>'
        )
    for name, parent, child, origin, axis, lower, upper in JOINTS:
        parts.append(
            f'<joint name="{name}" type="revolute"><parent link="{parent}"/><child link="{child}"/>'
            f'<origin xyz="{origin}"/><axis xyz="{axis}"/>'
            f'<limit lower="{lower}" upper="{upper}" effort="40" velocity="2"/></joint>'
        )
    parts.append("</robot>")
    return "\n".join(parts)


def settle(app: QApplication, seconds: float = 1.5) -> None:
    import time

    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        time.sleep(0.02)


def main() -> int:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    QQuickStyle.setStyle("Basic")
    app = QApplication(sys.argv[:1])
    apply_theme(app)

    window = MainWindow()
    window.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
    window.setWindowFlag(Qt.WindowType.Tool)
    window.resize(1600, 900)
    window.move(-20000, -20000)
    window.show()
    settle(app)

    with tempfile.TemporaryDirectory() as work:
        urdf = Path(work) / "sample_arm.urdf"
        urdf.write_text(robot_urdf(), encoding="utf-8")
        # The source line shows the file name, not a folder of this computer.
        window.controller._source_description = "sample_arm.urdf"
        window.controller.load_urdf_file(urdf, urdf.parent)
        # Without the server panel (its address field is empty of meaning here) the view has room.
        window._deck_docks["upload"].hide()
        settle(app, 3)
        for tree in window.findChildren(QTreeWidget):
            tree.expandAll()
            tree.header().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
            found = tree.findItems("forearm", Qt.MatchFlag.MatchExactly | Qt.MatchFlag.MatchRecursive)
            if found:
                tree.setCurrentItem(found[0])
        window.controller.set_selected_link("forearm")
        # Pull the camera back so the whole arm is in view.
        for view in window.findChildren(UrdfViewport):
            view._renderer._distance = 2.8
            view._renderer._target = np.array([-0.12, -0.18, 0.38], dtype=np.float32)
            view.update()
        settle(app)

        for slider_widget, value in zip(window.findChildren(_JointSlider), (0.25, 0.68, 0.8, 0.5, 0.62), strict=False):
            for slider in slider_widget.findChildren(QSlider):
                slider.setValue(int(slider.minimum() + value * (slider.maximum() - slider.minimum())))
        settle(app)
        window.grab().save(str(out / "editor.png"))

        for dock in window.findChildren(QDockWidget):
            if dock is window._deck_docks.get("dof"):
                dock.raise_()
        settle(app)
        window.grab().save(str(out / "dof.png"))

    window.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
