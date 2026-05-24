@echo off
setlocal
chcp 65001 1>NUL
title Fruit Ninja - Install dependencies

cd /d "%~dp0"

set "PY=%USERPROFILE%\.pyenv\pyenv-win\versions\3.11.9\python.exe"
if not exist "%PY%" (
    py -3.11 -V 1>NUL 2>NUL && set "PY=py -3.11"
)
if not exist "%PY%" if not defined PY set "PY=python"

echo Using Python: %PY%
echo Working dir : %CD%
echo.

%PY% -m pip install -r requirements.txt
set "EC=%ERRORLEVEL%"

echo.
if "%EC%"=="0" (
    echo [OK] Install finished. Double-click the Korean run script to play.
) else (
    echo [ERROR] install failed, exit code %EC%
)

echo.
pause
endlocal
