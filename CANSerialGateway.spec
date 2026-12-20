# -*- mode: python ; coding: utf-8 -*-
"""
CANSerialGateway.spec

Build with:
    pyinstaller --noconfirm CANSerialGateway.spec

Run this from the UV_CANSerial_Gateway project root (the same folder this
.spec file lives in), with the project's venv activated.

This bakes in every fix discovered while getting the CAN-only CANableView
sibling project working as a frozen exe:

  1. candle / candle_api collected explicitly (their entry-point-based
     backend registration with python-can is not reliably auto-detected
     by PyInstaller's static import analysis).
  2. candle_api's compiled bindings .pyd added as an explicit binary,
     since native extension modules are sometimes missed even by
     --collect-all depending on how they're laid out on disk.
  3. pyserial (serial.tools.list_ports and friends) collected explicitly
     for the same reason -- it also does some platform-specific dynamic
     module loading (serial.tools.list_ports_windows etc.) that static
     analysis can under-detect.
  4. The app icon bundled as data so the code's _resource_path() lookup
     (sys._MEIPASS-aware) can find it at runtide -- it is ALSO passed to
     --icon-equivalent (the `icon=` kwarg below) so the .exe file itself
     carries the icon too.

If you hit a NEW "interface not supported" / ImportError after this builds,
re-run the diagnostic steps from earlier (check pip list, check
importlib.metadata entry points for the missing interface name, locate its
real module path, then add it to hiddenimports/collect_all below) rather
than guessing -- that's what got CANableView working.
"""

from PyInstaller.utils.hooks import collect_all

block_cipher = None

# --- collect everything for the packages whose backend/plugin discovery
# needs explicit help (see module docstring above) -------------------------
can_datas, can_binaries, can_hidden = collect_all("can")
candle_datas, candle_binaries, candle_hidden = collect_all("candle")
candle_api_datas, candle_api_binaries, candle_api_hidden = collect_all("candle_api")
serial_datas, serial_binaries, serial_hidden = collect_all("serial")

all_datas = can_datas + candle_datas + candle_api_datas + serial_datas
all_binaries = can_binaries + candle_binaries + candle_api_binaries + serial_binaries
all_hidden = can_hidden + candle_hidden + candle_api_hidden + serial_hidden

# Bundle the app icon as a runtime resource, so _resource_path("app_icon.ico")
# in canable_tool_app.py can find it inside the frozen --onefile temp dir
# (sys._MEIPASS) at runtime. Destination "." puts it at the bundle root,
# matching _resource_path()'s expectation.
all_datas += [("app_icon.ico", ".")]

# Explicit binary for candle_api's compiled extension, as a belt-and-suspenders
# guarantee on top of collect_all("candle_api") above. Update the source path
# here if your venv's Python version differs from cp313 (check the actual
# filename under venv\Lib\site-packages\candle_api\ if this build fails to
# find it -- look for *.pyd file matching your interpreter version).
all_binaries += [
    (r"venv\Lib\site-packages\candle_api\bindings.cp313-win_amd64.pyd", "candle_api"),
]

a = Analysis(
    ["canable_tool_app.py"],
    pathex=[],
    binaries=all_binaries,
    datas=all_datas,
    hiddenimports=all_hidden + [
        "candle.candle_bus",
        "candle_api",
        "candle_api.bindings",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="CANSerialGateway",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,        # windowed app -- flip to True temporarily if you
                           # need to see a startup traceback while debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="app_icon.ico",   # sets the .exe file's own icon (Explorer/taskbar)
)
