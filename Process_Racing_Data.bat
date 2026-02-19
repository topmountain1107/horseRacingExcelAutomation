@echo off
echo ========================================
echo   Horse Racing Data Processor
echo ========================================
echo.
echo Processing your racing data...
echo.

call env\Scripts\activate.bat && python "c:\Users\1\Videos\British\process_racing_data.py"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Script failed to run!
    echo Make sure Python virtual environment is set up correctly.
    echo.
    pause
) else (
    echo.
    echo Success! Your file should open automatically.
    echo.
    timeout /t 3
)
