@echo off
cd /d %~dp0
setlocal EnableDelayedExpansion

REM Config
set APP_NAME=demo_mapviewer_pyqt5
set APP_DIR=%APP_NAME%
set EXE_NAME=mapviewer.exe
set ICON=%APP_DIR%\resources\app.ico
set DATA_DIR=data

REM Cleanup dist folder
rd /s /q "dist\%APP_NAME%" 2>nul
del "dist\%APP_NAME%-portable-x64.7z" 2>nul

REM OPTIONAL: "Compile" winapp constants and functions - saves some KB of memory and speeds up app loading.
rd /s /q "%TMP%\winapp" 2>nul
for /F "delims=" %%a in ('python -c "import winapp;print(winapp.__path__[0])"') do set "WINAPP_DIR=%%a"
xcopy /e "%WINAPP_DIR%" "%TMP%\winapp\" >nul
python -m winapp.tools.compile_const "%TMP%\winapp" "%APP_DIR%"
python -m winapp.tools.compile_dlls "%TMP%\winapp" "%APP_DIR%"

echo.
echo ****************************************
echo Running pyinstaller...
echo ****************************************
pyinstaller --noupx -w -n "%APP_NAME%" -i "%ICON%" -D "%APP_DIR%\main.py" -p "%TMP%" --contents-directory %DATA_DIR% ^
--exclude-module comtypes ^
--exclude-module calendar ^
--exclude-module compression ^
--exclude-module email ^
--exclude-module http ^
--exclude-module inspect ^
--exclude-module urllib ^
--exclude-module zipfile

rd /s /q "%TMP%\winapp" 2>nul
ren "dist\%APP_NAME%\%APP_NAME%.exe" "%EXE_NAME%"

echo.
echo ****************************************
echo Copying resources...
echo ****************************************
for /F "delims=" %%a in ('python -c "import webview2;print(webview2.__path__[0])"') do set "WEBVIEW2_DIR=%%a"
copy "%WEBVIEW2_DIR%\native\win-amd64\webview2_loader.dll" "dist\%APP_NAME%\%DATA_DIR%\"
copy "%APP_DIR%\main.rcc" "dist\%APP_NAME%\%DATA_DIR%\"
copy "%APP_DIR%\main.ui" "dist\%APP_NAME%\%DATA_DIR%\"

echo.
echo ****************************************
echo Optimizing dist folder...
echo ****************************************
del "dist\%APP_NAME%\%DATA_DIR%\api-ms-win-*.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\ucrtbase.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140_1.dll" 2>nul

del "dist\%APP_NAME%\%DATA_DIR%\libcrypto-3.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\libssl-3.dll" 2>nul
::del "dist\%APP_NAME%\%DATA_DIR%\select.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\unicodedata.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_bz2.pyd" 2>nul
::del "dist\%APP_NAME%\%DATA_DIR%\_decimal.pyd" 2>nul
::del "dist\%APP_NAME%\%DATA_DIR%\_hashlib.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_lzma.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_queue.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_socket.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_wmi.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_ssl.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_zstd.pyd" 2>nul

rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PyQt5\uic"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\translations"

rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\plugins\generic"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\plugins\iconengines"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\plugins\imageformats"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\plugins\platformthemes"

del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\plugins\platforms\qminimal.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\plugins\platforms\qoffscreen.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\plugins\platforms\qwebgl.dll"

del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\d3dcompiler_47.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\libEGL.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\libGLESv2.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\opengl32sw.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\Qt5DBus.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\Qt5Network.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\Qt5Qml.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\Qt5QmlModels.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\Qt5Quick.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\Qt5Svg.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\Qt5WebSockets.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\VCRUNTIME140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\VCRUNTIME140_1.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\MSVCP140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PyQt5\Qt5\bin\MSVCP140_1.dll"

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
