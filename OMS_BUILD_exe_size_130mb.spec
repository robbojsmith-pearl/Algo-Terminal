# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# ----------------------------------------
# 1) Entry point (relative)
# ----------------------------------------
main_script = os.path.join('src', 'oms', 'oms.py')

# ----------------------------------------
# 2) Project root = folder containing .spec (current working directory)
# ----------------------------------------
project_root = os.getcwd()

# ----------------------------------------
# 3) Local IB API bundle (relative path)
#    Adjust this relative path if your project stores ibapi in a different folder.
# ----------------------------------------
local_ibapi_path = os.path.join(
    project_root,
    'src', 'ib_api', 'src', 'ibapi', 'IBJts', 'source', 'pythonclient', 'ibapi'
)

# ----------------------------------------
# 4) Hidden imports
# ----------------------------------------
hiddenimports = []

# include everything from src/ to reduce missing-imports risk
try:
    hiddenimports += collect_submodules('src')
except Exception:
    # best-effort; if `src` cannot be scanned we continue
    pass

# include ibapi/protobuf submodules where possible
for pkg in ('ibapi', 'google.protobuf'):
    try:
        hiddenimports += collect_submodules(pkg)
    except Exception:
        hiddenimports.append(pkg)

# remove duplicates
hiddenimports = list(set(hiddenimports))

# ----------------------------------------
# 5) Data files
# ----------------------------------------
datas = []

# collect PyQt6 data files (plugins, translations, etc.)
try:
    datas += collect_data_files('PyQt6')
except Exception:
    pass

# ---- Include local IB API bundle files (if present) ----
if os.path.isdir(local_ibapi_path):
    for root, dirs, files in os.walk(local_ibapi_path):
        rel_dir = os.path.relpath(root, local_ibapi_path)
        target_dir = 'ibapi' if rel_dir in ('.', '') else os.path.join('ibapi', rel_dir)
        for f in files:
            datas.append((os.path.join(root, f), target_dir))
else:
    # do not fail the build — just warn
    print(f"[WARN] IBAPI bundle not found at: {local_ibapi_path}. Proceeding without local bundle.")

# ----------------------------------------
# 6) Analysis
# ----------------------------------------
a = Analysis(
    [main_script],
    pathex=[project_root],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False
)

# ----------------------------------------
# 7) Build (EXE only — run pyinstaller with --onefile to produce onefile)
# ----------------------------------------
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    name='Algo_Terminal',
    debug=False,
    strip=False,
    upx=False,
    console=True  # set to False for GUI-only; you previously used console=True
)

# Note:
# For a onefile build run PyInstaller using the --onefile switch. When building from the spec,
# use: `pyinstaller --clean --onefile OMS_BUILD.spec`
# This spec includes everything needed; the --onefile switch makes the final exe bundle into a single file.
