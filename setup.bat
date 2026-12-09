@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ================================================
echo   VOID.ASCII by moneygen - ek baar ka setup
echo ================================================
set "PY=python"
where python >nul 2>nul || set "PY=py"
%PY% --version
if errorlevel 1 (
  echo.
  echo Python nahi mila! python.org se Python 3.12 install karo
  echo ^(install karte waqt "Add Python to PATH" tick karna^), phir setup.bat dobara chalao.
  pause
  exit /b 1
)
echo.
echo Libraries install ho rahi hain...
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo Install fail hua. Ye try karo: %PY% -m pip install --user -r requirements.txt
  pause
  exit /b 1
)
echo.
%PY% -c "import cv2, numpy, PIL, imageio_ffmpeg, yt_dlp; print('Sab libraries OK')"
echo.
echo Setup ho gaya! Ab run.bat double-click karo.
pause
