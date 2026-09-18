# Prueba de humo posterior a un despliegue (HU-01 a HU-08). Sólo hace lecturas y
# peticiones que deben fallar; no crea datos ni completa el segundo factor.
#
#   Local:  .\humo.ps1 -Front http://localhost:5174 -Back http://localhost:4100
#   Azure:  .\humo.ps1 -RevisarAzure
#
# Termina con código 1 si alguna comprobación falla, para usarlo en el CI.
param(
  [string]$Front = "https://ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io",
  [string]$Back = "https://ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io",
  # Cuenta cuyo login con contraseña se prueba (HU-04). No se completa el segundo paso.
  [string]$Correo = "diego@cardiodetect.local",
  [string]$Contrasena = $env:HUMO_PASSWORD,
  # HU-08 consulta las revisiones con az (requiere az login).
  [switch]$RevisarAzure,
  [string]$GrupoRecursos = "rg-cardiodetect"
)

$ErrorActionPreference = "Stop"
$resultados = New-Object System.Collections.Generic.List[object]

function Registrar($id, $nombre, [bool]$ok, $detalle) {
  $resultados.Add([pscustomobject]@{ ID = $id; Comprobacion = $nombre; Resultado = $(if ($ok) { "OK" } else { "FALLA" }); Detalle = $detalle })
}

# Invoke-WebRequest de PowerShell 5.1 lanza excepción con 4xx/5xx; esta función
# devuelve siempre el código, el cuerpo, los encabezados y el tiempo.
function Peticion($metodo, $url, $cuerpo = $null) {
  $sw = [Diagnostics.Stopwatch]::StartNew()
  try {
    $p = @{ Method = $metodo; Uri = $url; UseBasicParsing = $true; TimeoutSec = 30 }
    if ($cuerpo) { $p.Body = ($cuerpo | ConvertTo-Json -Compress); $p.ContentType = "application/json" }
    $r = Invoke-WebRequest @p
    return @{ Codigo = [int]$r.StatusCode; Cuerpo = $r.Content; Headers = $r.Headers; Ms = $sw.ElapsedMilliseconds }
  } catch [System.Net.WebException] {
    $resp = $_.Exception.Response
    if (-not $resp) { return @{ Codigo = 0; Cuerpo = $_.Exception.Message; Headers = @{}; Ms = $sw.ElapsedMilliseconds } }
    $lector = New-Object IO.StreamReader($resp.GetResponseStream())
    return @{ Codigo = [int]$resp.StatusCode; Cuerpo = $lector.ReadToEnd(); Headers = $resp.Headers; Ms = $sw.ElapsedMilliseconds }
  }
}

# HU-01 — la SPA responde
if ($Front) {
  $r = Peticion GET "$Front/"
  Registrar "HU-01" "Web publicada" ($r.Codigo -eq 200 -and $r.Cuerpo -match '<div id="root">' -and $r.Ms -lt 3000) "HTTP $($r.Codigo), $($r.Ms) ms"
} else {
  Registrar "HU-01" "Web publicada" $true "omitida (sin -Front)"
}

# HU-02 — backend vivo y conectado con la IA
$r = Peticion GET "$Back/health"
$iaOk = $false
try { $iaOk = ($r.Cuerpo | ConvertFrom-Json).ia_connected -eq $true } catch {}
Registrar "HU-02" "Backend /health con IA conectada" ($r.Codigo -eq 200 -and $iaOk) "HTTP $($r.Codigo), ia_connected=$iaOk, $($r.Ms) ms"

# HU-03 — contraseña incorrecta
$api = $(if ($Front) { "$Front/api" } else { "$Back/api" })
$r = Peticion POST "$api/auth/login" @{ email = $Correo; password = "humo-clave-incorrecta" }
Registrar "HU-03" "Login con contraseña incorrecta" ($r.Codigo -eq 401) "HTTP $($r.Codigo)"

# HU-04 — la contraseña correcta sola no entrega sesión
if ($Contrasena) {
  $r = Peticion POST "$api/auth/login" @{ email = $Correo; password = $Contrasena }
  $b = $null; try { $b = $r.Cuerpo | ConvertFrom-Json } catch {}
  $sinSesion = $b -and -not $b.access_token -and ($b.mfa_required -or $b.mfa_setup_required)
  Registrar "HU-04" "Contraseña sola no abre sesión" ($r.Codigo -eq 200 -and $sinSesion) "HTTP $($r.Codigo), segundo paso requerido=$sinSesion"
} else {
  Registrar "HU-04" "Contraseña sola no abre sesión" $true "omitida (sin -Contrasena ni HUMO_PASSWORD)"
}

# HU-05 y HU-06 — rutas protegidas sin token
$r = Peticion GET "$api/patients"
Registrar "HU-05" "Pacientes sin token" ($r.Codigo -eq 401) "HTTP $($r.Codigo)"
$r = Peticion GET "$api/medications"
Registrar "HU-06" "Catálogo sin token" ($r.Codigo -eq 401) "HTTP $($r.Codigo)"

# HU-07 — encabezados: HTTPS en la nube y sin X-Powered-By
$r = Peticion GET "$Back/health"
$powered = $r.Headers["X-Powered-By"]
$https = $Back.StartsWith("https://") -or $Back -match "localhost|127\.0\.0\.1"
Registrar "HU-07" "HTTPS y sin X-Powered-By" ($https -and -not $powered) "X-Powered-By=$(if ($powered) { $powered } else { '(ausente)' })"

# HU-08 — revisiones activas en Container Apps
if ($RevisarAzure) {
  $az = (Get-Command az -ErrorAction SilentlyContinue).Source
  if (-not $az) { $az = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd" }
  foreach ($app in "ca-cardio-ia", "ca-cardio-back", "ca-cardio-front") {
    $revs = & $az containerapp revision list -n $app -g $GrupoRecursos --query "[?properties.active].{r:properties.replicas,s:properties.runningState}" -o json | ConvertFrom-Json
    $ok = $revs.Count -ge 1 -and ($revs | Where-Object { $_.s -match "Running|RunningAtMaxScale|Processing" })
    if ($app -eq "ca-cardio-back") { $ok = $ok -and ($revs | Where-Object { $_.r -le 1 }) }
    Registrar "HU-08" "Revisión activa de $app" ([bool]$ok) (($revs | ForEach-Object { "$($_.s) ($($_.r) réplicas)" }) -join ", ")
  }
} else {
  Registrar "HU-08" "Revisiones de Container Apps" $true "omitida (sin -RevisarAzure)"
}

$resultados | Format-Table -AutoSize | Out-String -Width 200 | Write-Output
$fallas = @($resultados | Where-Object { $_.Resultado -eq "FALLA" }).Count
Write-Output "Comprobaciones: $($resultados.Count) · fallas: $fallas"
if ($fallas -gt 0) { exit 1 }
