@echo off
cd /d %~dp0
for /f "delims=" %%v in ('python tools\bump_version.py --current') do set APPVER=%%v
python -m pip install pystray pillow pyinstaller
python tools\make_icon.py
python tools\check_keymap.py || exit /b 1
python tools\test_legacy.py || exit /b 1
python tools\test_app.py || exit /b 1
python tools\test_reverse.py || exit /b 1
python tools\test_files.py || exit /b 1
python tools\test_ui.py || exit /b 1
python -m PyInstaller --noconsole --onefile --name Akuru --icon assets\app.ico --add-data "LICENSE;." --add-data "assets\icons;assets\icons" --add-data "assets\dict;assets\dict" --paths src src\app.py
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" /DAppVersion=%APPVER% installer.iss
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" /DAppVersion=%APPVER% installer.iss
