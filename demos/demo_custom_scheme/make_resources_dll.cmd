@echo off

REM Requires tar.exe in system path

cd /d %~dp0

set TOOLS_DIR=..\..\winapp\tools

del local.tar.gz 2>nul

REM Make tar.gz
tar -zcf local.tar.gz local

set PATH=%TOOLS_DIR%\rc_compile;%PATH%
set INCLUDE=%TOOLS_DIR%\rc_compile

rc /nologo /fo resources.res resources.rc

link /nologo /dll /NOENTRY /MACHINE:X86 resources.res /OUT:resources.dll

del /Q *.res

::if "%ERRORLEVEL%" NEQ "0" pause
pause
