@echo off
cd /d %~dp0
setlocal EnableDelayedExpansion

REM Config
set APP_NAME=demo_mapviewer_wxpython
set APP_DIR=%APP_NAME%
set EXE_NAME=mapviewer.exe
set ICON=%APP_DIR%\app.ico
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
copy "%APP_DIR%\app.ico" "dist\%APP_NAME%\%DATA_DIR%\"

echo.
echo ****************************************
echo Optimizing dist folder...
echo ****************************************
del "dist\%APP_NAME%\%DATA_DIR%\api-ms-win-*.dll"
del "dist\%APP_NAME%\%DATA_DIR%\ucrtbase.dll"
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140.dll"
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140_1.dll"
del "dist\%APP_NAME%\%DATA_DIR%\MSVCP140.dll"

del "dist\%APP_NAME%\%DATA_DIR%\libcrypto-3.dll"
del "dist\%APP_NAME%\%DATA_DIR%\unicodedata.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_bz2.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_lzma.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\libssl-3.dll"
del "dist\%APP_NAME%\%DATA_DIR%\_ssl.pyd
del "dist\%APP_NAME%\%DATA_DIR%\_asyncio.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\_multiprocessing.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\wx\wxmsw332u_html_vc140_x64.dll"
del "dist\%APP_NAME%\%DATA_DIR%\wx\_adv.cp312-win_amd64.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\wx\_html.cp312-win_amd64.pyd"
del "dist\%APP_NAME%\%DATA_DIR%\wx\_msw.cp312-win_amd64.pyd"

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
