@echo off
cd /d %~dp0
setlocal EnableDelayedExpansion

REM Config
set APP_NAME=demo_mapviewer_winforms
set APP_DIR=demos\%APP_NAME%
set EXE_NAME=mapviewer.exe
set ICON=%APP_DIR%\app.ico
set DATA_DIR=data

REM Cleanup dist folder
rd /s /q "dist\%APP_NAME%" 2>nul
del "dist\%APP_NAME%-portable-x64.7z" 2>nul

set PYTHONPATH=comtypes_min\src;winapp\src;src

REM "Compile" winapp contants and functions - saves some KB of memory and speeds up app loading.
python winapp\tools\compile_const.py "%APP_DIR%"
python winapp\tools\compile_dlls.py "%APP_DIR%"
ren winapp\src\winapp\const.py __const.py
ren winapp\src\winapp\const_c.py const.py
ren winapp\src\winapp\dlls.py __dlls.py
ren winapp\src\winapp\dlls_c.py dlls.py

echo.
echo ****************************************
echo Running pyinstaller...
echo ****************************************
pyinstaller --noupx -w -n "%APP_NAME%" -i "%ICON%" -D "%APP_DIR%\main.py" --contents-directory %DATA_DIR%

ren winapp\src\winapp\const.py const_c.py
ren winapp\src\winapp\__const.py const.py
ren winapp\src\winapp\dlls.py dlls_c.py
ren winapp\src\winapp\__dlls.py dlls.py

ren "dist\%APP_NAME%\%APP_NAME%.exe" "%EXE_NAME%"

echo.
echo ****************************************
echo Copying resources...
echo ****************************************
copy "src\webview2\native\win-amd64\webview2_loader.dll" "dist\%APP_NAME%\%DATA_DIR%\"

echo.
echo ****************************************
echo Optimizing dist folder...
echo ****************************************
del "dist\%APP_NAME%\%DATA_DIR%\api-ms-win-*.dll"
del "dist\%APP_NAME%\%DATA_DIR%\ucrtbase.dll"
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140_1.dll"

del "dist\%APP_NAME%\%DATA_DIR%\libcrypto-3.dll"
del "dist\%APP_NAME%\%DATA_DIR%\unicodedata.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_asyncio.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_bz2.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_decimal.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_elementtree.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_hashlib.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_lzma.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_multiprocessing.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_overlapped.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_queue.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_ssl.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_wmi.pyd"

rd /q /s "dist\%APP_NAME%\%DATA_DIR%\clr_loader\ffi\dlls\x86"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\wheel-0.45.1.dist-info"

call :create_7z

:done
echo.
echo ****************************************
echo Done.
echo ****************************************
echo.
if "%NOPAUSE%" == "" pause

endlocal
goto :eof


:create_7z
if not exist "C:\Program Files\7-Zip\" (
	echo.
	echo ****************************************
	echo 7z.exe not found at default location, omitting .7z creation...
	echo ****************************************
	exit /B
)
echo.
echo ****************************************
echo Creating .7z archives...
echo ****************************************
cd dist
set PATH=C:\Program Files\7-Zip;%PATH%
7z a "%APP_NAME%-portable-x64.7z" "%APP_NAME%\*"
cd ..
exit /B
