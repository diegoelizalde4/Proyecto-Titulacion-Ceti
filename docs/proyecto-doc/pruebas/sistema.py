# -*- coding: utf-8 -*-
"""Secciones 5 (prueba de humo) y 6 (pruebas de sistema)."""
from doclib import caption, code, h1, h2, note, para, table


def build(doc):
    _humo(doc)
    _sistema(doc)


# --------------------------------------------------------------------------
def _humo(doc):
    h1(doc, "5. Prueba de humo")
    para(doc,
         "Una prueba de humo es una verificación breve de que el sistema arranca y sus funciones "
         "básicas responden. Se ejecuta antes de invertir tiempo en pruebas más largas: si falla, "
         "no tiene sentido seguir. El nombre viene de la electrónica, donde se encendía un "
         "circuito nuevo para ver si echaba humo.")

    h2(doc, "5.1 Prueba de humo en el CI")
    para(doc,
         "El trabajo docker-build del flujo de GitHub Actions construye las tres imágenes Docker y "
         "después arranca la de IA. Consulta /health cada 3 segundos, hasta 30 veces, y sólo da la "
         "prueba por buena cuando la respuesta contiene model_loaded igual a true.")
    code(doc,
         "- name: Prueba de humo de la imagen de IA\n"
         "  run: |\n"
         "    docker run -d --name ia -p 8000:8000 cardiodetect-ai\n"
         "    for i in $(seq 1 30); do\n"
         "      if curl -sf http://localhost:8000/health | grep -q '\"model_loaded\":true'; then\n"
         "        echo \"IA lista\"; docker rm -f ia; exit 0\n"
         "      fi\n"
         "      sleep 3\n"
         "    done\n"
         "    echo \"La IA no respondió con el modelo cargado\"; docker logs ia; exit 1")
    caption(doc, "Figura 5. Paso de humo en .github/workflows/ci.yml.")
    para(doc,
         "Este paso se añadió el 6 de septiembre después de un incidente. La imagen de IA llevaba "
         "tiempo rota porque le faltaba la biblioteca OpenCV, y nadie lo supo hasta intentar "
         "desplegarla. Las pruebas de pytest no lo detectaban porque corren fuera del contenedor, "
         "con otras dependencias instaladas. La prueba de humo comprueba el artefacto que se despliega, que "
         "es la imagen, y no el código fuente.")

    h2(doc, "5.2 Prueba de humo tras el despliegue")
    para(doc,
         "Después del despliegue del 13 de septiembre (backend v3 y frontend v4 en Azure Container "
         "Apps) verificamos cinco puntos sin iniciar sesión con cuentas reales. Los cinco dieron "
         "el resultado esperado.")
    table(doc,
          ["#", "Verificación", "Esperado", "Obtenido"],
          [["1", "Login del médico y del paciente sólo con contraseña", "Pide configurar el "
            "autenticador; no entrega token", "Correcto"],
           ["2", "Activación de cuenta con un código falso", "401", "401"],
           ["3", "Alta de paciente sin sesión", "401", "401"],
           ["4", "Web publicada", "Incluye la página «Nuevo paciente»", "Correcto"],
           ["5", "/health del backend", "IA conectada", "Correcto"]],
          widths=[0.8, 6.2, 5.6, 3.3], size=9)
    caption(doc, "Tabla 12. Prueba de humo posterior al despliegue del 13 de septiembre de 2026.")

    h2(doc, "5.3 Script de humo")
    para(doc,
         "La verificación posterior al despliegue se hacía a mano y cambiaba de una ronda a otra. "
         "La fijamos en infra/azure/humo.ps1, que ejecuta ocho comprobaciones y termina con código "
         "de error si alguna falla. Ninguna completa el segundo factor ni crea datos, así que "
         "puede correr contra producción después de cada despliegue.")
    table(doc,
          ["ID", "Comprobación", "Resultado esperado", "Local, 17/09/2026"],
          [["HU-01", "GET / en la web", "200 con la SPA en menos de 3 s", "OK (67 ms)"],
           ["HU-02", "GET /health del backend", "200 con ia_connected verdadero", "OK (23 ms)"],
           ["HU-03", "Login con contraseña incorrecta", "401", "OK"],
           ["HU-04", "Login con la contraseña correcta", "Pide el segundo paso; sin access_token",
            "OK"],
           ["HU-05", "GET /api/patients sin token", "401", "OK"],
           ["HU-06", "GET /api/medications sin token", "401", "OK"],
           ["HU-07", "Encabezados", "HTTPS en la nube; sin X-Powered-By", "**FALLA**: "
            "X-Powered-By: Express"],
           ["HU-08", "Revisiones de Container Apps (con -RevisarAzure)", "Running; una réplica "
            "en el backend", "No aplica en local"]],
          widths=[1.5, 5.2, 5.4, 3.8], size=9)
    caption(doc, "Tabla 13. Resultado de humo.ps1 contra la web y el backend locales.")
    para(doc,
         "Lo ejecutamos contra la web y el backend levantados en local, con el contenedor real de "
         "la IA. Siete comprobaciones pasaron. HU-07 falló, como anticipaba la versión 1.0: "
         "Express anuncia en cada respuesta qué servidor usa, lo que facilita a un atacante "
         "buscar vulnerabilidades conocidas de esa tecnología. La corrección es desactivar el "
         "encabezado o instalar helmet, pendiente P1-2 del proyecto. La salida quedó en "
         "docs/proyecto-doc/pruebas/evidencias/humo-local-2026-09-17.txt.")
    note(doc,
         "No lo ejecutamos contra Azure. Aunque sólo hace lecturas, es tráfico contra el sistema "
         "de producción y requiere la autorización del responsable del despliegue. El comando es "
         ".\\humo.ps1 -RevisarAzure con una sesión de az activa.")


# --------------------------------------------------------------------------
def _sistema(doc):
    h1(doc, "6. Pruebas de sistema")
    para(doc,
         "Las pruebas de sistema evalúan el producto completo contra sus requisitos, incluidos los "
         "no funcionales: desempeño, rendimiento, robustez y seguridad. En CardioDetect se "
         "dividen en dos frentes. El primero mide si el modelo de IA clasifica bien, y ninguna "
         "prueba de código puede responder eso. El segundo verifica el sistema desplegado en "
         "Azure de punta a punta.")
    _modelo(doc)
    _robustez(doc)
    _rendimiento(doc)
    _navegador(doc)
    _e2e(doc)
    _dispositivo(doc)
    _propuestas(doc)


def _modelo(doc):
    h2(doc, "6.1 Desempeño del clasificador")
    para(doc,
         "El modelo XGBoost se entrenó con las imágenes del conjunto de Khan y Hussain (2021), "
         "con 299 características por imagen y pesos de clase balanceados. La evaluación original "
         "partió las imágenes al azar y dio una exactitud de 0.949 en validación cruzada y de "
         "0.978 en un conjunto reservado, con sensibilidad de 1.000 para infarto. El 27 de "
         "septiembre se encontró que el conjunto repite archivos: 927 imágenes son 490 "
         "electrocardiogramas distintos, y los infartos son 30 archivos copiados hasta ocho "
         "veces. Esas particiones ponían copias de la prueba en el entrenamiento. Las tablas "
         "siguientes repiten la evaluación con cada electrocardiograma una sola vez: validación "
         "cruzada repetida 5 × 5, que produce 25 estimaciones, y una predicción fuera de pliegue "
         "de los 490 para los intervalos de confianza.")
    table(doc,
          ["Métrica", "Valor", "Esquema"],
          [["Exactitud", "0.903 ± 0.019", "Validación cruzada 5 × 5, ECG distintos"],
           ["F1 macro", "0.842 ± 0.041", "Validación cruzada 5 × 5, ECG distintos"],
           ["Exactitud", "0.904 (IC 95 %: 0.875 a 0.927)", "Fuera de pliegue, 490 ECG"],
           ["F1 macro", "0.854", "Fuera de pliegue, 490 ECG"],
           ["ROC-AUC (uno contra el resto)", "0.987", "Fuera de pliegue, 490 ECG"]],
          widths=[5.0, 3.4, 7.5], size=9)
    caption(doc, "Tabla 14. Métricas globales del clasificador sin fuga "
                 "(ai/outputs/model/evaluacion/dedup.json).")
    table(doc,
          ["Clase", "ECG distintos", "Sensibilidad fuera de pliegue (IC 95 %)",
           "Media 5 × 5 y peor partición"],
          [["Infarto de miocardio (MI)", "30", "**0.600** (0.406 a 0.773)", "0.547 · 0.167"],
           ["Normal", "142", "0.951 (0.901 a 0.980)", "0.962 · 0.893"],
           ["Historial de infarto (PMI)", "86", "0.814 (0.716 a 0.890)", "0.832 · 0.647"],
           ["Latidos anormales (HB)", "232", "0.948 (0.911 a 0.973)", "0.939 · 0.848"]],
          widths=[5.4, 3.6, 3.2, 3.7], size=9)
    caption(doc, "Tabla 15. Sensibilidad por clase sin fuga (intervalo de Clopper-Pearson).")
    para(doc,
         "La métrica que se priorizó fue la sensibilidad para infarto, siguiendo la decisión "
         "ADR-005: en triaje, un infarto que pasa como normal cuesta más que una falsa alarma. "
         "Sin copias **no se cumple**: de los 30 infartos distintos se reconocieron 18; ocho se "
         "clasificaron como latido anormal, dos como normales y dos como historial de infarto. "
         "Con tan pocos casos el intervalo es ancho. Es el error que el médico debe vigilar al "
         "validar, y el motivo del reentrenamiento pendiente.")
    para(doc,
         "Hicimos además pruebas de control para descartar que el modelo aprendiera un atajo. Un "
         "modelo entrenado sólo con variables de calibración quedó en 0.333 de exactitud, cerca "
         "del azar para cuatro clases. Un modelo sólo con morfología de la onda alcanzó 0.906, "
         "igual que el completo (0.903), y una prueba de permutación de etiquetas dio p = 0.02. "
         "Las tres cifras son sin copias. La señal diagnóstica está en la forma de la onda.")
    note(doc,
         "Límite de esta evidencia: todas las cifras provienen de un único conjunto de datos, "
         "escaneado en condiciones controladas. La validación externa con PTB-XL y con fotografías "
         "de celular tomadas en consulta sigue pendiente (riesgo R-05). Hasta completarla, las "
         "métricas describen el desempeño en ese conjunto y no en uso clínico.")


def _robustez(doc):
    h2(doc, "6.2 Robustez ante fotografías degradadas")
    para(doc,
         "Un paciente fotografía su electrocardiograma con el celular, no con un escáner. Para "
         "medir cuánto tolera el pipeline, el script validate_robustness.py tomó 12 imágenes "
         "limpias y les aplicó ocho degradaciones en cuatro severidades crecientes. Se midieron "
         "dos cosas: si la extracción seguía siendo utilizable y si se detectaba el pulso de "
         "calibración, del que depende la conversión a milivoltios.")
    table(doc,
          ["Degradación", "Severidades", "Extracción utilizable", "Calibración detectada"],
          [["Brillo (oscurecer y aclarar)", "0.4 a 2.2", "100 %", "100 %"],
           ["Desenfoque", "Núcleo 3 a 9", "100 %", "100 %"],
           ["Compresión JPEG", "Calidad 50 a 10", "100 %", "100 %"],
           ["Perspectiva", "0.03 a 0.12", "100 %", "100 %"],
           ["Baja resolución", "75 % a 30 %", "100 %", "100 %"],
           ["Iluminación desigual", "0.2 a 0.65", "100 %", "100 %"],
           ["Rotación", "2°, 5°, 8°", "100 %", "100 %, 83 %, 92 %"],
           ["Rotación extrema", "12°", "100 %", "**0 %**"]],
          widths=[4.4, 3.4, 4.0, 4.1], size=9)
    caption(doc, "Tabla 16. Robustez del pipeline, 12 imágenes por celda "
                 "(ai/outputs/robustness_after.csv).")
    para(doc,
         "La primera ejecución, del 16 de junio, mostró que la calibración se perdía desde 8° de "
         "rotación. Con esa evidencia se ajustó la detección del pulso y se repitió la prueba. La "
         "tabla muestra el resultado después del ajuste. A 12° la calibración todavía falla y el "
         "sistema cae a una escala de respaldo, que marca en la respuesta. Lo registramos como "
         "defecto conocido.")


def _rendimiento(doc):
    h2(doc, "6.3 Rendimiento")
    para(doc,
         "El requisito RNF-05 pide que la inferencia tarde menos de 5 segundos en CPU. Sobre una "
         "muestra de 150 imágenes del conjunto de datos (semilla 42), la extracción tardó 491 ms "
         "en la mediana y 534 ms en el percentil 95. El servicio completo respondió entre 300 y "
         "870 ms por imagen. La extracción fue utilizable en el 100 % de la muestra, con 13 de 13 "
         "derivaciones y calibración detectada en todas.")
    para(doc,
         "No se ha medido el comportamiento con varias peticiones simultáneas. El backend corre "
         "con una sola réplica porque el bloqueo de intentos vive en memoria, así que la "
         "concurrencia es un riesgo real. La sección 6.7 propone la prueba de carga.")


def _navegador(doc):
    h2(doc, "6.4 Punta a punta en el navegador")
    para(doc,
         "Las pruebas de componente de la web simulan el backend, y las del backend no ven la "
         "interfaz. Para cubrir la unión escribimos dos pruebas con Playwright que abren Chromium "
         "sobre la web real servida por Vite, conectada al backend real. Playwright arranca y "
         "apaga ambos servidores.")
    table(doc,
          ["Prueba", "Pasos", "Resultado"],
          [["La contraseña sola no abre el panel", "Correo y contraseña; aparece la pantalla de "
            "configuración con la clave; ir a /pacientes devuelve a /login", "Aprobada"],
           ["Primer acceso, expediente y autorización", "Lee la clave de configuración en "
            "pantalla y calcula el código como Google Authenticator; un código equivocado muestra "
            "error; con el correcto entra; abre a María López, su electrocardiograma y pulsa "
            "«Autorizar»; al recargar, «Estudio validado» persiste", "Aprobada"]],
          widths=[4.2, 9.2, 2.5], size=9)
    caption(doc, "Tabla 17. Pruebas de navegador con Playwright (web/frontend/e2e/hitl.spec.ts).")
    para(doc,
         "Es la prueba más cercana a lo que hará el médico en la sesión de aceptación, y la única "
         "que ejercita el segundo factor tal como lo vive el usuario. El proxy de Vite apuntaba a "
         "un puerto fijo; para estas pruebas se volvió configurable con VITE_BACKEND_URL, sin "
         "efecto en la versión compilada.")


def _e2e(doc):
    h2(doc, "6.5 Prueba de punta a punta en Azure")
    para(doc,
         "El script infra/azure/e2e-v2.ps1 recorre el sistema desplegado a través del frontend "
         "público, igual que lo haría un navegador. Pasa por nginx, el backend, PostgreSQL, Blob "
         "Storage y el servicio de IA. Sus pasos son estos:")
    table(doc,
          ["Paso", "Acción", "Verifica"],
          [["1", "Login del médico con contraseña y código del autenticador", "Acceso en dos "
            "pasos"],
           ["2", "Listar pacientes", "Lectura desde PostgreSQL"],
           ["3", "Editar fecha de nacimiento, teléfono y tipo de sangre", "Escritura y cálculo "
            "de edad"],
           ["4", "Consultar el estado de la cuenta de la app del paciente", "Alta y activación"],
           ["5", "Crear una nota clínica", "Autor y fecha automáticos"],
           ["6", "Subir un PDF al expediente y descargarlo", "Blob Storage y enlace firmado"],
           ["7", "Subir dataset_MI_ejemplo.jpg y descargar su imagen", "Orquestación con la IA "
            "real"],
           ["8", "Leer el perfil del médico", "Perfil"],
           ["9", "Login del paciente, consultar días y huecos, reservar cita", "Flujo de la app"],
           ["10", "Reservar el mismo horario otra vez", "409 por choque de horario"],
           ["11", "Cancelar la cita de prueba", "Limpieza de datos"]],
          widths=[1.2, 8.6, 6.1], size=9)
    caption(doc, "Tabla 17. Pasos de la prueba de punta a punta (infra/azure/e2e-v2.ps1).")
    para(doc,
         "La versión anterior del script, que entraba sólo con contraseña, se ejecutó con éxito el "
         "12 de septiembre contra PostgreSQL y Blob Storage. Tras añadir el segundo factor el 13 de "
         "septiembre, el script pide el código del autenticador como parámetro. Esa ejecución está "
         "pendiente: el agente de desarrollo no debía completar el segundo factor con la cuenta "
         "del médico, porque el autenticador quedaría ligado a un secreto que el titular no tiene. "
         "Diego decidió posponerla hasta configurar su propio autenticador.")


def _dispositivo(doc):
    h2(doc, "6.6 Verificación en un dispositivo real")
    para(doc,
         "La app se compiló como APK y se instaló por USB en un Samsung Galaxy M35 con Android 16. "
         "El 13 de septiembre se escaneó un electrocardiograma impreso con la cámara y se subió "
         "contra el backend de Azure; la subida funcionó. Esta prueba fue exploratoria y la hizo "
         "el propio desarrollador, así que cuenta como prueba de sistema y no como aceptación. "
         "Tampoco cubre otros modelos de teléfono ni versiones anteriores de Android.")


def _propuestas(doc):
    h2(doc, "6.7 Pruebas de sistema propuestas")
    table(doc,
          ["ID", "Tipo", "Escenario", "Criterio de aprobación"],
          [["SP-01", "Funcional", "Ejecutar e2e-v2.ps1 con los códigos del médico y del "
            "paciente", "Los 11 pasos terminan sin ERROR"],
           ["SP-02", "Validación externa", "Clasificar 50 fotografías de ECG tomadas con celular "
            "y etiquetadas por un cardiólogo", "Sensibilidad para MI ≥ 0.90; se reporta la "
            "matriz de confusión"],
           ["SP-03", "Carga", "k6 con 10 usuarios virtuales subiendo ECG durante 5 minutos",
            "p95 < 5 s y 0 % de errores 5xx"],
           ["SP-04", "Seguridad", "OWASP ZAP en modo base contra el frontend y la API",
            "Sin alertas de riesgo alto"],
           ["SP-05", "Seguridad (RBAC) en Azure", "Repetir CP-10 contra el sistema desplegado con "
            "dos cuentas de médico", "403 o 404; nunca los datos. En local ya pasa (sección 4.1)"],
           ["SP-06", "Seguridad", "Seis intentos de código TOTP incorrecto seguidos",
            "Bloqueo al quinto, también a través del ingress de Azure"],
           ["SP-07", "Compatibilidad", "La web en Chrome, Edge y Firefox, y la app en dos "
            "teléfonos Android de gama baja", "Flujo HITL completo en cada uno"],
           ["SP-08", "Recuperación", "Reiniciar la réplica del backend a mitad de una sesión",
            "Los datos persisten en PostgreSQL; el usuario vuelve a entrar"]],
          widths=[1.5, 2.8, 6.6, 5.0], size=8.5)
    caption(doc, "Tabla 18. Pruebas de sistema propuestas.")
