# Redespliega la ronda del 2026-09-13 (verificación en dos pasos y alta de pacientes):
# backend cardio-back:v3 y frontend cardio-front:v4.
#
# Antes: `az login` hecho y `docker compose build backend frontend` en web/ (imágenes
# web-backend y web-frontend). No imprime secretos.
#
# La verificación final NO completa el segundo paso con la cuenta de nadie: si lo
# hiciera, el autenticador del médico quedaría ligado a un secreto que sólo conoce
# este script. Comprueba que la contraseña sola ya no da sesión y que las rutas
# nuevas responden.
$az    = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$rg    = "rg-cardiodetect"
$reg   = "crcardiodetect2026.azurecr.io"
$front = "ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$back  = "ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$backTag  = "v3"
$frontTag = "v4"
$env:PYTHONIOENCODING = "utf-8"

function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Output "=== FALLO: $what (exit $LASTEXITCODE) ==="; exit 1 } }

$s = @{}
Get-Content "$env:USERPROFILE\.cardiodetect\azure-secrets.env" | Where-Object { $_ -match '^[A-Z_]+=' } |
  ForEach-Object { $k, $v = $_ -split '=', 2; $s[$k] = $v.Trim() }
# Clave de cifrado de los secretos TOTP. Una vez desplegada NO debe cambiar: con otra
# clave, los autenticadores ya configurados dejan de funcionar.
if (-not $s.MFA_ENCRYPTION_KEY) { Write-Output "Falta MFA_ENCRYPTION_KEY en azure-secrets.env"; exit 1 }

# 1) Subir imágenes
& $az acr login --name crcardiodetect2026 --only-show-errors; Check "acr login"
docker tag web-backend:latest "$reg/cardio-back:$backTag"; docker tag web-frontend:latest "$reg/cardio-front:$frontTag"
docker push "$reg/cardio-back:$backTag" 2>&1 | Select-Object -Last 1; Check "push backend"
docker push "$reg/cardio-front:$frontTag" 2>&1 | Select-Object -Last 1; Check "push frontend"

# 2) Backend: secreto de cifrado e imagen nueva. El esquema se amplía al arrancar.
& $az containerapp secret set -n ca-cardio-back -g $rg --secrets "mfa-key=$($s.MFA_ENCRYPTION_KEY)" --only-show-errors -o none; Check "secret mfa-key"
$rev = & $az containerapp update -n ca-cardio-back -g $rg --image "$reg/cardio-back:$backTag" `
  --set-env-vars "MFA_ENCRYPTION_KEY=secretref:mfa-key" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update backend"
Write-Output "Revisión del backend: $rev"

# La versión anterior responde 404 en las rutas de activación; la nueva, 422.
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
  $code = curl.exe -s -o NUL -w "%{http_code}" --max-time 10 -X POST -H "Content-Type: application/json" -d "{}" "https://$back/api/auth/activation/start"
  if ($code -eq "422") { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Salud backend: $(curl.exe -s --max-time 10 "https://$back/health")"
if (-not $ok) {
  Write-Output "--- el backend nuevo no quedó sirviendo; últimos logs:"
  & $az containerapp logs show -n ca-cardio-back -g $rg --tail 40 --format text --only-show-errors 2>&1 | Select-Object -Last 40
  exit 1
}

# 3) Frontend
& $az containerapp update -n ca-cardio-front -g $rg --image "$reg/cardio-front:$frontTag" --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update frontend"
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
  $html = curl.exe -s --max-time 15 "https://$front/"
  # Mientras cambia la revisión la respuesta puede llegar vacía.
  $js = if ($html) { [regex]::Match("$html", '/assets/index-[^"]+\.js').Value } else { "" }
  if ($js -and ((curl.exe -s --max-time 30 "https://$front$js") -match 'Nuevo paciente')) { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Frontend con 'Nuevo paciente': $(if ($ok) { 'OK' } else { 'FALLO' })"
if (-not $ok) { exit 1 }

# 4) Verificación sin sesión
$base = "https://$front/api"
function FirstStep($email, $pass) {
  $body = @{ email = $email; password = $pass } | ConvertTo-Json -Compress
  $r = Invoke-RestMethod -Method Post -Uri "$base/auth/login" -ContentType "application/json" -Body $body
  if ($r.access_token) { return "FALLO: la contraseña sola dio sesión" }
  if ($r.mfa_setup_required) { return "OK (pide configurar el autenticador)" }
  if ($r.mfa_required) { return "OK (pide el código del autenticador)" }
  return "respuesta inesperada"
}
function StatusOf([scriptblock]$call) {
  try { & $call | Out-Null; return 200 } catch { return [int]$_.Exception.Response.StatusCode }
}

Write-Output "Login médico:   $(FirstStep 'diego@cardiodetect.local' $s.SPECIAL_USER_PASSWORD)"
Write-Output "Login paciente: $(FirstStep 'paciente@cardiodetect.local' $s.PATIENT_USER_PASSWORD)"
$fake = @{ email = "nadie@correo.mx"; code = "AAAA-AAAA" } | ConvertTo-Json -Compress
Write-Output "Activación con código falso: HTTP $(StatusOf { Invoke-RestMethod -Method Post -Uri "$base/auth/activation/start" -ContentType 'application/json' -Body $fake }) (401 esperado)"
Write-Output "Alta de paciente sin sesión:  HTTP $(StatusOf { Invoke-RestMethod -Method Post -Uri "$base/patients" -ContentType 'application/json' -Body '{}' }) (401 esperado)"
Write-Output "=== LISTO ==="
