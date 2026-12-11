@echo off
setlocal
set "APP=%LOCALAPPDATA%\FabricaDeReceitas\app-35.0.0\FabricaReceitas.exe"
if exist "%APP%" (start "" "%APP%" --launch) else (start "" "%~dp0FabricaReceitas-Setup-Windows-x64.exe")
