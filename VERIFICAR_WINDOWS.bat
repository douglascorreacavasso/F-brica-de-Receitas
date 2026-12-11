@echo off
setlocal
cd /d "%~dp0"
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $line=(Get-Content SHA256SUMS.txt | Where-Object {$_ -match 'FabricaReceitas-Setup-Windows-x64.exe$'}); if (!$line -or (Get-FileHash 'FabricaReceitas-Setup-Windows-x64.exe' -Algorithm SHA256).Hash.ToLower() -ne ($line -split ' +')[0]) {exit 1}"
if errorlevel 1 (echo Hash divergente. Nao execute o instalador. & pause & exit /b 1)
start "" /wait "%~dp0FabricaReceitas-Setup-Windows-x64.exe" --verify
if errorlevel 1 (echo Autoteste falhou ou programa nao instalado. & pause & exit /b 1)
echo Instalador integro e 12 motores aprovados.
pause
