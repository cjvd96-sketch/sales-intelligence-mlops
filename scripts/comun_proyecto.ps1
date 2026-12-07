Set-StrictMode -Version 2.0
$script:ProjectRoot = Split-Path -Parent $PSScriptRoot
$script:RuntimeDir = Join-Path $script:ProjectRoot 'runtime'
function Enter-AutomationLock {
    try { return [System.IO.File]::Open((Join-Path $script:RuntimeDir 'automatizacion.lock'), [System.IO.FileMode]::OpenOrCreate, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None) }
    catch { throw 'Ya hay otra operacion de inicio o detencion en curso.' }
}
function Write-Log([string]$Message, [string]$Level = 'INFO') {
    $line = '{0} [{1}] {2}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'), $Level, $Message
    Write-Host $line
    if ($script:LogFile) { Add-Content -LiteralPath $script:LogFile -Value $line -Encoding UTF8 }
}
function Find-Executable([string]$Command, [string[]]$Candidates) {
    $found = Get-Command $Command -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found -and (Test-Path -LiteralPath $found.Source -PathType Leaf)) { return $found.Source }
    foreach ($candidate in $Candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Leaf)) { return (Resolve-Path -LiteralPath $candidate).Path }
    }
    return $null
}
function Get-Http([string]$Uri, [int]$TimeoutSeconds = 5) {
    try { return Invoke-WebRequest -Uri $Uri -UseBasicParsing -TimeoutSec $TimeoutSeconds -ErrorAction Stop }
    catch { return $null }
}
function Test-PortInUse([int]$Port) {
    $listeners = [System.Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners()
    return [bool](@($listeners | Where-Object { $_.Port -eq $Port }).Count -gt 0)
}
function Wait-Http([string]$Uri, [int]$Seconds) {
    $end = (Get-Date).AddSeconds($Seconds)
    do { $answer = Get-Http $Uri 4; if ($answer -and $answer.StatusCode -eq 200) { return $true }; Start-Sleep -Seconds 2 } while ((Get-Date) -lt $end)
    return $false
}
function Get-QuickTunnelUrl([string]$Text) {
    $found = [regex]::Match($Text, '(?i)https://[a-z0-9]+(?:-[a-z0-9]+)*\.trycloudflare\.com(?![a-z0-9.\-])')
    if ($found.Success) { return $found.Value.ToLowerInvariant() }
    return $null
}
function Get-ManagedPath([string]$Name) { return (Join-Path $script:RuntimeDir ('process_' + $Name + '.json')) }
function Get-ManagedProcess([string]$Name) {
    $file = Get-ManagedPath $Name
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { return $null }
    try {
        $item = Get-Content -LiteralPath $file -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($item.schema -ne 1 -or $item.name -ne $Name -or $item.project_root -ne $script:ProjectRoot) { return $null }
        $proc = Get-Process -Id ([int]$item.pid) -ErrorAction Stop
        if ($proc.StartTime.ToUniversalTime().Ticks -ne [long]$item.start_ticks) { return $null }
        $cim = Get-CimInstance Win32_Process -Filter ("ProcessId = " + [int]$item.pid) -ErrorAction Stop
        if (-not $cim.ExecutablePath -or -not $cim.CommandLine) { return $null }
        if (-not [string]::Equals($cim.ExecutablePath, [string]$item.executable, [StringComparison]::OrdinalIgnoreCase)) { return $null }
        $commandLine = $cim.CommandLine.Replace('"','')
        switch ($Name) {
            'mlflow' { if ($commandLine -notmatch '(?i)-m\s+mlflow\s+server\b' -or $commandLine -notmatch 'sqlite:///mlflow\.db') { return $null } }
            'streamlit' { if ($commandLine -notmatch '(?i)-m\s+streamlit\s+run\b' -or $commandLine -notmatch '(?i)app\.py') { return $null } }
            'cloudflared' { if ($commandLine -notmatch '(?i)tunnel\s+--url\s+http://127\.0\.0\.1:8501') { return $null } }
            default { return $null }
        }
        return $item
    } catch { return $null }
}
function Start-ManagedProcess([string]$Name, [string]$Executable, [string[]]$Arguments, [string]$WorkingDirectory) {
    if (Get-ManagedProcess $Name) { throw "Ya existe un proceso administrado: $Name" }
    $oldPath = Get-ManagedPath $Name
    if (Test-Path -LiteralPath $oldPath) {
        try { $old = Get-Content -LiteralPath $oldPath -Raw -Encoding UTF8 | ConvertFrom-Json; $oldId = [int]$old.pid }
        catch { throw "El registro previo de $Name no es legible; revise runtime antes de continuar." }
        if (Get-Process -Id $oldId -ErrorAction SilentlyContinue) { throw "Hay un proceso con el PID previo de $Name que no se puede verificar; no se creara otro." }
    }
    $out = Join-Path $script:RuntimeDir ($Name + '.stdout.log')
    $err = Join-Path $script:RuntimeDir ($Name + '.stderr.log')
    $quoted = @($Arguments | ForEach-Object { '"' + ($_ -replace '"','\"') + '"' }) -join ' '
    $proc = Start-Process -FilePath $Executable -ArgumentList $quoted -WorkingDirectory $WorkingDirectory -WindowStyle Hidden -RedirectStandardOutput $out -RedirectStandardError $err -PassThru -ErrorAction Stop
    $item = [ordered]@{ schema = 1; name = $Name; project_root = $script:ProjectRoot; pid = $proc.Id; start_ticks = $proc.StartTime.ToUniversalTime().Ticks; executable = (Resolve-Path -LiteralPath $Executable).Path; started_at = [DateTime]::UtcNow.ToString('o') }
    $item | ConvertTo-Json | Set-Content -LiteralPath (Get-ManagedPath $Name) -Encoding UTF8
    return $item
}
function Stop-ManagedTree([string]$Name) {
    $managed = Get-ManagedProcess $Name
    if (-not $managed) {
        if (Test-Path -LiteralPath (Get-ManagedPath $Name)) { Write-Log "${Name}: existe un registro pero no se pudo verificar la identidad; no se detiene." 'WARN' }
        else { Write-Log "${Name}: no fue iniciado por esta automatizacion; no se detiene." }
        return $false
    }
    # Snapshot only descendants of the validated root. Fail closed if CIM is unavailable.
    $all = @(Get-CimInstance Win32_Process -ErrorAction Stop)
    $frontier = @([int]$managed.pid); $descendants = @()
    while ($frontier.Count -gt 0) {
        $next = @()
        foreach ($parentId in $frontier) {
            foreach ($child in @($all | Where-Object { $_.ParentProcessId -eq $parentId })) {
                $descendants += $child; $next += [int]$child.ProcessId
            }
        }
        $frontier = $next
    }
    [array]::Reverse($descendants)
    foreach ($child in $descendants) {
        if (-not (Get-ManagedProcess $Name)) { throw "La identidad de $Name cambio durante la detencion." }
        try {
            $check = Get-CimInstance Win32_Process -Filter ("ProcessId = " + [int]$child.ProcessId) -ErrorAction Stop
            if ($check.ParentProcessId -eq $child.ParentProcessId -and $check.CreationDate -eq $child.CreationDate) {
                Stop-Process -Id ([int]$child.ProcessId) -ErrorAction Stop
            }
        } catch {
            if (Get-Process -Id ([int]$child.ProcessId) -ErrorAction SilentlyContinue) { throw "No se pudo verificar o detener un descendiente de $Name. Se conserva el registro." }
        }
    }
    if (-not (Get-ManagedProcess $Name)) {
        if (Get-Process -Id ([int]$managed.pid) -ErrorAction SilentlyContinue) { throw "La identidad de $Name cambio antes de detenerlo." }
    } else {
        Stop-Process -Id ([int]$managed.pid) -ErrorAction Stop
        try { Wait-Process -Id ([int]$managed.pid) -Timeout 10 -ErrorAction Stop } catch {
            $stillRunning = Get-Process -Id ([int]$managed.pid) -ErrorAction SilentlyContinue
            if ($stillRunning -and $stillRunning.StartTime.ToUniversalTime().Ticks -eq [long]$managed.start_ticks) { throw "El proceso $Name no termino dentro del tiempo limite." }
        }
    }
    Remove-Item -LiteralPath (Get-ManagedPath $Name) -Force -ErrorAction Stop
    Write-Log "$Name detenido (proceso propio verificado)."
    return $true
}
