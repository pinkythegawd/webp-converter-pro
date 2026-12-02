@echo off
REM ============================================================
REM  WebP Converter Pro - one-click Windows build script
REM  Program made by pinkythegawd (MikePinku)
REM  Builds a standalone .exe with all assets embedded.
REM ============================================================
setlocal
cd /d "%~dp0"

echo [1/5] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python 3.10+ is required. Install it from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [2/5] Installing dependencies...
python -m pip install --upgrade pip >nul
python -m pip install -r requirements.txt
if errorlevel 1 ( echo Dependency install failed. & pause & exit /b 1 )

echo [3/5] Generating custom assets (logo, icon, startup sound)...
python scripts\generate_assets.py
if errorlevel 1 ( echo Asset generation failed. & pause & exit /b 1 )

echo [4/5] Cleaning previous build...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [5/5] Compiling with PyInstaller...
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name "WebPConverterPro" ^
    --icon "assets\favicon.ico" ^
    --add-data "assets;assets" ^
    --version-file "%~dp0build_assets\version.txt" ^
    main.py

if errorlevel 1 ( echo PyInstaller build failed. & pause & exit /b 1 )

echo.
echo Build complete!  Standalone executable:
echo     dist\WebPConverterPro.exe
echo.
pause
