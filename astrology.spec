# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all
from pathlib import Path

root = Path(SPECPATH).resolve()
icon = root / "icon.ico"
png = root / "icon.png"
for asset in (icon, png):
    if not asset.is_file():
        raise FileNotFoundError(f"Required application icon not found: {asset}")

datas=[(str(icon), "."), (str(png), ".")]
ephe=root / "ephe"
if not (ephe / "manifest.json").is_file():
    raise FileNotFoundError("Run fetch_ephemeris.py before building.")
datas.append((str(ephe), "ephe"))
binaries=[]; hidden=[]
for package in ("timezonefinder","tzdata"):
    d,b,h=collect_all(package)
    datas+=d; binaries+=b; hidden+=h
a=Analysis([str(root / "astrology_gui_fixed.py")],pathex=[str(root)],binaries=binaries,datas=datas,
           hiddenimports=hidden+["swisseph"],hookspath=[],runtime_hooks=[],excludes=["kerykeion","customtkinter"],noarchive=False)
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,a.binaries,a.datas,[],name="Western_Astrology_Calculator",
        debug=False,strip=False,upx=False,console=False,icon=str(icon))
