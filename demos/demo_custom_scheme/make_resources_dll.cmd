@echo off
cd /d %~dp0

REM Requires tar.exe in system path

REM Make tar.gz
del local.tar.gz 2>nul
tar -zcf local.tar.gz local

python -m winapp.tools.rc_compile resources.rc .

if "%ERRORLEVEL%" NEQ "0" pause
