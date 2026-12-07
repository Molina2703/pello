param(
    [Parameter(Mandatory)][ValidateSet('Preflight', 'Runtime')][string]$Mode,
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-fA-F]{64}$')][string]$ManifestSha256
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$manifest = Join-Path $PSScriptRoot 'FROZEN_HASHES.json'
if ((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash -ne $ManifestSha256) {
    throw 'Manifest SHA-256 does not match the supplied identity'
}
$freeze = Get-Content -LiteralPath $manifest -Raw | ConvertFrom-Json
foreach ($item in $freeze.sha256.PSObject.Properties) {
    $file = Join-Path $repo $item.Name
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $item.Value) {
        throw ('Frozen file changed: ' + $item.Name)
    }
}
if ((Get-FileHash -LiteralPath $freeze.probe_python_path -Algorithm SHA256).Hash -ne $freeze.probe_python_sha256) {
    throw 'Probe interpreter changed'
}
$python = Join-Path $repo '.venv/Scripts/python.exe'
$arguments = @('-B', '-m', 'evaluations.m3_blind_03.run_trial')
if ($Mode -eq 'Preflight') {
    $arguments += '--preflight'
    $seconds = 420
    $output = Join-Path $PSScriptRoot 'preflight_01'
} else {
    $arguments += @('--runtime-go', 'M3-BLIND-03-V1')
    $seconds = 5400
    $output = Join-Path $PSScriptRoot 'execution_03'
    if ($freeze.wall_seconds -ne $seconds -or $freeze.per_sdk_turn_seconds -ne 900) {
        throw 'Frozen deadlines differ from the reviewed Run 03 limits'
    }
    $preflight = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'preflight_01/invocation.json') -Raw | ConvertFrom-Json
    if ($preflight.mode -ne 'Preflight' -or $preflight.exit_code -ne 0 -or $preflight.watchdog_expired -or
        $preflight.manifest_sha256 -ne $ManifestSha256) {
        throw 'Run 03 requires a successful preflight bound to this manifest'
    }
}
# Exclusive creation means an interrupted launch retains its invocation slot.
New-Item -ItemType Directory -Path $output | Out-Null
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:PYTHONNOUSERSITE = '1'
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
Remove-Item Env:PYTHONHOME -ErrorAction SilentlyContinue
$started = [DateTime]::UtcNow
$clock = [Diagnostics.Stopwatch]::StartNew()
$process = Start-Process -FilePath $python -ArgumentList $arguments -WorkingDirectory $repo `
    -WindowStyle Hidden -RedirectStandardOutput (Join-Path $output 'stdout.log') `
    -RedirectStandardError (Join-Path $output 'stderr.log') -PassThru
$remaining = [Math]::Max(0, [int]($seconds * 1000 - $clock.ElapsedMilliseconds))
$expired = -not $process.WaitForExit($remaining)
if ($expired) {
    & "$env:SystemRoot/System32/taskkill.exe" /PID $process.Id /T /F |
        Out-File -LiteralPath (Join-Path $output 'watchdog.log') -Encoding utf8
    [void]$process.WaitForExit(10000)
}
$clock.Stop()
$record = [ordered]@{
    mode = $Mode
    executable = $python
    arguments = $arguments
    cwd = $repo
    start_utc = $started.ToString('o')
    end_utc = [DateTime]::UtcNow.ToString('o')
    duration_seconds = $clock.Elapsed.TotalSeconds
    wall_limit_seconds = $seconds
    watchdog_expired = $expired
    process_id = $process.Id
    process_exited = $process.HasExited
    exit_code = if ($process.HasExited) { $process.ExitCode } else { $null }
    manifest_sha256 = $ManifestSha256.ToLowerInvariant()
}
[IO.File]::WriteAllText((Join-Path $output 'invocation.json'), ($record | ConvertTo-Json -Depth 5),
    [Text.UTF8Encoding]::new($false))
Get-Content -LiteralPath (Join-Path $output 'stdout.log')
Get-Content -LiteralPath (Join-Path $output 'stderr.log')
if ($expired) { exit 124 }
exit $process.ExitCode
