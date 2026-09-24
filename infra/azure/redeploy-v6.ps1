# Redespliega la ronda del 2026-09-23/24: lector de fotos nuevo (papel
# milimetrico, formatos 3x4 y 6x2 con tiras de ritmo, ganancia por el pulso),
# mediciones (FC, PR, QRS, QT/QTc, ejes) y modelo 1.2.0; backend con eliminar
# estudios, bandeja de mensajes y panel nuevo; frontend con esas pantallas.
#
#   cardio-ia:v4  ·  cardio-back:v6  ·  cardio-front:v7
#
# Antes: `az login` hecho y, en web/, `docker compose build ia backend frontend`
# (imagenes web-ia, web-backend, web-frontend). No imprime secretos.
#
# El esquema de PostgreSQL se amplia solo al arrancar el backend: columnas
# predictions.measurements y studies.ia_error.
$az    = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$rg    = "rg-cardiodetect"
$reg   = "crcardiodetect2026.azurecr.io"
$front = "ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$back  = "ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$iaTag    = "v4"
$backTag  = "v6"
$frontTag = "v7"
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
docker tag web-ia:latest       "$reg/cardio-ia:$iaTag"
docker tag web-backend:latest  "$reg/cardio-back:$backTag"
docker tag web-frontend:latest "$reg/cardio-front:$frontTag"
docker push "$reg/cardio-ia:$iaTag"       2>&1 | Select-Object -Last 1; Check "push ia"
docker push "$reg/cardio-back:$backTag"   2>&1 | Select-Object -Last 1; Check "push backend"
docker push "$reg/cardio-front:$frontTag" 2>&1 | Select-Object -Last 1; Check "push frontend"

# 2) IA primero: el backend nuevo guarda las mediciones y el motivo del rechazo
#    (reason), que la IA anterior no manda.
$iaRev = & $az containerapp update -n ca-cardio-ia -g $rg --image "$reg/cardio-ia:$iaTag" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update ia"
Write-Output "Revision de la IA: $iaRev"
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
  $st = & $az containerapp revision show -n ca-cardio-ia -g $rg --revision $iaRev `
    --query "{r:properties.runningState,h:properties.healthState}" -o tsv --only-show-errors
  if ($st -match 'Running' -and $st -match 'Healthy') { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "IA: $(if ($ok) { 'Running/Healthy' } else { "FALLO ($st)" })"
if (-not $ok) { exit 1 }

# 3) Backend. Misma configuracion; imagen nueva.
$rev = & $az containerapp update -n ca-cardio-back -g $rg --image "$reg/cardio-back:$backTag" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update backend"
Write-Output "Revision del backend: $rev"

# La version anterior no tiene el panel nuevo y responde 404; la nueva, 401.
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
  $code = curl.exe -s -o NUL -w "%{http_code}" --max-time 10 "https://$back/api/dashboard/overview"
  if ($code -eq "401") { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Salud backend: $(curl.exe -s --max-time 10 "https://$back/health")"
if (-not $ok) {
  Write-Output "--- el backend nuevo no quedo sirviendo; ultimos logs:"
  & $az containerapp logs show -n ca-cardio-back -g $rg --tail 40 --format text --only-show-errors 2>&1 | Select-Object -Last 40
  exit 1
}

# 4) Frontend
& $az containerapp update -n ca-cardio-front -g $rg --image "$reg/cardio-front:$frontTag" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update frontend"
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
  $html = curl.exe -s --max-time 15 "https://$front/"
  $js = if ($html) { [regex]::Match("$html", '/assets/index-[^"]+\.js').Value } else { "" }
  # Texto que solo existe en el dialogo nuevo para eliminar un estudio.
  if ($js -and ((curl.exe -s --max-time 30 "https://$front$js") -match 'foto_indebida')) { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Frontend nuevo: $(if ($ok) { 'OK' } else { 'FALLO' })"
if (-not $ok) { exit 1 }

# 5) Verificacion sin sesion --------------------------------------------------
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
Write-Output "Eliminar estudio sin sesion: HTTP $(StatusOf { Invoke-RestMethod -Method Delete -Uri "$base/studies/00000000-0000-0000-0000-000000000000" -ContentType 'application/json' -Body '{"reason":"duplicado"}' }) (401 esperado)"
Write-Output "Estudios del admin sin sesion: HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/admin/studies" }) (401 esperado)"
Write-Output "Bandeja de mensajes sin sesion: HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/messages/threads" }) (401 esperado)"
Write-Output "Panel sin sesion:          HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/dashboard/overview" }) (401 esperado)"
Write-Output "=== LISTO ==="
