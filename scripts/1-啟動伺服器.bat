@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0.." || goto failed
set "PYTHONIOENCODING=utf-8"
if not exist "python\python.exe" goto missing
"python\python.exe" launch_server.py
set "rc=%errorlevel%"
popd
pause
exit /b %rc%

:missing
echo Missing python\python.exe - please extract runtime-python.zip here.
popd
:failed
pause
exit /b 1
