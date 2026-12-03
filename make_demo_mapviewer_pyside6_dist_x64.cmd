@echo off
cd /d %~dp0
setlocal EnableDelayedExpansion

REM Config
set APP_NAME=demo_mapviewer_pyside6
set APP_DIR=demos\%APP_NAME%
set EXE_NAME=mapviewer.exe
set ICON=%APP_DIR%\resources\app.ico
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
copy "%APP_DIR%\main.rcc" "dist\%APP_NAME%\%DATA_DIR%\"
copy "%APP_DIR%\main.ui" "dist\%APP_NAME%\%DATA_DIR%\"

echo.
echo ****************************************
echo Optimizing dist folder...
echo ****************************************
del "dist\%APP_NAME%\%DATA_DIR%\api-ms-win-*.dll"
del "dist\%APP_NAME%\%DATA_DIR%\ucrtbase.dll"
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140_1.dll"

del "dist\%APP_NAME%\%DATA_DIR%\unicodedata.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_bz2.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_lzma.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\libcrypto-3.dll"

rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PySide6\translations"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\generic"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\iconengines"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\imageformats"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\networkinformation"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\platforminputcontexts"
rd /q /s "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\tls"

del "dist\%APP_NAME%\%DATA_DIR%\shiboken6\MSVCP140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\shiboken6\VCRUNTIME140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\shiboken6\VCRUNTIME140_1.dll"

del "dist\%APP_NAME%\%DATA_DIR%\PySide6\MSVCP140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\MSVCP140_1.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\MSVCP140_2.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\VCRUNTIME140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\VCRUNTIME140_1.dll"

del "dist\%APP_NAME%\%DATA_DIR%\PySide6\opengl32sw.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6Network.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6Pdf.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6Qml.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6QmlMeta.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6QmlModels.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6QmlWorkerScript.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6Quick.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6Svg.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\Qt6VirtualKeyboard.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\QtNetwork.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\QtOpenGL.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\QtOpenGLWidgets.pyd"

del "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\platforms\qdirect2d.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\platforms\qminimal.dll"
del "dist\%APP_NAME%\%DATA_DIR%\PySide6\plugins\platforms\qoffscreen.dll"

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
