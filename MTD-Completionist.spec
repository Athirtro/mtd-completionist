# -*- mode: python ; coding: utf-8 -*-

"""Configuración de PyInstaller para crear el .exe de Windows.

Uso (en Windows):
    pyinstaller --noconfirm MTD-Completionist.spec
"""

import sys

hiddenimports = ["clr_loader"]

if sys.platform == "win32":
    # pywebview importa estos módulos dinámicamente según el sistema operativo.
    hiddenimports += [
        "webview.platforms.winforms",
        "webview.platforms.edgechromium",
    ]

a = Analysis(
    ["app.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("ui", "ui"),
        ("assets/icono.ico", "assets"),
    ],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "gi",
        "PyQt5",
        "PyQt6",
        "PySide2",
        "PySide6",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="MTD-Completionist",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="assets/icono.ico",
)
