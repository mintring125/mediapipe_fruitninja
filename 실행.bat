@echo off
setlocal
chcp 65001 1>NUL
title Fruit Ninja - MediaPipe

cd /d "%~dp0"

set "PY=%USERPROFILE%\.pyenv\pyenv-win\versions\3.11.9\python.exe"
if not exist "%PY%" (
    py -3.11 -V 1>NUL 2>NUL && set "PY=py -3.11"
)
if not exist "%PY%" if not defined PY set "PY=python"

echo Using Python: %PY%
echo Working dir : %CD%
echo.

%PY% main.py
set "EC=%ERRORLEVEL%"

echo.
if not "%EC%"=="0" (
    echo [ERROR] exit code %EC%
    echo  - Make sure no other app uses the webcam ^(Zoom/Teams/OBS^).
    echo  - If modules are missing, run the install script first.
)

echo.
pause
endlocal
