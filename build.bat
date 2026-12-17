@echo off
cd /d %~dp0
python -m pip install pystray pillow pyinstaller
python -m PyInstaller --noconsole --onefile --name SinhalaTyper --paths src src\app.py
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" installer.iss
