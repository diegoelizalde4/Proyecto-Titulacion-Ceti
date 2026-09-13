# Redespliega backend (PostgreSQL + Blob Storage) y frontend. No imprime secretos.
$az    = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$rg    = "rg-cardiodetect"
$reg   = "crcardiodetect2026.azurecr.io"
$front = "ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$back  = "ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$env:PYTHONIOENCODING = "utf-8"

function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Output "=== FALLO: $what (exit $LASTEXITCODE) ==="; exit 1 } }

$s = @{}
Get-Content "$env:USERPROFILE\.cardiodetect\azure-secrets.env" | Where-Object { $_ -match '^[A-Z_]+=' } |
  ForEach-Object { $k, $v = $_ -split '=', 2; $s[$k] = $v.Trim() }
if (-not $s.POSTGRES_ADMIN_PASSWORD) { Write-Output "Falta POSTGRES_ADMIN_PASSWORD"; exit 1 }
$dbUrl = "postgres://cardioadmin:$([uri]::EscapeDataString($s.POSTGRES_ADMIN_PASSWORD))@psql-cardiodetect.postgres.database.azure.com:5432/cardiodetect?sslmode=require"

# 1) Subir imágenes
& $az acr login --name crcardiodetect2026 --only-show-errors; Check "acr login"
docker tag web-backend:latest "$reg/cardio-back:v2"; docker tag web-frontend:latest "$reg/cardio-front:v3"
docker push "$reg/cardio-back:v2" 2>&1 | Select-Object -Last 1; Check "push backend"
docker push "$reg/cardio-front:v3" 2>&1 | Select-Object -Last 1; Check "push frontend"

# 2) Backend: secreto de la base, variables nuevas e imagen v2
& $az containerapp secret set -n ca-cardio-back -g $rg --secrets "db-url=$dbUrl" --only-show-errors -o none; Check "secret db-url"
& $az containerapp update -n ca-cardio-back -g $rg --image "$reg/cardio-back:v2" `
  --set-env-vars "DATABASE_URL=secretref:db-url" "CORS_ORIGINS=https://$front" `
                 "AZURE_STORAGE_ACCOUNT=stcardiodetect2026" "NODE_ENV=production" `
  --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update backend"

$ok = $false
for ($i = 0; $i -lt 40; $i++) {
  $h = curl.exe -s --max-time 10 "https://$back/health"
  if ($h -match '"ia_connected":true') { $ok = $true; break }
  Start-Sleep 10
}
Write-Output "Salud backend: $h"
if (-not $ok) {
  Write-Output "--- últimos logs del backend:"
  & $az containerapp logs show -n ca-cardio-back -g $rg --tail 40 --format text --only-show-errors 2>&1 | Select-Object -Last 40
  exit 1
}

# 3) Frontend v3
& $az containerapp update -n ca-cardio-front -g $rg --image "$reg/cardio-front:v3" --only-show-errors --query "properties.latestRevisionName" -o tsv; Check "update frontend"
for ($i = 0; $i -lt 30; $i++) {
  if ((curl.exe -s -o NUL -w "%{http_code}" --max-time 15 "https://$front/api/patients") -eq "401") { break }; Start-Sleep 10
}

# 4) Prueba de punta a punta por el frontend
$base = "https://$front/api"
function Login($email, $pass) {
  $body = @{ email = $email; password = $pass } | ConvertTo-Json -Compress
  (Invoke-RestMethod -Method Post -Uri "$base/auth/login" -ContentType "application/json" -Body $body).access_token
}
$doc = Login "diego@cardiodetect.local" $s.SPECIAL_USER_PASSWORD
$H = @{ Authorization = "Bearer $doc" }
Write-Output "Login médico: $(if ($doc) { 'OK' } else { 'FALLO' })"

$patients = Invoke-RestMethod -Uri "$base/patients" -Headers $H
$pid_ = $patients.data[0].id
Write-Output "Pacientes en PostgreSQL: $($patients.total)"

$upd = Invoke-RestMethod -Method Put -Uri "$base/patients/$pid_" -Headers $H -ContentType "application/json" `
  -Body (@{ birth_date = "1968-03-14"; phone = "33 1234 5678" } | ConvertTo-Json -Compress)
Write-Output "Edición de paciente: edad $($upd.age), teléfono $($upd.phone)"

$note = Invoke-RestMethod -Method Post -Uri "$base/patients/$pid_/notes" -Headers $H -ContentType "application/json" `
  -Body (@{ body = "Nota de verificación del despliegue." } | ConvertTo-Json -Compress)
Write-Output "Nota: autor '$($note.doctor_name)' a las $($note.created_at)"

$pdf = Join-Path $env:TEMP "cd-verificacion.pdf"
[IO.File]::WriteAllText($pdf, "%PDF-1.4`n% verificacion de despliegue`n")
$file = curl.exe -s -X POST "$base/patients/$pid_/files" -H "Authorization: Bearer $doc" -F "description=Verificación" -F "file=@$pdf;type=application/pdf" | ConvertFrom-Json
Write-Output "Archivo a Blob Storage: $($file.file_name) -> descarga $(curl.exe -s -o NUL -w '%{http_code}' "https://$front$($file.download_url)")"

$ecg = curl.exe -s -X POST "$base/studies" -H "Authorization: Bearer $doc" -F "patient_id=$pid_" -F "image=@D:\Proyecto Ceti\ai\samples\dataset_MI_ejemplo.jpg;type=image/jpeg" | ConvertFrom-Json
Write-Output "ECG: $($ecg.status) · $($ecg.prediction.predicted_class) · imagen desde Blob $(curl.exe -s -o NUL -w '%{http_code} %{size_download}B' "https://$front$($ecg.image_url)")"

$pat = Login "paciente@cardiodetect.local" $s.PATIENT_USER_PASSWORD
$HP = @{ Authorization = "Bearer $pat" }
$daysR = Invoke-RestMethod -Uri "$base/me/appointment-days?days=14" -Headers $HP
$day = ($daysR.days | Where-Object { $_.available -gt 0 } | Select-Object -First 1).date
$slots = Invoke-RestMethod -Uri "$base/me/appointment-slots?date=$day" -Headers $HP
$appt = Invoke-RestMethod -Method Post -Uri "$base/me/appointments" -Headers $HP -ContentType "application/json" `
  -Body (@{ starts_at = $slots.slots[0].starts_at; reason = "Verificación del despliegue" } | ConvertTo-Json -Compress)
Write-Output "Cita desde la app: $($appt.status) · $($appt.message)"
Invoke-RestMethod -Method Post -Uri "$base/appointments/$($appt.id)/cancel" -Headers $HP | Out-Null
Write-Output "Cita de prueba cancelada."
Write-Output "=== LISTO ==="
