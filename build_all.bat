@echo off
REM ==================================================================
REM  WebP Converter Pro - one-click BUILD + INSTALLER bundling script
REM  Author: pinkythegawd (MikePinku)
REM  Outputs everything into  \dist\releases\ :
REM     - WebPConverterPro.exe                (portable, from PyInstaller)
REM     - WebPConverterPro-Setup-vX.Y.Z.exe   (Inno Setup wizard installer)
REM     - WebPConverterPro-vX.Y.Z.msi         (WiX/Windows Installer)
REM  Upload both installers to GitHub Releases:
REM     gh release create v1.1.0 dist\releases\WebPConverterPro-Setup-v1.1.0.exe ^
REM                              dist\releases\WebPConverterPro-v1.1.0.msi ^
REM                              dist\releases\WebPConverterPro.exe ^
REM         --title "v1.1.0 - ..." --notes "..."
REM ==================================================================
setlocal enabledelayedexpansion
cd /d "%~dp0"
set VERSION=1.1.0

echo [1/7] Checking build tools...
python --version            >nul 2>&1 || (echo Python 3.10+ required & pause & exit /b 1)
where iscc >nul 2>&1 && set INNO_FOUND=1 || set INNO_FOUND=0
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set INNO_FOUND=1
where candle >nul 2>&1 && set WIX_FOUND=1 || set WIX_FOUND=0
if exist "%WIX%\bin\candle.exe" set WIX_FOUND=1
echo.    Inno: %INNO_FOUND%   WiX: %WIX_FOUND%

echo [2/7] Installing Python dependencies...
python -m pip install -r requirements.txt  --quiet
python -m pip install pyinstaller          --quiet

echo [3/7] Generating custom assets + installer images...
python scripts\generate_assets.py          >nul
python scripts\generate_installer_images.py >nul

echo [4/7] Cleaning previous builds...
if exist build       rmdir /s /q build
if exist dist        rmdir /s /q dist
if exist installer\build rmdir /s /q installer\build

echo [5/7] Compiling portable .exe with PyInstaller...
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name "WebPConverterPro" ^
    --icon "assets\favicon.ico" ^
    --add-data "assets;assets" ^
    --version-file "build_assets\version.txt" ^
    main.py
if errorlevel 1 ( echo PyInstaller failed & pause & exit /b 1 )

if not exist dist\releases mkdir dist\releases

echo [6/7] Compiling Inno Setup Wizard installer...
if %INNO_FOUND%==1 (
    %ISCC% "installer\WebPConverterPro.iss" /DMyAppVersion=%VERSION%
    if errorlevel 1 ( echo Inno failed & pause & exit /b 1 )
) else (
    echo Skipping Inno Setup ^(install https://jrsoftware.org/isdl.php^)
)

echo [7/7] Compiling WiX MSI installer...
if %WIX_FOUND%==1 (
    pushd installer
    candle.exe -arch x64 -o WebPConverterPro.wixobj WebPConverterPro.wxs -dVersion=%VERSION%
    if errorlevel 1 ( popd & echo WiX candle failed & pause & exit /b 1 )
    light.exe -ext WixUIExtension -o "..\dist\releases\WebPConverterPro-v%VERSION%.msi" ^
              WebPConverterPro.wixobj
    if errorlevel 1 ( popd & echo WiX light failed & pause & exit /b 1 )
    popd
) else (
    echo Skipping WiX ^(install https://wixtoolset.org/releases/^)
)

echo.
echo ============================================
echo  Build complete! Staged in  dist\releases :
type nul
dir /b dist\releases
echo ============================================
echo.
echo Publish to GitHub Releases:
echo    gh release create v%VERSION% ^
echo         "dist\releases\WebPConverterPro-Setup-v%VERSION%.exe" ^
echo         "dist\releases\WebPConverterPro-v%VERSION%.msi" ^
echo         "dist\releases\WebPConverterPro.exe" ^
echo         --title "v%VERSION% - New Features" --notes "..."
pause
