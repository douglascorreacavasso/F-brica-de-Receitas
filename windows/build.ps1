param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
& $Python -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependências de build falharam' }
& $Python -m PyInstaller --noconfirm --clean --onedir --windowed --name FabricaReceitas --icon assets/icone.ico --add-data 'src/cenarios_base.json;.' --add-data 'src/icone.ico;.' --add-data 'src/icone.png;.' src/desktop.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller falhou' }
$compiler = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
if (!(Test-Path $compiler)) { throw 'Instale Inno Setup 6 antes de compilar.' }
& $compiler windows/installer.iss
if ($LASTEXITCODE -ne 0) { throw 'Inno Setup falhou' }
Get-FileHash dist/FabricaReceitas-Setup.exe -Algorithm SHA256 | Format-List
