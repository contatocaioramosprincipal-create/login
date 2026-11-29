$ErrorActionPreference = 'Stop'
$homeDir = Join-Path $env:USERPROFILE 'AXIS\HybridStudio'
New-Item -ItemType Directory -Force -Path $homeDir | Out-Null
$python = (Get-Command python.exe -ErrorAction Stop).Source
& $python -c "import sys; assert sys.version_info >= (3,11)"
if ($LASTEXITCODE -ne 0) { throw 'Python 3.11+ required' }
Get-Command ffmpeg.exe,ffprobe.exe -ErrorAction Stop | Out-Null
foreach ($name in @('engine.py','finish.py','queue_runner.py','import_candidates.py','sources.json')) {
    Copy-Item (Join-Path $PSScriptRoot $name) (Join-Path $homeDir $name) -Force
}
foreach ($name in @('media','queue','exports','reports','candidates')) {
    New-Item -ItemType Directory -Force -Path (Join-Path $homeDir $name) | Out-Null
}
if (!(Test-Path (Join-Path $homeDir 'catalog.json'))) {
    '{"assets":[]}' | Set-Content -Encoding ASCII (Join-Path $homeDir 'catalog.json')
}
& $python (Join-Path $homeDir 'queue_runner.py') $homeDir
if ($LASTEXITCODE -ne 0) { throw 'Runner preflight failed' }
$action = New-ScheduledTaskAction -Execute $python -Argument ('"'+(Join-Path $homeDir 'queue_runner.py')+'" "'+$homeDir+'"') -WorkingDirectory $homeDir
$trigger = New-ScheduledTaskTrigger -Daily -At 12:00AM
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 7)
Register-ScheduledTask -TaskName 'AXIS Hybrid Studio Night Queue' -Action $action -Trigger $trigger -Settings $settings -Description 'Approved local media only; zero paid service; no auto promotion' -User ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -Force | Out-Null
Get-ScheduledTask -TaskName 'AXIS Hybrid Studio Night Queue' | Select-Object TaskName,State
& $python (Join-Path $homeDir 'import_candidates.py') $homeDir
if ($LASTEXITCODE -ne 0) { Write-Warning 'Candidate import failed; queue remains installed but no Gold assets promoted.' }
