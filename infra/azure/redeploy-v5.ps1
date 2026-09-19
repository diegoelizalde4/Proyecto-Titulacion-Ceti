# Redespliega la ronda del 2026-09-18 (tarde y noche): IA que ubica la
# cuadricula y acepta una distribucion manual, backend con avisos, anuncios,
# transferencias y reanalisis, y frontend con sesion renovable.
#
#   cardio-ia:v3  ·  cardio-back:v5  ·  cardio-front:v6
#
# Antes: `az login` hecho y, en web/, `docker compose build ia backend frontend`
# (imagenes web-ia, web-backend, web-frontend). No imprime secretos.
#
# El esquema de PostgreSQL se amplia solo al arrancar el backend: tabla
# announcements y columnas predictions.layout y validations.leads.
$az    = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$rg    = "rg-cardiodetect"
$reg   = "crcardiodetect2026.azurecr.io"
$front = "ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$back  = "ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$iaTag    = "v3"
$backTag  = "v5"
$frontTag = "v6"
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

# 2) IA primero: el backend nuevo le manda la distribucion manual (campo layout),
#    que la IA anterior ignoraria.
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

# La version anterior no tiene los anuncios y responde 404; la nueva, 401.
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
  $code = curl.exe -s -o NUL -w "%{http_code}" --max-time 10 "https://$back/api/announcements/current"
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
  # Texto que solo existe en la ventana nueva de derivaciones.
  if ($js -and ((curl.exe -s --max-time 30 "https://$front$js") -match 'Acomodar las 12 derivaciones')) { $ok = $true; break }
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
Write-Output "Refresh invalido:          HTTP $(StatusOf { Invoke-RestMethod -Method Post -Uri "$base/auth/refresh" -ContentType 'application/json' -Body '{"refresh_token":"x"}' }) (401 esperado)"
Write-Output "Anuncios sin sesion:       HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/admin/announcements" }) (401 esperado)"
Write-Output "Limpiar campana sin sesion: HTTP $(StatusOf { Invoke-RestMethod -Method Delete -Uri "$base/notifications" }) (401 esperado)"
Write-Output "Reanalizar sin sesion:     HTTP $(StatusOf { Invoke-RestMethod -Method Post -Uri "$base/studies/00000000-0000-0000-0000-000000000000/reanalyze" -ContentType 'application/json' -Body '{}' }) (401 esperado)"
Write-Output "Perfil del paciente sin sesion: HTTP $(StatusOf { Invoke-RestMethod -Method Put -Uri "$base/me/profile" -ContentType 'application/json' -Body '{}' }) (401 esperado)"
Write-Output "=== LISTO ==="
