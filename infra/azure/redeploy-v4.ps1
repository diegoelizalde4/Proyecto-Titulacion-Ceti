# Redespliega la ronda del 2026-09-17/18: IA con el modelo 1.1.0, backend con el
# panel de administracion y los mensajes, y frontend nuevo.
#
#   cardio-ia:v2  ·  cardio-back:v4  ·  cardio-front:v5
#
# Antes: `az login` hecho y, en web/, `docker compose build ia backend frontend`
# (imagenes web-ia, web-backend, web-frontend). No imprime secretos.
#
# ADMIN_PASSWORD es obligatoria: configCheck aborta el arranque en produccion si
# sigue siendo la de demostracion, porque el administrador da de alta medicos.
$az    = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$rg    = "rg-cardiodetect"
$reg   = "crcardiodetect2026.azurecr.io"
$front = "ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$back  = "ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$iaTag    = "v2"
$backTag  = "v4"
$frontTag = "v5"
$env:PYTHONIOENCODING = "utf-8"

function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Output "=== FALLO: $what (exit $LASTEXITCODE) ==="; exit 1 } }

$s = @{}
Get-Content "$env:USERPROFILE\.cardiodetect\azure-secrets.env" | Where-Object { $_ -match '^[A-Z_]+=' } |
  ForEach-Object { $k, $v = $_ -split '=', 2; $s[$k] = $v.Trim() }
foreach ($req in @("ADMIN_PASSWORD", "MFA_ENCRYPTION_KEY")) {
  if (-not $s[$req]) { Write-Output "Falta $req en azure-secrets.env"; exit 1 }
}
if ($s.ADMIN_PASSWORD -eq "Admin2026!") { Write-Output "ADMIN_PASSWORD es la de demostracion"; exit 1 }

# 1) Subir imagenes -----------------------------------------------------------
& $az acr login --name crcardiodetect2026 --only-show-errors; Check "acr login"
docker tag web-ia:latest       "$reg/cardio-ia:$iaTag"
docker tag web-backend:latest  "$reg/cardio-back:$backTag"
docker tag web-frontend:latest "$reg/cardio-front:$frontTag"
docker push "$reg/cardio-ia:$iaTag"       2>&1 | Select-Object -Last 1; Check "push ia"
docker push "$reg/cardio-back:$backTag"   2>&1 | Select-Object -Last 1; Check "push backend"
docker push "$reg/cardio-front:$frontTag" 2>&1 | Select-Object -Last 1; Check "push frontend"

# 2) IA primero: el backend nuevo guarda las imagenes del procesamiento que
#    devuelve este servicio, y el modelo 1.1.0 vive en esta imagen.
& $az containerapp update -n ca-cardio-ia -g $rg --image "$reg/cardio-ia:$iaTag" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update ia"

# 3) Backend: contrasena del administrador e imagen nueva. El esquema (tabla de
#    mensajes incluida) se amplia solo al arrancar.
& $az containerapp secret set -n ca-cardio-back -g $rg --secrets "admin-password=$($s.ADMIN_PASSWORD)" --only-show-errors -o none
Check "secret admin-password"
$rev = & $az containerapp update -n ca-cardio-back -g $rg --image "$reg/cardio-back:$backTag" `
  --set-env-vars "ADMIN_PASSWORD=secretref:admin-password" "ADMIN_EMAIL=$($s.ADMIN_EMAIL)" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update backend"
Write-Output "Revision del backend: $rev"

# La version anterior no tiene la ruta de mensajes y responde 404; la nueva, 401.
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
  $code = curl.exe -s -o NUL -w "%{http_code}" --max-time 10 "https://$back/api/me/messages"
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
  # "Mensajes con" solo existe en la pestana nueva del expediente.
  if ($js -and ((curl.exe -s --max-time 30 "https://$front$js") -match 'Mensajes con')) { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Frontend con la pestana de mensajes: $(if ($ok) { 'OK' } else { 'FALLO' })"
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
Write-Output "Mensajes sin sesion:   HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/me/messages" }) (401 esperado)"
Write-Output "Admin sin sesion:      HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/admin/doctors" }) (401 esperado)"
Write-Output "Categorias sin sesion: HTTP $(StatusOf { Invoke-RestMethod -Uri "$base/categories" }) (401 esperado)"
Write-Output "=== LISTO ==="
