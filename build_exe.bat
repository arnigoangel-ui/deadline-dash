@echo off
REM build_exe.bat - builds dist\DeadlineDash.exe. Run it from the project folder: .\build_exe.bat
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed --name DeadlineDash --add-data "assets;assets" main.py
echo.
echo Done! Your game is in the dist folder: dist\DeadlineDash.exe
pause
