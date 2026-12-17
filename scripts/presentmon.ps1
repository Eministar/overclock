param([ValidateSet('A','E','C')]$Variant='A',[int]$Seconds=120)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
$pm=(Resolve-Path lab/PresentMon.exe).Path
if ((Get-FileHash $pm).Hash -ne '809c339627136cb618b1c702a330045614d90bed42a9a4c74f0d817d8142845a') {throw 'PresentMon hash mismatch'}
$game=@(Get-Process FiveM* -ErrorAction SilentlyContinue | Where-Object ProcessName -Match 'GTAProcess|GameProcess')
if ($game.Count -ne 1) {throw 'Start FiveM and connect to the lab first'}
$out=Join-Path $PSScriptRoot "../reports/PresentMon-$Variant-$(Get-Date -Format yyyyMMdd-HHmmss).csv"
$argsList=@('--process_id',$game[0].Id,'--session_name','OCFrames','--timed',$Seconds,'--terminate_after_timed','--no_console_stats','--v1_metrics','--output_file',('"{0}"' -f $out))
$p=Start-Process -FilePath $pm -ArgumentList $argsList -Verb RunAs -WindowStyle Hidden -PassThru -Wait
if ($p.ExitCode -or !(Test-Path $out)){throw 'Capture failed'}
Write-Output $out
