@echo off
cd /d %~dp0

python -m winapp.tools.rc_compile resources.rc ..

if "%ERRORLEVEL%" NEQ "0" pause
