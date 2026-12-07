$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'comun_proyecto.ps1')
$script:LogFile = $null
$script:RuntimeDir = Join-Path $script:RuntimeDir 'pruebas_automatizacion'
New-Item -ItemType Directory -Path $script:RuntimeDir -Force | Out-Null
function Assert-Equal($Actual, $Expected, [string]$Label) { if ($Actual -cne $Expected) { throw "Fallo: $Label" }; Write-Host "OK $Label" }
Assert-Equal (Get-QuickTunnelUrl 'noise https://blue-river-42.trycloudflare.com/path') 'https://blue-river-42.trycloudflare.com' 'extraccion URL valida'
Assert-Equal (Get-QuickTunnelUrl 'https://bad.trycloudflare.com.evil.example') $null 'rechazo de dominio con sufijo ajeno'
Assert-Equal (Get-QuickTunnelUrl 'https://example.com/not-a-tunnel') $null 'rechazo dominio ajeno'
$proc = Get-Process -Id $PID
$fake = [ordered]@{ schema=1; name='cloudflared'; project_root=$script:ProjectRoot; pid=$PID; start_ticks=($proc.StartTime.ToUniversalTime().Ticks - 1); executable=$proc.Path }
$fake | ConvertTo-Json | Set-Content -LiteralPath (Get-ManagedPath 'cloudflared') -Encoding UTF8
Assert-Equal (Get-ManagedProcess 'cloudflared') $null 'PID reutilizado o tiempo incorrecto no se acepta'
$fake.start_ticks = $proc.StartTime.ToUniversalTime().Ticks
$fake | ConvertTo-Json | Set-Content -LiteralPath (Get-ManagedPath 'cloudflared') -Encoding UTF8
Assert-Equal (Get-ManagedProcess 'cloudflared') $null 'proceso ajeno con nombre y comando no coincidentes no se acepta'
$fake.project_root = 'invalid-root'
$fake | ConvertTo-Json | Set-Content -LiteralPath (Get-ManagedPath 'cloudflared') -Encoding UTF8
Assert-Equal (Get-ManagedProcess 'cloudflared') $null 'raiz incorrecta no se acepta'
$lockHandle = Enter-AutomationLock
try {
    $locked = $false
    try { $second = Enter-AutomationLock; if ($second) { $second.Dispose() } } catch { $locked = $true }
    Assert-Equal $locked $true 'bloqueo impide dos operaciones simultaneas'
} finally { $lockHandle.Dispose() }
foreach($name in @('INICIAR_PROYECTO.bat','DETENER_PROYECTO.bat')) { if (-not (Test-Path -LiteralPath (Join-Path $script:ProjectRoot $name))) { throw "No se encuentra $name" }; Write-Host "OK $name" }
Write-Host 'Las pruebas no iniciaron ni detuvieron servicios.'
