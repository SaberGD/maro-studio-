# CI: the app opens its window and is still running a while later.
param([Parameter(Mandatory)][string]$Exe)
$p = Start-Process -FilePath $Exe -WorkingDirectory (Split-Path $Exe) -PassThru
$null = $p.Handle # keeps ExitCode readable
$shown = $false
foreach ($i in 1..60) {
    Start-Sleep -Seconds 1
    $p.Refresh()
    if ($p.HasExited) { break }
    if ($p.MainWindowHandle -ne 0) { $shown = $true; break }
}
# The three apps start with the window: let them.
if ($shown) { Start-Sleep -Seconds 20; $p.Refresh() }
$log = Join-Path (Split-Path $Exe) 'HORIX-Data\logs\photocraft.log'
if (Test-Path $log) { Get-Content $log -Tail 30 }
if ($p.HasExited) { Write-Host ("::error::the app closed by itself (exit 0x{0:X8})" -f $p.ExitCode); exit 1 }
Stop-Process -Id $p.Id -Force
if (-not $shown) { Write-Host '::error::no window after 60 seconds'; exit 1 }
Write-Host 'the window opened and stayed open'
