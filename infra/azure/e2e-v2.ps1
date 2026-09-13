# Prueba de punta a punta de las funciones nuevas en Azure (a través del frontend). No imprime secretos.
$front = "ca-cardio-front.bluerock-fffacad9.mexicocentral.azurecontainerapps.io"
$base = "https://$front/api"
$sample = "D:\Proyecto Ceti\ai\samples\dataset_MI_ejemplo.jpg"

$s = @{}
Get-Content "$env:USERPROFILE\.cardiodetect\azure-secrets.env" | Where-Object { $_ -match '^[A-Z_]+=' } |
  ForEach-Object { $k, $v = $_ -split '=', 2; $s[$k] = $v.Trim() }

function Login($email, $pass) {
  $body = @{ email = $email; password = $pass } | ConvertTo-Json -Compress
  (Invoke-RestMethod -Method Post -Uri "$base/auth/login" -ContentType "application/json" -Body $body).access_token
}
function Probe($url) { curl.exe -s -o $env:TEMP\cd-probe.bin -w "%{http_code} %{content_type} %{size_download}B" $url }

try {
  $doc = Login "diego@cardiodetect.local" $s.SPECIAL_USER_PASSWORD
  $H = @{ Authorization = "Bearer $doc" }
  Write-Output "Login medico: OK"

  $patients = Invoke-RestMethod -Uri "$base/patients" -Headers $H
  $patientId = $patients.data[0].id
  Write-Output "Pacientes (PostgreSQL): $($patients.total)"

  $upd = Invoke-RestMethod -Method Put -Uri "$base/patients/$patientId" -Headers $H -ContentType "application/json" `
    -Body (@{ birth_date = "1968-03-14"; phone = "33 1234 5678" } | ConvertTo-Json -Compress)
  Write-Output "Edicion de paciente: edad $($upd.age), telefono $($upd.phone)"

  $note = Invoke-RestMethod -Method Post -Uri "$base/patients/$patientId/notes" -Headers $H -ContentType "application/json" `
    -Body (@{ body = "Nota de verificacion del despliegue." } | ConvertTo-Json -Compress)
  Write-Output "Nota: autor '$($note.doctor_name)' $($note.created_at)"

  $pdf = Join-Path $env:TEMP "cd-verificacion.pdf"
  [IO.File]::WriteAllText($pdf, "%PDF-1.4`n% verificacion`n")
  $file = curl.exe -s -X POST "$base/patients/$patientId/files" -H "Authorization: Bearer $doc" `
    -F "description=Verificacion" -F "file=@$pdf;type=application/pdf" | ConvertFrom-Json
  Write-Output "Archivo: '$($file.file_name)' -> descarga $(Probe "https://$front$($file.download_url)")"

  $ecg = curl.exe -s -X POST "$base/studies" -H "Authorization: Bearer $doc" `
    -F "patient_id=$patientId" -F "image=@$sample;type=image/jpeg" | ConvertFrom-Json
  Write-Output "ECG: $($ecg.status) $($ecg.prediction.predicted_class) -> imagen $(Probe "https://$front$($ecg.image_url)")"

  $prof = Invoke-RestMethod -Uri "$base/doctor/profile" -Headers $H
  Write-Output "Perfil medico: $($prof.full_name) / $($prof.specialty)"

  $pat = Login "paciente@cardiodetect.local" $s.PATIENT_USER_PASSWORD
  $HP = @{ Authorization = "Bearer $pat" }
  $daysR = Invoke-RestMethod -Uri "$base/me/appointment-days?days=14" -Headers $HP
  $day = ($daysR.days | Where-Object { $_.available -gt 0 } | Select-Object -First 1).date
  $slots = Invoke-RestMethod -Uri "$base/me/appointment-slots?date=$day" -Headers $HP
  Write-Output "Huecos libres el ${day}: $($slots.slots.Count) (primero $($slots.slots[0].label))"

  $apptBody = @{ starts_at = $slots.slots[0].starts_at; reason = "Verificacion" } | ConvertTo-Json -Compress
  $appt = Invoke-RestMethod -Method Post -Uri "$base/me/appointments" -Headers $HP -ContentType "application/json" -Body $apptBody
  Write-Output "Cita desde la app: $($appt.status) - $($appt.message)"

  try {
    Invoke-RestMethod -Method Post -Uri "$base/me/appointments" -Headers $HP -ContentType "application/json" -Body $apptBody | Out-Null
    Write-Output "Reservar el mismo horario otra vez: se permitio (MAL)"
  } catch {
    Write-Output "Reservar el mismo horario otra vez: HTTP $([int]$_.Exception.Response.StatusCode) (409 esperado)"
  }

  Invoke-RestMethod -Method Post -Uri "$base/appointments/$($appt.id)/cancel" -Headers $HP | Out-Null
  Write-Output "Cita de prueba cancelada."
} catch {
  Write-Output "ERROR: $($_.Exception.Message) $($_.ErrorDetails.Message)"
}
