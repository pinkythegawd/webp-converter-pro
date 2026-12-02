@echo off
set INNO_FOUND=0
set ISCC=
if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set ISCC="%ProgramFiles%\Inno Setup 7\ISCC.exe"
if not "%ISCC%"=="" set INNO_FOUND=1
echo innofound=%INNO_FOUND%
