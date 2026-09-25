# Redespliega la ronda del 2026-09-24 (tarde): el paciente ya no recibe el
# prediagnostico de la IA y los estudios de riesgo alto generan alertas (al
# paciente, con precauciones; al medico, en tiempo real y a pantalla completa
# por Server-Sent Events, GET /api/events).
#
#   cardio-back:v7  ·  cardio-front:v8     (la IA sigue en cardio-ia:v4)
#
# Antes: `az login` hecho y, en web/, `docker compose build backend frontend`
# (imagenes web-backend, web-frontend). No imprime secretos.
#
# Sin cambios de esquema: las notificaciones nuevas (study_urgent, study_alert)
# usan la misma tabla.
$az    = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$rg    = "rg-cardiodetect"
$reg   = "crcardiodetect2026.azurecr.io"
$front = "ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$back  = "ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$backTag  = "v7"
$frontTag = "v8"
$env:PYTHONIOENCODING = "utf-8"

function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Output "=== FALLO: $what (exit $LASTEXITCODE) ==="; exit 1 } }

$s = @{}
Get-Content "$env:USERPROFILE\.cardiodetect\azure-secrets.env" | Where-Object { $_ -match '^[A-Z_]+=' } |
  ForEach-Object { $k, $v = $_ -split '=', 2; $s[$k] = $v.Trim() }
foreach ($req in @("ADMIN_PASSWORD", "ADMIN_EMAIL", "SPECIAL_USER_PASSWORD")) {
  if (-not $s[$req]) { Write-Output "Falta $req en azure-secrets.env"; exit 1 }
}

# 1) Subir imagenes -----------------------------------------------------------
& $az acr login --name crcardiodetect2026 --only-show-errors; Check "acr login"
docker tag web-backend:latest  "$reg/cardio-back:$backTag"
docker tag web-frontend:latest "$reg/cardio-front:$frontTag"
docker push "$reg/cardio-back:$backTag"   2>&1 | Select-Object -Last 1; Check "push backend"
docker push "$reg/cardio-front:$frontTag" 2>&1 | Select-Object -Last 1; Check "push frontend"

# 2) Backend. Misma configuracion; imagen nueva.
$rev = & $az containerapp update -n ca-cardio-back -g $rg --image "$reg/cardio-back:$backTag" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update backend"
Write-Output "Revision del backend: $rev"

# La version anterior no tiene /api/alerts y responde 404; la nueva, 401 sin sesion.
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
  $code = curl.exe -s -o NUL -w "%{http_code}" --max-time 10 "https://$back/api/alerts"
  if ($code -eq "401") { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Salud backend: $(curl.exe -s --max-time 10 "https://$back/health")"
if (-not $ok) {
  Write-Output "--- el backend nuevo no quedo sirviendo; ultimos logs:"
  & $az containerapp logs show -n ca-cardio-back -g $rg --tail 40 --format text --only-show-errors 2>&1 | Select-Object -Last 40
  exit 1
}

# 3) Frontend
& $az containerapp update -n ca-cardio-front -g $rg --image "$reg/cardio-front:$frontTag" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update frontend"
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
  $html = curl.exe -s --max-time 15 "https://$front/"
  $js = if ($html) { [regex]::Match("$html", '/assets/index-[^"]+\.js').Value } else { "" }
  # Texto que solo existe en la alerta urgente nueva.
  if ($js -and ((curl.exe -s --max-time 30 "https://$front$js") -match 'Estudio de riesgo alto')) { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Frontend nuevo: $(if ($ok) { 'OK' } else { 'FALLO' })"
if (-not $ok) { exit 1 }

# 4) Verificacion sin sesion --------------------------------------------------
$base = "https://$front/api"
function StatusOf([scriptblock]$call) {
  try { & $call | Out-Null; return 200 } catch { return [int]$_.Exception.Response.StatusCode }
}
function FirstStep($email, $pass) {
  $body = @{ email = $email; password = $pass } | ConvertTo-Json -Compress
  $r = Invoke-RestMethod -Method Post -Uri "$base/auth/login" -ContentType "application/json" -Body $body
  if ($r.access_token) { return "FALLO: la contrasena sola dio sesion" }
  if ($r.mfa_setup_required) { return "OK (pide configurar el autenticador)" }
  if ($r.mfa_required) { return "OK (pide el codigo del autenticador)" }
  return "respuesta inesperada"
}

Write-Output "Login medico:        $(FirstStep 'diego@cardiodetect.local' $s.SPECIAL_USER_PASSWORD)"
Write-Output "Login administrador: $(FirstStep $s.ADMIN_EMAIL $s.ADMIN_PASSWORD)"
Write-Output "Alertas sin sesion:            HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/alerts" }) (401 esperado)"
Write-Output "Tiempo real sin sesion:        HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/events" }) (401 esperado)"
Write-Output "Estudios del paciente sin sesion: HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/me/studies" }) (401 esperado)"
Write-Output "Panel sin sesion:              HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/dashboard/overview" }) (401 esperado)"
Write-Output "=== LISTO ==="
