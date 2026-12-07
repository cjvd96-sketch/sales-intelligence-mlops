[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PythonPath)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'comun_proyecto.ps1')
$script:LogFile = $null
$script:RuntimeDir = Join-Path $script:RuntimeDir 'prueba_proceso_aislado'
New-Item -ItemType Directory -Force -Path $script:RuntimeDir | Out-Null
# This is a sleeping test helper, not a service. The extra marker exercises process identity checks.
$fake = Start-ManagedProcess 'streamlit' $PythonPath @('-c','import time; time.sleep(45)','-m streamlit run app.py') $script:ProjectRoot
try {
    Start-Sleep -Seconds 1
    if (-not (Get-ManagedProcess 'streamlit')) { throw 'El proceso auxiliar no supero la verificacion de identidad.' }
    if (-not (Stop-ManagedTree 'streamlit')) { throw 'No se detuvo el proceso auxiliar administrado.' }
    Start-Sleep -Milliseconds 500
    if (Get-Process -Id ([int]$fake.pid) -ErrorAction SilentlyContinue) { throw 'El proceso auxiliar sigue activo.' }
    Write-Host 'OK: auxiliar propio creado, identificado y detenido; no se modificaron servicios.'
} finally {
    $remaining = Get-Process -Id ([int]$fake.pid) -ErrorAction SilentlyContinue
    if ($remaining -and $remaining.StartTime.ToUniversalTime().Ticks -eq [long]$fake.start_ticks) { Stop-Process -Id ([int]$fake.pid) -ErrorAction SilentlyContinue }
}
