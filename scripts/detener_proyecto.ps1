[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'comun_proyecto.ps1')
New-Item -ItemType Directory -Path $script:RuntimeDir -Force | Out-Null
$script:LogFile = Join-Path $script:RuntimeDir 'detencion.log'
$lockHandle = $null
try { $lockHandle = Enter-AutomationLock } catch { Write-Log $_.Exception.Message 'ERROR'; exit 1 }
try {
$failures = 0
$stoppedNames = @()
Write-Log 'Detencion selectiva: solo procesos creados por esta automatizacion y cuya identidad se pueda verificar.'
foreach ($name in @('cloudflared','streamlit','mlflow')) {
    try {
        $stopped = Stop-ManagedTree $name
        if ($stopped) { $stoppedNames += $name }
        if ($name -eq 'cloudflared' -and $stopped) {
            $urlFile = Join-Path $script:RuntimeDir 'url_publica.json'
            if (Test-Path -LiteralPath $urlFile) { Remove-Item -LiteralPath $urlFile -Force }
            Write-Log 'El enlace publico del tunel detenido deja de estar disponible.'
        }
    } catch { $failures++; Write-Log ("No se pudo detener {0}: {1}" -f $name, $_.Exception.Message) 'ERROR' }
}
$statePath = Join-Path $script:RuntimeDir 'estado.json'
if ((Test-Path -LiteralPath $statePath) -and $stoppedNames.Count -gt 0) {
    try {
        $status = Get-Content -LiteralPath $statePath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($stoppedNames -contains 'cloudflared') { $status.cloudflare = 'DETENIDO'; $status.url_publica = '' }
        if ($stoppedNames -contains 'streamlit') { $status.streamlit = 'DETENIDO' }
        if ($stoppedNames -contains 'mlflow') { $status.mlflow = 'DETENIDO' }
        $status.fecha = (Get-Date).ToString('o')
        $status | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $statePath -Encoding UTF8
    } catch { $failures++; Write-Log 'No se pudo actualizar estado.json; revise los logs.' 'WARN' }
}
Write-Log 'Docker Desktop, Kubernetes y cualquier servicio no administrado permanecen activos.' 
if ($failures -gt 0) { Write-Log 'Revise las advertencias y el log antes de volver a intentar.' 'WARN'; exit 1 }
exit 0
} finally { if ($lockHandle) { $lockHandle.Dispose() } }
