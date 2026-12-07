[CmdletBinding()]
param(
    [ValidateRange(1, 300)] [int]$DockerTimeoutSeconds = 300,
    [ValidateRange(1, 600)] [int]$KubernetesTimeoutSeconds = 600,
    [int]$ServiceTimeoutSeconds = 90,
    [int]$TunnelTimeoutSeconds = 60,
    [switch]$SoloDiagnostico,
    [string]$ExistingPublicUrl = ''
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'comun_proyecto.ps1')
New-Item -ItemType Directory -Path $script:RuntimeDir -Force | Out-Null
$script:LogFile = Join-Path $script:RuntimeDir 'inicio.log'
$script:State = [ordered]@{ fecha = (Get-Date).ToString('o'); docker = 'NO'; kubernetes = 'NO'; mlflow = 'NO'; api = 'NO'; modelo = 'NO'; replicas = 'DESCONOCIDAS'; streamlit = 'NO'; cloudflare = 'NO'; url_local = 'http://localhost:8501'; url_publica = ''; diagnostico = [bool]$SoloDiagnostico }
function Save-Status { $script:State | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $script:RuntimeDir 'estado.json') -Encoding UTF8 }
function Require-Path([string]$Path, [string]$Description, [bool]$IsDirectory = $false) {
    $kind = if ($IsDirectory) { 'Container' } else { 'Leaf' }
    if (-not (Test-Path -LiteralPath $Path -PathType $kind)) { throw "No se encuentra ${Description}: $Path" }
}
function Test-Registry {
    $response = Get-Http 'http://127.0.0.1:5000/api/2.0/mlflow/registered-models/alias?name=sales_forecast_model&alias=champion'
    if (-not $response) { return $false }
    try {
        $record = ($response.Content | ConvertFrom-Json).model_version
        return ($record.name -eq 'sales_forecast_model' -and [string]$record.version -eq '2' -and $record.status -eq 'READY' -and $record.run_id -eq '00016d1f1da7435a89744852b998a031')
    } catch { return $false }
}
function Get-KubeJson([string[]]$Arguments) {
    $ErrorActionPreference = 'Continue'
    $PSNativeCommandUseErrorActionPreference = $false
    $errFile = [IO.Path]::GetTempFileName()
    try {
        $raw = & $script:Kubectl --context docker-desktop --request-timeout=5s @Arguments 2>$errFile
        $code = $LASTEXITCODE
        $err = (Get-Content -LiteralPath $errFile -Raw -ErrorAction SilentlyContinue)
        if ($code -ne 0) { return @{ data = $null; error = "kubectl exit ${code}: $err" } }
        try { return @{ data = (($raw -join "`n") | ConvertFrom-Json -ErrorAction Stop); error = '' } }
        catch { return @{ data = $null; error = "JSON invalido: $($_.Exception.Message); stderr: $err" } }
    } finally { Remove-Item -LiteralPath $errFile -Force -ErrorAction SilentlyContinue }
}
function Test-DockerEngine([string]$Docker) {
    # El error de conexion es esperado durante el arranque de Docker Desktop.
    $ErrorActionPreference = 'Continue'
    $PSNativeCommandUseErrorActionPreference = $false
    & $Docker info --format '{{.ServerVersion}}' 2>$null | Out-Null
    return ($LASTEXITCODE -eq 0)
}
function Get-ProjectTunnelProcesses {
    try {
        $candidates = @(Get-CimInstance Win32_Process -Filter "Name = 'cloudflared.exe'" -ErrorAction Stop)
        if (@($candidates | Where-Object { -not $_.CommandLine }).Count -gt 0) { throw 'cloudflared no verificable' }
        return @($candidates | Where-Object { $_.CommandLine -and ($_.CommandLine.Replace('"','') -match '(?i)tunnel\s+--url\s+http://127\.0\.0\.1:8501') })
    } catch {
        if (Get-Process -Name cloudflared -ErrorAction SilentlyContinue) { throw 'No se puede verificar un cloudflared existente; no se creara otro.' }
        return @()
    }
}
function Verify-PublicUrl([string]$Url) {
    if (-not $Url -or (Get-QuickTunnelUrl $Url) -ne $Url -or $Url -notmatch '^https://[a-z0-9]+(?:-[a-z0-9]+)*\.trycloudflare\.com$') { return $false }
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try { $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 10 -ErrorAction Stop; if ($r.StatusCode -eq 200) { return $true } }
        catch {
            $response = $_.Exception.Response
            if ($response -and [int]$response.StatusCode -eq 429) { Write-Log 'Cloudflare respondio 429. Se detienen los intentos.' 'WARN'; return $false }
        }
        if ($attempt -lt 3) { Start-Sleep -Seconds 3 }
    }
    return $false
}
$lockHandle = $null
try {
    $lockHandle = Enter-AutomationLock
    Write-Log 'Inicio de verificaciones. No se modifican recursos de Kubernetes ni modelos.'
    $conda = Find-Executable 'conda.bat' @((Join-Path $env:USERPROFILE 'anaconda3\condabin\conda.bat'), (Join-Path $env:USERPROFILE 'miniconda3\condabin\conda.bat'))
    if (-not $conda) { throw 'Conda no esta disponible. Instale o habilite Conda y el entorno sales_mlops.' }
    $condaRoot = Split-Path -Parent (Split-Path -Parent $conda)
    $pythonCandidates = @((Join-Path $condaRoot 'envs\sales_mlops\python.exe'), (Join-Path $env:USERPROFILE 'anaconda3\envs\sales_mlops\python.exe'), (Join-Path $env:USERPROFILE 'miniconda3\envs\sales_mlops\python.exe'))
    $python = $null
    foreach ($candidate in $pythonCandidates) { if (Test-Path -LiteralPath $candidate -PathType Leaf) { $python = (Resolve-Path -LiteralPath $candidate).Path; break } }
    if (-not $python) { throw 'No se encontro Python en el entorno Conda sales_mlops.' }
    $version = (& $python --version 2>&1 | Out-String).Trim()
    if ($version -notmatch '^Python 3\.11\.') { throw "El entorno sales_mlops no usa Python 3.11: $version" }
    $env:CONDA_PREFIX = Split-Path -Parent $python
    $env:PATH = @($env:CONDA_PREFIX, (Join-Path $env:CONDA_PREFIX 'Library\bin'), (Join-Path $env:CONDA_PREFIX 'Scripts'), $env:PATH) -join ';'
    & $python -c 'import mlflow, streamlit' 2>$null
    if ($LASTEXITCODE -ne 0) { throw 'El entorno sales_mlops no tiene MLflow y Streamlit disponibles.' }
    Write-Log "Conda: $conda; entorno sales_mlops: $python; $version"
    $docker = Find-Executable 'docker.exe' @((Join-Path $env:LOCALAPPDATA 'Programs\DockerDesktop\resources\bin\docker.exe'), (Join-Path $env:ProgramFiles 'Docker\Docker\resources\bin\docker.exe'))
    $script:Kubectl = Find-Executable 'kubectl.exe' @((Join-Path $env:LOCALAPPDATA 'Programs\DockerDesktop\resources\bin\kubectl.exe'), (Join-Path $env:ProgramFiles 'Docker\Docker\resources\bin\kubectl.exe'))
    $desktop = Find-Executable 'Docker Desktop.exe' @((Join-Path $env:LOCALAPPDATA 'Programs\DockerDesktop\Docker Desktop.exe'), (Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe'))
    $tunnel = Find-Executable 'cloudflared.exe' @((Join-Path ${env:ProgramFiles(x86)} 'cloudflared\cloudflared.exe'), (Join-Path $env:ProgramFiles 'cloudflared\cloudflared.exe'), (Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links\cloudflared.exe'))
    if (-not $docker -or -not $script:Kubectl -or -not $desktop -or -not $tunnel) { throw 'Falta Docker Desktop, docker, kubectl o cloudflared. Revise su instalacion y PATH.' }
    foreach ($file in @('mlflow.db','feature_schema.json','model_manifest.json','frontend\app.py','frontend\.streamlit\config.toml','data\processed\train.parquet','data\processed\validation.parquet','data\processed\test.parquet','data\processed\monitoring.parquet','docs\evidencias\automated_monitoring_latest.json')) { Require-Path (Join-Path $script:ProjectRoot $file) $file }
    Require-Path (Join-Path $script:ProjectRoot 'mlartifacts') 'artefactos de MLflow' $true
    Require-Path (Join-Path $script:ProjectRoot 'reports\metrics\25_comparacion_modelos.csv') 'registro de experimentos'
    $manifest = Get-Content -LiteralPath (Join-Path $script:ProjectRoot 'model_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    $experiment = [string]$manifest.experiment.id
    if ($experiment -notmatch '^\d+$') { throw 'El ID de experimento del manifiesto no es valido.' }
    $runs = @(Import-Csv -LiteralPath (Join-Path $script:ProjectRoot 'reports\metrics\25_comparacion_modelos.csv') | Where-Object { $_.'Run ID' -eq '00016d1f1da7435a89744852b998a031' })
    if ($runs.Count -ne 1 -or $runs[0].'Model URI' -notmatch '^models:/(m-[a-f0-9]+)$') { throw 'No se pudo identificar el artefacto original del Champion.' }
    $modelArtifact = Join-Path (Join-Path (Join-Path (Join-Path $script:ProjectRoot 'mlartifacts') $experiment) 'models') $Matches[1]
    Require-Path (Join-Path $modelArtifact 'artifacts\MLmodel') 'descriptor del modelo Champion'
    Require-Path (Join-Path $modelArtifact 'artifacts\model.pkl') 'artefacto del modelo Champion'
    $monitor = Get-Content -LiteralPath (Join-Path $script:ProjectRoot 'docs\evidencias\automated_monitoring_latest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($monitor.execution_id -notmatch '^\d{8}T\d{12}Z$') { throw 'El identificador de monitoreo no tiene el formato esperado.' }
    Require-Path (Join-Path $script:ProjectRoot ('reports\monitoring\' + $monitor.execution_id + '\predicciones.parquet')) 'predicciones de monitoreo'
    Write-Log 'Archivos esenciales y artefactos locales presentes.'
    if (-not (Test-DockerEngine $docker)) {
        if ($SoloDiagnostico) { throw 'Motor Docker no responde; diagnostico sin iniciar servicios.' }
        if (-not (Get-Process -Name 'Docker Desktop' -ErrorAction SilentlyContinue)) {
            Write-Log "Docker Desktop esta cerrado; iniciando $desktop"
            Start-Process -FilePath $desktop -WindowStyle Hidden | Out-Null
        } else { Write-Log 'Docker Desktop esta abierto; el motor todavia no responde.' }
        $timer = [System.Diagnostics.Stopwatch]::StartNew()
        $engineReady = $false
        do {
            Write-Log ("Esperando el motor Docker: {0}/{1} segundos." -f [int]$timer.Elapsed.TotalSeconds, $DockerTimeoutSeconds)
            $remaining = $DockerTimeoutSeconds - $timer.Elapsed.TotalSeconds
            if ($remaining -le 0) { break }
            Start-Sleep -Milliseconds ([int][Math]::Min(3000, $remaining * 1000))
            $engineReady = Test-DockerEngine $docker
        } while (-not $engineReady -and $timer.Elapsed.TotalSeconds -lt $DockerTimeoutSeconds)
        if (-not $engineReady) { throw "El motor Docker no estuvo disponible en $DockerTimeoutSeconds segundos. Revise Docker Desktop y vuelva a intentarlo." }
    }
    $script:State.docker = 'OK'; Write-Log 'Docker responde.'
    $existingMlflow = Get-Http 'http://127.0.0.1:5000/health'
    if (-not $existingMlflow) {
        if (Test-PortInUse 5000) { throw 'El puerto 5000 esta ocupado por otro proceso o MLflow no responde.' }
        if ($SoloDiagnostico) { throw 'MLflow no responde; diagnostico sin iniciarlo.' }
        if (Get-ManagedProcess 'mlflow') { throw 'MLflow administrado esta activo pero aun no responde; no se iniciara otro.' }
        Start-ManagedProcess 'mlflow' $python @('-m','mlflow','server','--backend-store-uri','sqlite:///mlflow.db','--artifacts-destination','./mlartifacts','--serve-artifacts','--host','0.0.0.0','--port','5000','--allowed-hosts','127.0.0.1:*,localhost:*,host.docker.internal:*') $script:ProjectRoot | Out-Null
        if (-not (Wait-Http 'http://127.0.0.1:5000/health' $ServiceTimeoutSeconds)) { throw 'MLflow no respondio a tiempo. Revise runtime/mlflow.stderr.log.' }
    } else { Write-Log 'MLflow ya responde; no se inicia otra instancia.' }
    if (-not (Test-Registry)) { throw 'MLflow no confirma sales_forecast_model Champion V2 y el run esperado.' }
    $script:State.mlflow = 'OK'; Write-Log 'MLflow y registro Champion V2 verificados.'
    Write-Log "Esperando Kubernetes y las tres replicas (hasta $KubernetesTimeoutSeconds segundos)."
    $end = (Get-Date).AddSeconds($KubernetesTimeoutSeconds)
    $stable = 0
    do {
        $nodeResult = Get-KubeJson @('get','node','docker-desktop','-o','json')
        $deployResult = Get-KubeJson @('-n','sales-intelligence','get','deployment','sales-intelligence-api','-o','json')
        $svcResult = Get-KubeJson @('-n','sales-intelligence','get','service','sales-intelligence-service','-o','json')
        $podsResult = Get-KubeJson @('-n','sales-intelligence','get','pods','-l','app=sales-intelligence-api','-o','json')
        $node = $nodeResult.data; $deploy = $deployResult.data; $svc = $svcResult.data; $pods = $podsResult.data
        $ready = @()
        if ($pods) { $ready = @($pods.items | Where-Object { $_.status.phase -eq 'Running' -and @($_.status.conditions | Where-Object { $_.type -eq 'Ready' -and $_.status -eq 'True' }).Count -gt 0 }) }
        $correctImage = $false; if ($deploy) { $correctImage = @($deploy.spec.template.spec.containers | Where-Object { $_.image -eq 'sales-intelligence-api:1.0.0' }).Count -gt 0 }
        $nodePort = $false; if ($svc) { $nodePort = @($svc.spec.ports | Where-Object { $_.nodePort -eq 30080 }).Count -gt 0 }
        $readyReplicas = 0; $availableReplicas = 0
        if ($deploy -and $deploy.PSObject.Properties['status']) {
            $readyProperty = $deploy.status.PSObject.Properties['readyReplicas']
            $availableProperty = $deploy.status.PSObject.Properties['availableReplicas']
            if ($readyProperty) { $readyReplicas = [int]$readyProperty.Value }
            if ($availableProperty) { $availableReplicas = [int]$availableProperty.Value }
        }
        $problems = @()
        foreach ($entry in @(@('nodo',$nodeResult),@('deployment',$deployResult),@('service',$svcResult),@('pods',$podsResult))) { if (-not $entry[1].data) { $problems += "$($entry[0]): $($entry[1].error)" } }
        if ($node -and @($node.status.conditions | Where-Object { $_.type -eq 'Ready' -and $_.status -eq 'True' }).Count -ne 1) { $problems += 'nodo no Ready' }
        if ($deploy) {
            $observed = if ($deploy.status.PSObject.Properties['observedGeneration']) { [long]$deploy.status.observedGeneration } else { 0 }
            if ($observed -lt [long]$deploy.metadata.generation) { $problems += "deployment observedGeneration=$observed generation=$($deploy.metadata.generation)" }
            if ([int]$deploy.spec.replicas -ne 3 -or $readyReplicas -ne 3 -or $availableReplicas -ne 3) { $problems += "deployment deseadas=$($deploy.spec.replicas) ready=$readyReplicas available=$availableReplicas" }
            if (-not $correctImage) { $problems += 'imagen del deployment incorrecta' }
        }
        if ($svc -and ($svc.metadata.name -ne 'sales-intelligence-service' -or $svc.spec.type -ne 'NodePort' -or $svc.spec.selector.app -ne 'sales-intelligence-api' -or @($svc.spec.selector.PSObject.Properties).Count -ne 1 -or @($svc.spec.ports | Where-Object { $_.port -eq 8000 -and $_.targetPort -eq 8000 -and $_.nodePort -eq 30080 -and $_.protocol -eq 'TCP' }).Count -ne 1)) { $problems += 'service: nombre, selector, tipo o puertos incorrectos' }
        $script:State.replicas = if ($pods) { $ready.Count } else { 'DESCONOCIDAS' }
        if ($pods -and ($ready.Count -ne 3 -or @($pods.items).Count -ne 3)) { $problems += "pods listos=$($ready.Count), total=$(@($pods.items).Count)" }
        $imageErr = [IO.Path]::GetTempFileName()
        try { $ErrorActionPreference = 'Continue'; & $docker image inspect 'sales-intelligence-api:1.0.0' 1>$null 2>$imageErr; $imageCode = $LASTEXITCODE; $imageMessage = Get-Content -LiteralPath $imageErr -Raw -ErrorAction SilentlyContinue } finally { $ErrorActionPreference = 'Stop'; Remove-Item -LiteralPath $imageErr -Force -ErrorAction SilentlyContinue }
        if ($imageCode -ne 0) { $problems += "imagen local: docker exit ${imageCode}: $imageMessage" }
        Write-Log "Kubernetes: nodo=$(if ($node) {'consultado'} else {'error'}), deployment=$(if ($deploy) {'consultado'} else {'error'}), service=$(if ($svc) {'consultado'} else {'error'}), imagen=$(if ($imageCode -eq 0) {'OK'} else {'NO'}), pods=$($script:State.replicas)/3; pendientes: $($problems -join '; ')"
        if ($problems.Count -eq 0) { $stable++ } else { $stable = 0 }
        if ($stable -ge 2 -or ($SoloDiagnostico -and $problems.Count -gt 0)) { break }
        Start-Sleep 4
    } while ((Get-Date) -lt $end)
    if ($problems.Count -gt 0 -or $stable -lt 2) { if ($problems.Count -eq 0) { $problems = @('falta segunda comprobacion estable') }; throw "Kubernetes no disponible: $($problems -join '; '). No se aplicaran manifiestos automaticamente." }
    $script:State.kubernetes = 'OK'; $script:State.replicas = $ready.Count
    $health = Get-Http 'http://127.0.0.1:30080/health'; $info = Get-Http 'http://127.0.0.1:30080/model-info'
    if (-not $health -or -not $info) { throw 'FastAPI no responde en el NodePort 30080.' }
    $hp = $health.Content | ConvertFrom-Json; $model = $info.Content | ConvertFrom-Json
    if ($hp.status -ne 'healthy' -or [string]$hp.model_version -ne '2' -or $model.model_name -ne 'sales_forecast_model' -or [string]$model.version -ne '2' -or $model.alias -ne 'champion' -or $model.run_id -ne '00016d1f1da7435a89744852b998a031') { throw 'FastAPI responde con un modelo o estado distinto del Champion V2 esperado.' }
    $script:State.api = 'OK'; $script:State.modelo = 'Champion V2'; Write-Log 'Kubernetes: tres pods Running/Ready; API y Champion V2 correctos.'
    $stream = Get-Http 'http://127.0.0.1:8501/_stcore/health'
    if (-not $stream) {
        if (Test-PortInUse 8501) { throw 'El puerto 8501 esta ocupado o Streamlit no responde.' }
        if ($SoloDiagnostico) { throw 'Streamlit no responde; diagnostico sin iniciarlo.' }
        if (Get-ManagedProcess 'streamlit') { throw 'Streamlit administrado esta activo pero no responde; no se iniciara otro.' }
        Start-ManagedProcess 'streamlit' $python @('-m','streamlit','run','app.py') (Join-Path $script:ProjectRoot 'frontend') | Out-Null
        if (-not (Wait-Http 'http://127.0.0.1:8501/_stcore/health' $ServiceTimeoutSeconds)) { throw 'Streamlit no respondio a tiempo. Revise runtime/streamlit.stderr.log.' }
    } else { Write-Log 'Streamlit ya responde; no se inicia otra instancia.' }
    $script:State.streamlit = 'OK'
    if (-not $SoloDiagnostico) { try { Start-Process 'http://localhost:8501' | Out-Null } catch { Write-Log 'No se pudo abrir el navegador local.' 'WARN' } }
    $managedTunnel = Get-ManagedProcess 'cloudflared'
    $existing = @(Get-ProjectTunnelProcesses)
    $url = $null
    if ($managedTunnel) {
        $urlFile = Join-Path $script:RuntimeDir 'url_publica.json'
        if (Test-Path -LiteralPath $urlFile) { $saved = Get-Content -LiteralPath $urlFile -Raw -Encoding UTF8 | ConvertFrom-Json; if ([int]$saved.pid -eq [int]$managedTunnel.pid -and [long]$saved.start_ticks -eq [long]$managedTunnel.start_ticks) { $url = $saved.url } }
        if (-not $url) {
            $err = Join-Path $script:RuntimeDir 'cloudflared.stderr.log'; if (Test-Path -LiteralPath $err) { $url = Get-QuickTunnelUrl (Get-Content -LiteralPath $err -Raw -Encoding UTF8) }
        }
        Write-Log 'Se conserva el tunel administrado existente.'
    } elseif ($existing.Count -gt 0) {
        Write-Log 'Existe un tunel externo para Streamlit. No se iniciara ni detendra otro automaticamente.' 'WARN'
        if ($ExistingPublicUrl) { $url = $ExistingPublicUrl.Trim().TrimEnd('/') }
    } elseif (-not $SoloDiagnostico) {
        $managedTunnel = Start-ManagedProcess 'cloudflared' $tunnel @('tunnel','--url','http://127.0.0.1:8501') $script:ProjectRoot
        $deadline = (Get-Date).AddSeconds($TunnelTimeoutSeconds)
        do {
            Start-Sleep 2
            if (-not (Get-ManagedProcess 'cloudflared')) { throw 'Cloudflared termino antes de anunciar una URL; revise runtime/cloudflared.stderr.log.' }
            $err = Join-Path $script:RuntimeDir 'cloudflared.stderr.log'; $out = Join-Path $script:RuntimeDir 'cloudflared.stdout.log'
            $text = ''; if (Test-Path -LiteralPath $err) { $text += (Get-Content -LiteralPath $err -Raw -Encoding UTF8) }; if (Test-Path -LiteralPath $out) { $text += (Get-Content -LiteralPath $out -Raw -Encoding UTF8) }
            if ($text -match '(?i)429|too many requests') { throw 'Cloudflare rechazo la solicitud con 429. Espere antes de reintentar manualmente.' }
            $url = Get-QuickTunnelUrl $text
        } while (-not $url -and (Get-Date) -lt $deadline)
        if (-not $url) { throw 'Cloudflare no anuncio una URL dentro del tiempo limite.' }
    } else { Write-Log 'Diagnostico: no se crea un tunel.' }
    if ($url) {
        if (-not (Verify-PublicUrl $url)) { throw 'La URL publica no paso la comprobacion HTTPS. Revise conectividad y limite 429.' }
        if ($managedTunnel) { $script:State.cloudflare = 'OK' } else { $script:State.cloudflare = 'EXTERNO_URL_SIN_ATRIBUCION'; Write-Log 'La URL externa responde, pero no se puede probar que corresponda al proceso externo detectado.' 'WARN' }
        $script:State.url_publica = $url
        if ($managedTunnel) { [ordered]@{ url = $url; pid = $managedTunnel.pid; start_ticks = $managedTunnel.start_ticks; updated = (Get-Date).ToString('o') } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $script:RuntimeDir 'url_publica.json') -Encoding UTF8 }
        if (-not $SoloDiagnostico) { try { Set-Clipboard -Value $url -ErrorAction Stop; Write-Log 'URL publica copiada al portapapeles.' } catch { Write-Log 'No se pudo copiar la URL; copie el enlace mostrado.' 'WARN' } }
        Write-Log "URL PUBLICA: $url"
        Write-Log 'El enlace es temporal, cambia al reiniciar el tunel y no dispone de autenticacion por defecto.' 'WARN'
    } elseif ($existing.Count -gt 0) {
        $script:State.cloudflare = 'EXTERNO_SIN_URL'; Write-Log 'No se puede recuperar automaticamente la URL del tunel externo. Puede proporcionar -ExistingPublicUrl o usar su consola original.' 'WARN'
        if (-not $SoloDiagnostico) { throw 'No se ha verificado una URL publica; la disponibilidad publica no puede confirmarse.' }
    }
    Save-Status
    if (-not $SoloDiagnostico -and $script:State.cloudflare -eq 'EXTERNO_URL_SIN_ATRIBUCION') { throw 'La URL publica externa respondio, pero su asociacion con este proyecto no esta verificada.' }
    Write-Log ('Resumen: Docker={0}, Kubernetes={1}, replicas={2}, MLflow={3}, API={4}, modelo={5}, Streamlit={6}, Cloudflare={7}' -f $script:State.docker,$script:State.kubernetes,$script:State.replicas,$script:State.mlflow,$script:State.api,$script:State.modelo,$script:State.streamlit,$script:State.cloudflare)
    Write-Log "URL local: $($script:State.url_local)"
    if ($SoloDiagnostico) { Write-Log 'Diagnostico terminado sin iniciar ni detener servicios.' }
    elseif ($script:State.cloudflare -eq 'OK') { Write-Log 'Plataforma local y enlace publico comprobados.' }
    exit 0
} catch {
    $message = $_.Exception.Message
    Write-Log "ERROR: $message" 'ERROR'
    if ($lockHandle) { Save-Status }
    Write-Log ('Resumen parcial: Docker={0}, Kubernetes={1}, replicas={2}, MLflow={3}, API={4}, modelo={5}, Streamlit={6}, Cloudflare={7}' -f $script:State.docker,$script:State.kubernetes,$script:State.replicas,$script:State.mlflow,$script:State.api,$script:State.modelo,$script:State.streamlit,$script:State.cloudflare)
    Write-Log 'La plataforma completa no se declara disponible. Revise el estado y los logs en runtime/.' 'WARN'
    exit 1
} finally { if ($lockHandle) { $lockHandle.Dispose() } }
