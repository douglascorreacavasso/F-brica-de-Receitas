param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
& $Python -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependências de build falharam' }
if (!(Get-Command node.exe -ErrorAction SilentlyContinue)) { throw 'Node.js local necessário ao modo criativo CAIN' }
& $Python -m PyInstaller --noconfirm --clean --onedir --windowed --add-data 'src/bridge.cjs;.' --add-data 'src/vendor;vendor' --name FabricaReceitas --icon assets/icone.ico --add-data 'src/cenarios_base.json;.' --add-data 'src/icone.ico;.' --add-data 'src/icone.png;.' src/desktop.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller falhou' }
$compiler = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
if (!(Test-Path $compiler)) { $compiler = Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe' }
if (!(Test-Path $compiler)) { throw 'Instale Inno Setup 6 antes de compilar.' }
& $compiler windows/installer.iss
if ($LASTEXITCODE -ne 0) { throw 'Inno Setup falhou' }
$portable=Join-Path (Resolve-Path dist) 'FabricaReceitas-Portable-Windows-x64.zip'
$exe=Join-Path (Resolve-Path dist) 'FabricaReceitas\FabricaReceitas.exe'
$out=Join-Path (Resolve-Path dist) 'portable-selftest.json'
$p=Start-Process $exe -ArgumentList "--self-test `"$out`"" -PassThru
if (!$p.WaitForExit(60000)) {$p.Kill();throw 'Autoteste portátil excedeu limite'}
if ($p.ExitCode -ne 0 -or !(Test-Path $out)) {throw 'Autoteste portátil falhou'}
& $Python scripts/check_selftest.py $out
if ($LASTEXITCODE -ne 0) {throw 'Resultados portáteis divergentes'}
Compress-Archive -Path 'dist/FabricaReceitas/*' -DestinationPath $portable -Force
Get-FileHash dist/FabricaReceitas-Setup.exe,$portable -Algorithm SHA256 | Format-List
