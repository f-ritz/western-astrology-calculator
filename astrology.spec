# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, collect_data_files
from pathlib import Path
datas=[]; binaries=[]; hidden=[]
for package in ("timezonefinder","tzdata"):
    d,b,h=collect_all(package)
    datas+=d; binaries+=b; hidden+=h
icon=Path("icon.ico")
a=Analysis(["astrology_gui_fixed.py"],pathex=["."],binaries=binaries,datas=datas,
           hiddenimports=hidden+["swisseph"],hookspath=[],runtime_hooks=[],excludes=["kerykeion","customtkinter"],noarchive=False)
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,a.binaries,a.datas,[],name="Western_Astrology_Calculator",
        debug=False,strip=False,upx=False,console=False,icon=str(icon) if icon.exists() else None)
