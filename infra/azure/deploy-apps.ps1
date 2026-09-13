# Despliega las 3 Container Apps de CardioDetect. No imprime secretos.
$az  = "C:\Program Files\Microsoft SDKs\Azure\CLI2\wbin\az.cmd"
$rg  = "rg-cardiodetect"
$cae = "cae-cardio"   # modo WorkloadProfiles (el modo Express no admite identidad para el registro)
$reg = "crcardiodetect2026.azurecr.io"
$env:PYTHONIOENCODING = "utf-8"

function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Output "=== FALLO: $what (exit $LASTEXITCODE) ==="; exit 1 } }

$s = @{}
Get-Content "$env:USERPROFILE\.cardiodetect\azure-secrets.env" | Where-Object { $_ -match '^[A-Z_]+=' } |
  ForEach-Object { $k, $v = $_ -split '=', 2; $s[$k] = $v.Trim() }

# 1) Esperar al entorno
for ($i = 0; $i -lt 80; $i++) {
  $st = & $az containerapp env show -n $cae -g $rg --query properties.provisioningState -o tsv 2>$null
  if ($st -eq "Succeeded") { break }
  Start-Sleep 15
}
Write-Output "Entorno: $st"
if ($st -ne "Succeeded") { exit 1 }

# 2) IA: ingress interno; allow-insecure para que el backend la llame por http://<app> dentro del entorno
$t0 = Get-Date
& $az containerapp create -n ca-cardio-ia -g $rg --environment $cae --image "$reg/cardio-ia:v1" `
  --registry-server $reg --registry-identity system --workload-profile-name Consumption --cpu 1.0 --memory 2.0Gi --min-replicas 1 --max-replicas 1 `
  --secrets "ia-key=$($s.IA_SERVICE_KEY)" --env-vars "ECG_SERVICE_KEY=secretref:ia-key" `
  --only-show-errors -o none
Check "crear ca-cardio-ia"
& $az containerapp ingress enable -n ca-cardio-ia -g $rg --type internal --target-port 8000 --transport auto --allow-insecure --only-show-errors -o none
Check "ingress ca-cardio-ia"
$iaFqdn = & $az containerapp show -n ca-cardio-ia -g $rg --query properties.configuration.ingress.fqdn -o tsv
Write-Output "IA creada en $([int]((Get-Date)-$t0).TotalSeconds)s -> $iaFqdn"

# 3) Backend: 1 replica fija (store en memoria)
$t0 = Get-Date
& $az containerapp create -n ca-cardio-back -g $rg --environment $cae --image "$reg/cardio-back:v1" `
  --registry-server $reg --registry-identity system --workload-profile-name Consumption --ingress external --target-port 4000 `
  --cpu 0.5 --memory 1.0Gi --min-replicas 1 --max-replicas 1 `
  --secrets "ia-key=$($s.IA_SERVICE_KEY)" "jwt=$($s.JWT_SECRET)" "admin-pass=$($s.SPECIAL_USER_PASSWORD)" `
            "admin-sign=$($s.SPECIAL_USER_SIGNATURE)" "patient-pass=$($s.PATIENT_USER_PASSWORD)" `
  --env-vars "PORT=4000" "IA_URL=http://ca-cardio-ia" "IA_SERVICE_KEY=secretref:ia-key" "JWT_SECRET=secretref:jwt" `
             "SPECIAL_USER_PASSWORD=secretref:admin-pass" "SPECIAL_USER_SIGNATURE=secretref:admin-sign" `
             "PATIENT_USER_PASSWORD=secretref:patient-pass" `
  --only-show-errors -o none
Check "crear ca-cardio-back"
$backFqdn = & $az containerapp show -n ca-cardio-back -g $rg --query properties.configuration.ingress.fqdn -o tsv
Write-Output "Backend creado en $([int]((Get-Date)-$t0).TotalSeconds)s -> https://$backFqdn"

# 4) Esperar a que el backend vea la IA; si http://<app> no llega, probar el FQDN interno por https
function Wait-Ia($label) {
  for ($i = 0; $i -lt 40; $i++) {
    $h = curl.exe -s --max-time 10 "https://$backFqdn/health"
    if ($h -match '"ia_connected":true') { Write-Host "Salud backend ($label): $h"; return $true }
    Start-Sleep 10
  }
  Write-Host "Salud backend ($label) sin IA: $h"; return $false
}
if (-not (Wait-Ia "IA_URL=http://ca-cardio-ia")) {
  & $az containerapp update -n ca-cardio-back -g $rg --set-env-vars "IA_URL=https://$iaFqdn" --only-show-errors -o none
  Check "update IA_URL"
  if (-not (Wait-Ia "IA_URL=https://$iaFqdn")) { exit 1 }
}

# 5) Frontend
$t0 = Get-Date
& $az containerapp create -n ca-cardio-front -g $rg --environment $cae --image "$reg/cardio-front:v1" `
  --registry-server $reg --registry-identity system --workload-profile-name Consumption --ingress external --target-port 80 `
  --cpu 0.25 --memory 0.5Gi --min-replicas 0 --max-replicas 2 `
  --env-vars "BACKEND_URL=https://$backFqdn" --only-show-errors -o none
Check "crear ca-cardio-front"
$frontFqdn = & $az containerapp show -n ca-cardio-front -g $rg --query properties.configuration.ingress.fqdn -o tsv
Write-Output "Frontend creado en $([int]((Get-Date)-$t0).TotalSeconds)s -> https://$frontFqdn"

# 6) Prueba de punta a punta a traves del frontend (nginx -> backend -> IA)
for ($i = 0; $i -lt 30; $i++) {
  $code = curl.exe -s -o NUL -w "%{http_code}" --max-time 15 "https://$frontFqdn/"
  if ($code -eq "200") { break }; Start-Sleep 10
}
Write-Output "GET / -> $code"
Write-Output "GET /samples via nginx -> $(curl.exe -s -o NUL -w '%{http_code} %{size_download}B' "https://$frontFqdn/samples/dataset_MI_ejemplo.jpg")"
$body = @{ email = "diego@cardiodetect.local"; password = $s.SPECIAL_USER_PASSWORD } | ConvertTo-Json -Compress
$login = Invoke-RestMethod -Method Post -Uri "https://$frontFqdn/api/auth/login" -ContentType "application/json" -Body $body
Write-Output "Login via frontend: $(if ($login.access_token) { 'OK' } else { 'FALLO' })"
$hdr = "Authorization: Bearer $($login.access_token)"
$pat = curl.exe -s "https://$frontFqdn/api/patients" -H $hdr
$pid_ = ([regex]'"id":"([^"]+)"').Match($pat).Groups[1].Value
$res = curl.exe -s -w "`nHTTP %{http_code} en %{time_total}s" -X POST "https://$frontFqdn/api/studies" -H $hdr `
  -F "patient_id=$pid_" -F "image=@D:\Proyecto Ceti\ai\samples\dataset_MI_ejemplo.jpg;type=image/jpeg"
Write-Output ("Subida ECG: " + (([regex]'"status":"[^"]*"|"predicted_class":"[^"]*"|HTTP \d+ en [\d.]+s|"message":"[^"]*"').Matches($res) | ForEach-Object { $_.Value }) -join " | ")
Write-Output "=== LISTO: https://$frontFqdn ==="
