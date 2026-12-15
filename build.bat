@echo off
setlocal
cd /d "%~dp0"
title Astral Bureau - Western Astrology Calculator Builder
py -3.11 -m venv .venv || goto :failed
call .venv\Scripts\activate.bat || goto :failed
python -m pip install -r requirements.txt pyinstaller==6.11.1 || goto :failed
python -m unittest discover -v || goto :failed
python build_exe.py || goto :failed
start /wait "" "dist\Western_Astrology_Calculator.exe" --self-test
if errorlevel 1 goto :failed
echo Build complete: dist\Western_Astrology_Calculator.exe
pause
exit /b 0
:failed
echo Build failed. Review the output above.
pause
exit /b 1
