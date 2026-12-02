@echo off
cd /d %~dp0

set TOOLS_DIR=..\..\..\..\winapp\tools

python %TOOLS_DIR%\make_resources_py.py

set PATH=%TOOLS_DIR%\rc_compile;%PATH%
set INCLUDE=%TOOLS_DIR%\rc_compile

rc /nologo /fo resources.res resources.rc
rc /nologo /fo menu.res menu.rc
rc /nologo /fo accels.res accels.rc

link /nologo /dll /NOENTRY /MACHINE:X86 resources.res menu.res accels.res /OUT:..\resources.dll

del /Q *.res

::if "%ERRORLEVEL%" NEQ "0" pause
pause
