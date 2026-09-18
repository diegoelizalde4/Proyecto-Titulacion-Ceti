# Compila el APK e instala la app COMO ACTUALIZACION sobre la que ya esta en el
# telefono, sin borrarla. Android conserva los datos de la app -entre ellos la
# sesion guardada y el telefono de confianza- si el paquete y la FIRMA coinciden
# y el versionCode no baja. Desinstalar antes es lo que obliga a volver a
# escribir correo, contrasena y codigo del autenticador.
#
#   pwsh -File scripts/actualizar-apk.ps1
#   pwsh -File scripts/actualizar-apk.ps1 -ApiUrl http://192.168.1.70:4000/api
#   pwsh -File scripts/actualizar-apk.ps1 -SoloInstalar      # usa el APK ya compilado
#
# La clave de firma se guarda fuera del repositorio (~/.cardiodetect). Si se
# pierde, ningun APK futuro podra instalarse encima: habria que desinstalar.
[CmdletBinding()]
param(
  [string]$ApiUrl = "https://ca-cardio-back.bluerock-fffacad9.mexicocentral.azurecontainerapps.io/api",
  [switch]$SoloInstalar,
  [switch]$Limpiar
)

$ErrorActionPreference = "Stop"
$app = Split-Path -Parent $PSScriptRoot
Set-Location $app

$firmaGuardada = Join-Path $env:USERPROFILE ".cardiodetect\android-firma.keystore"
$firmaProyecto = Join-Path $app "android\app\debug.keystore"
$apk = Join-Path $app "android\app\build\outputs\apk\release\app-release.apk"

function Buscar-Jdk {
  # Gradle necesita un JDK; el de Android Studio (jbr) es el que se sabe compatible.
  # Un JDK muy nuevo (25) rompe el plugin de Kotlin, asi que no se toma cualquiera.
  if ($env:JAVA_HOME -and (Test-Path "$env:JAVA_HOME\bin\java.exe")) { return $env:JAVA_HOME }
  $candidatos = @(
    "$env:LOCALAPPDATA\Programs\Android Studio\jbr",
    "C:\Program Files\Android\Android Studio\jbr",
    "D:\Androide\jbr"
  )
  foreach ($c in $candidatos) { if (Test-Path "$c\bin\java.exe") { return $c } }
  throw "No se encontro un JDK. Instala Android Studio o define JAVA_HOME."
}

function Buscar-Adb {
  $cmd = Get-Command adb -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }
  foreach ($raiz in @($env:ANDROID_HOME, $env:ANDROID_SDK_ROOT, "$env:LOCALAPPDATA\Android\Sdk")) {
    if ($raiz) {
      $ruta = Join-Path $raiz "platform-tools\adb.exe"
      if (Test-Path $ruta) { return $ruta }
    }
  }
  throw "No se encontro adb. Instala las Platform Tools o define ANDROID_HOME."
}

$adb = Buscar-Adb
Write-Output "adb: $adb"

$env:JAVA_HOME = Buscar-Jdk
Write-Output "JDK: $env:JAVA_HOME"
if (-not $env:ANDROID_HOME) { $env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk" }
$env:ANDROID_SDK_ROOT = $env:ANDROID_HOME

# ---- telefono conectado -----------------------------------------------------
# @() fuerza el arreglo: con un solo telefono, sin esto la variable es una cadena
# y [0] devolveria su primera letra.
$dispositivos = @(& $adb devices | Select-Object -Skip 1 | Where-Object { $_ -match "\tdevice$" })
if ($dispositivos.Count -eq 0) {
  throw "Ningun telefono conectado. Conectalo por USB con la depuracion USB activada y acepta el aviso en la pantalla."
}
Write-Output "Telefono: $($dispositivos[0] -replace '\s+device$', '')"

# ---- compilacion ------------------------------------------------------------
if (-not $SoloInstalar) {
  if ($Limpiar -or -not (Test-Path (Join-Path $app "android\app\build.gradle"))) {
    Write-Output "Regenerando el proyecto nativo (prebuild)..."
    & npx expo prebuild --platform android --clean
    if ($LASTEXITCODE -ne 0) { throw "Fallo expo prebuild" }
  }

  # La firma manda: prebuild reescribe android/, asi que se restaura la clave
  # con la que se firmo lo que ya esta instalado. La primera vez se guarda.
  if (Test-Path $firmaGuardada) {
    Copy-Item $firmaGuardada $firmaProyecto -Force
    Write-Output "Clave de firma restaurada desde $firmaGuardada"
  } elseif (Test-Path $firmaProyecto) {
    New-Item -ItemType Directory -Force -Path (Split-Path $firmaGuardada) | Out-Null
    Copy-Item $firmaProyecto $firmaGuardada
    Write-Output "Clave de firma guardada en $firmaGuardada (no la pierdas)"
  }

  $env:EXPO_PUBLIC_API_URL = $ApiUrl
  Write-Output "Compilando con EXPO_PUBLIC_API_URL=$ApiUrl ..."
  Push-Location (Join-Path $app "android")
  try {
    & .\gradlew.bat assembleRelease
    if ($LASTEXITCODE -ne 0) { throw "Fallo la compilacion de Gradle" }
  } finally { Pop-Location }
}

if (-not (Test-Path $apk)) { throw "No existe $apk" }
Write-Output "APK: $apk ($([math]::Round((Get-Item $apk).Length / 1MB, 1)) MB)"

# ---- instalacion como actualizacion ----------------------------------------
# -r reinstala conservando los datos. Sin -r, adb rechaza el paquete existente.
$salida = & $adb install -r $apk 2>&1
$salida | ForEach-Object { Write-Output $_ }
# adb devuelve varias lineas; -match sobre un arreglo FILTRA en vez de responder
# si hay coincidencia, asi que se comparan como un solo texto.
$texto = ($salida | Out-String)

if ($texto -match "INSTALL_FAILED_UPDATE_INCOMPATIBLE|INSTALL_FAILED_VERSION_DOWNGRADE|signatures do not match") {
  Write-Output ""
  Write-Output "La instalacion como actualizacion no fue posible:"
  Write-Output "  - Firmas distintas: el APK instalado se firmo con otra clave (por ejemplo, uno de EAS)."
  Write-Output "    Unica salida: desinstalar ('adb uninstall mx.ceti.cardiodetect') y volver a entrar una vez."
  Write-Output "  - versionCode menor: sube 'expo.android.versionCode' en app.json."
  exit 1
}
if ($texto -notmatch "Success") { Write-Output "La instalacion no termino con Success."; exit 1 }

Write-Output ""
Write-Output "Listo. La app se actualizo conservando los datos: deberia abrir con la sesion iniciada."
