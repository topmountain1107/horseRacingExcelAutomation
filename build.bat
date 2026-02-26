@echo off
echo Installing PyInstaller...
call env\Scripts\activate
pip install pyinstaller

echo.
echo Building executable...
pyinstaller build_app.spec --clean

echo.
echo Build complete! Executable is in the 'dist' folder.
pause
