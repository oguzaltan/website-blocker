@echo off
:: Builds "Focus Blocker.exe" from "Focus Blocker.pyw" (in the same folder).
cd /d "%~dp0"
echo Installing PyInstaller...
python -m pip install --upgrade pyinstaller || goto :error
echo Building...
python -m PyInstaller --noconfirm --onefile --windowed --uac-admin --name "Focus Blocker" "Focus Blocker.pyw" || goto :error
copy /y "dist\Focus Blocker.exe" "%~dp0" >nul
echo.
echo Done! "Focus Blocker.exe" is in this folder.
pause
exit /b 0

:error
echo.
echo Something went wrong - see the messages above.
pause
exit /b 1
