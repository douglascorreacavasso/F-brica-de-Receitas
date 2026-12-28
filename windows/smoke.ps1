$ErrorActionPreference='Stop'
$setup=(Resolve-Path dist/FabricaReceitas-Setup.exe).Path
$parent=if ($env:RUNNER_TEMP) { $env:RUNNER_TEMP } else { $env:TEMP }
$dir=Join-Path $parent ('fabrica-smoke-'+[guid]::NewGuid())
$qa=Join-Path $parent ('fabrica-catalogo-'+[guid]::NewGuid())
python scripts/qa_catalog.py seed $qa
if ($LASTEXITCODE -ne 0) {throw 'Falha ao preparar catálogo QA'}
$env:FABRICA_DADOS=Join-Path $qa 'dados'
$p=Start-Process $setup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',"/DIR=`"$dir`"","/LOG=`"$qa\install.log`"") -PassThru -Wait
if ($p.ExitCode -ne 0) { throw 'Instalação falhou' }
try {
  $exe=Join-Path $dir 'FabricaReceitas.exe'
  $out=Join-Path $dir 'selftest.json'
  $test=Start-Process $exe -ArgumentList "--self-test `"$out`"" -Wait -PassThru
  if ($test.ExitCode -ne 0 -or !(Test-Path $out)) { throw 'Teste dos 12 motores falhou' }
  $results=Get-Content $out -Raw -Encoding UTF8 | ConvertFrom-Json
  if (@($results.PSObject.Properties).Count -ne 12 -or @($results.PSObject.Properties | Where-Object {$_.Value -ne $true}).Count -ne 0) {throw 'Cenário divergente'}
  $ui=Join-Path $dir 'ui-selftest.json'
  $p=Start-Process $exe -ArgumentList "--ui-self-test `"$ui`"" -PassThru
  if (!$p.WaitForExit(120000)) {$p.Kill();throw 'Autoteste gráfico excedeu limite'}
  if (Test-Path $ui) { Copy-Item $ui (Join-Path (Resolve-Path dist) 'windows-ui-selftest.json') }
  if ($p.ExitCode -ne 0 -or !(Test-Path $ui)) { if (Test-Path $ui) {Get-Content $ui -Raw -Encoding UTF8 | Write-Host}; throw 'Autoteste gráfico falhou' }
  $r=Get-Content $ui -Raw -Encoding UTF8 | ConvertFrom-Json
  if ($r.aulas -ne 12 -or !$r.abertura_operacional -or !$r.catalogo_isolado -or !$r.rascunho_e_resultado_preservados) {throw 'Regressão gráfica'}
  Copy-Item $ui (Join-Path (Resolve-Path dist) 'windows-ui-selftest.json')
  $cain=Join-Path $dir 'cain-r24-selftest.json'
  $ct=Start-Process $exe -ArgumentList @('--cain-self-test',('"{0}"' -f $cain)) -PassThru
  if (!$ct.WaitForExit(120000)) { $ct.Kill(); throw 'QA CAIN R24 excedeu limite em CI' }
  if ($ct.ExitCode -ne 0 -or !(Test-Path $cain)) { throw 'QA CAIN R24 congelada falhou' }
  $cr=Get-Content $cain -Raw -Encoding UTF8 | ConvertFrom-Json
  if (!$cr.ok -or !$cr.frozen -or $cr.report.engine -notlike 'CAIN R24*' -or $cr.report.plans.Count -ne 3 -or $cr.report.training -or $cr.report.neural.samples -ne 2) { throw 'Recibo CAIN R24 congelado divergente' }
  Copy-Item $cain (Join-Path (Resolve-Path dist) 'cain-r24-selftest.json')
  python scripts/qa_catalog.py check $qa
  if ($LASTEXITCODE -ne 0) {throw 'Dados alterados na instalação'}
  $reinstall=Start-Process $setup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',"/DIR=`"$dir`"","/LOG=`"$qa\reinstall.log`"") -PassThru -Wait
  if ($reinstall.ExitCode -ne 0) {throw 'Reinstalação falhou'}
  python scripts/qa_catalog.py check $qa
  if ($LASTEXITCODE -ne 0) {throw 'Dados alterados na reinstalação'}
  # Janela real, sem navegador. CI pode precisar de sessão gráfica interativa.
  $gui=Start-Process $exe -PassThru
  try {
    for ($i=0;$i -lt 40;$i++) { Start-Sleep -Milliseconds 500; $gui.Refresh(); if($gui.HasExited){throw 'Desktop encerrou antes de abrir'}; if($gui.MainWindowHandle -ne 0){break} }
    if ($gui.MainWindowHandle -eq 0 -or $gui.MainWindowTitle -notlike '*Receitas*') { throw 'Janela desktop não detectada' }
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class WindowIcon {
 [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);
}
'@
    $h=[WindowIcon]::SendMessage($gui.MainWindowHandle,0x007F,[IntPtr]1,[IntPtr]0)
    if($h -eq [IntPtr]::Zero){$h=[WindowIcon]::SendMessage($gui.MainWindowHandle,0x007F,[IntPtr]0,[IntPtr]0)}
    if($h -eq [IntPtr]::Zero){throw 'Ícone de janela não detectado'}
  } finally { if(!$gui.HasExited){if(!$gui.CloseMainWindow()){ $gui.Kill() }; if(!$gui.WaitForExit(10000)){$gui.Kill()}} }
} finally {
  $uninstall=Join-Path $dir 'unins000.exe'
  if (!(Test-Path $uninstall)) {throw 'Desinstalador ausente'}
  if (Test-Path $uninstall) { $u=Start-Process $uninstall -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART' -PassThru -Wait; if ($u.ExitCode -ne 0) { throw 'Desinstalação falhou' } }
}
python scripts/qa_catalog.py check $qa
if ($LASTEXITCODE -ne 0) {throw 'Dados alterados na desinstalação'}
if (Test-Path (Join-Path $dir 'FabricaReceitas.exe')) {throw 'Executável permaneceu após desinstalação'}
Copy-Item "$qa\*.log" dist/ -ErrorAction SilentlyContinue
@($setup,(Resolve-Path dist/FabricaReceitas-Portable-Windows-x64.zip).Path) | ForEach-Object { $h=(Get-FileHash $_ -Algorithm SHA256).Hash.ToLower(); "$h  $(Split-Path $_ -Leaf)" } | Set-Content dist/SHA256SUMS.txt -Encoding ascii
