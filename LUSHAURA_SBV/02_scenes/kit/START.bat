@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set UV_LINK_MODE=copy
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where uv >nul 2>nul
if errorlevel 1 powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
where uv >nul 2>nul
if errorlevel 1 goto fail
if not exist .venv\Scripts\python.exe uv venv --python 3.13 .venv
if errorlevel 1 goto fail
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe 02_scenes\render_final.py %*
echo.
pause
exit /b
:fail
echo.
echo SETUP FAILED - please send a photo of this window
pause
