# -*- mode: python ; coding: utf-8 -*-

import os
import PySide6

# The Qt plugins come from the PySide6 the build runs with, not from a fixed folder.
_PYSIDE_PLUGINS = os.path.join(os.path.dirname(PySide6.__file__), 'plugins')


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets')] + [(os.path.join(_PYSIDE_PLUGINS, name), 'PySide6/plugins/' + name) for name in ('platforms', 'styles', 'imageformats', 'iconengines')],
    hiddenimports=['PySide6.QtOpenGL', 'PySide6.QtOpenGLWidgets', 'OpenGL.platform.win32'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='HYDRA-UMC_EDITOR-URDF',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
