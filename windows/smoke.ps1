$ErrorActionPreference='Stop'
$setup=(Resolve-Path dist/FabricaReceitas-Setup.exe).Path
$parent=if ($env:RUNNER_TEMP) { $env:RUNNER_TEMP } else { $env:TEMP }
$dir=Join-Path $parent ('fabrica-smoke-'+[guid]::NewGuid())
$env:FABRICA_DADOS=Join-Path $dir 'dados-teste'
$p=Start-Process $setup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',"/DIR=`"$dir`"") -PassThru -Wait
if ($p.ExitCode -ne 0) { throw 'Instalação falhou' }
try {
  $exe=Join-Path $dir 'FabricaReceitas.exe'
  $out=Join-Path $dir 'selftest.json'
  $test=Start-Process $exe -ArgumentList "--self-test `"$out`"" -Wait -PassThru
  if ($test.ExitCode -ne 0 -or !(Test-Path $out)) { throw 'Teste dos 12 motores falhou' }
  $results=Get-Content $out -Raw | ConvertFrom-Json
  if (@($results.PSObject.Properties).Count -ne 12 -or @($results.PSObject.Properties | Where-Object {$_.Value -ne $true}).Count -ne 0) {throw 'Cenário divergente'}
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
  if (Test-Path $uninstall) { $u=Start-Process $uninstall -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART' -PassThru -Wait; if ($u.ExitCode -ne 0) { throw 'Desinstalação falhou' } }
}
$hash=(Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
"$hash  FabricaReceitas-Setup.exe" | Set-Content dist/SHA256SUMS.txt -Encoding ascii
