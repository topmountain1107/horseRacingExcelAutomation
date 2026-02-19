@echo off
echo ========================================
echo   Update Daily Scorecard Master
echo ========================================
echo.
echo Cleaning CSV files and updating your master spreadsheet...
echo.

call env\Scripts\activate.bat && python "c:\Users\1\Videos\British\update_master_scorecard.py"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Script failed!
    echo.
    pause
) else (
    echo.
    echo Success! Opening your master file...
    echo.
    timeout /t 2
)
