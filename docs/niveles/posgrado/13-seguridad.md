# La seguridad de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en seguridad informática,
> criptografía aplicada o ingeniería de software. Da por leído el **nivel 2**,
> `docs/estudio/04-seguridad.md` (controles, código, 28 brechas y plan de corrección), y lo analiza como
> modelo de amenazas, con cálculos de resistencia y con el marco normativo. El **nivel 1** está en
> `docs/niveles/basico/13-seguridad.md`. Estado al 6 de noviembre de 2026; controles del 24 de septiembre
> y brechas del 27.

## 1. Activos, fronteras de confianza y adversarios

| Activo | Sensibilidad | Dónde reside |
|---|---|---|
| Datos de salud (ECG, diagnósticos, recetas, notas, mensajes) | Sensibles según la LFPDPPP | PostgreSQL, Blob Storage |
| Identidad (CURP, domicilio, contacto) | Personales | PostgreSQL |
| Credenciales (hashes, secretos TOTP cifrados, huellas de tokens) | Críticas | PostgreSQL |
| Secretos del sistema (JWT, clave de cifrado TOTP, clave de servicio, cadena de la base) | Críticos | Secretos de Container Apps; copia local fuera del repositorio |
| Integridad de la decisión clínica (validación, firma, bitácora) | Crítica para la responsabilidad médica | PostgreSQL |

Las fronteras de confianza son tres: internet frente a los ingresos públicos (web y backend), el backend
frente a la red interna (inferencia) y el backend frente a los servicios administrados (base y
almacenamiento). El backend es la única frontera aplicativa; todo control de acceso vive ahí.

Adversarios considerados: un externo sin credenciales, un usuario legítimo que intenta ver datos ajenos
(movimiento horizontal), un cliente modificado (la app es un APK en teléfonos de terceros), un atacante
con una base filtrada y un atacante con un token robado. No se modeló un administrador malicioso de la
suscripción de Azure ni un atacante con acceso al proceso del backend.

## 2. Análisis por STRIDE

| Categoría | Amenaza en CardioDetect | Control | Brecha residual |
|---|---|---|---|
| Suplantación | Robo o adivinación de contraseña | TOTP obligatorio | Sin límite de intentos en la contraseña (brecha 3) |
| Suplantación | Activar la cuenta de otro paciente | Código de activación de un solo uso | — |
| Alteración | Reescribir una validación | La web no lo ofrece | La API acepta una segunda validación (brecha 28) |
| Alteración | Alterar la bitácora | Ninguna ruta la modifica | El usuario de la base es dueño de las tablas (brecha 8) |
| Repudio | Negar una firma o validación | Bitácora con autor y fecha | Firma simple, no avanzada (brecha 1) |
| Divulgación | Movimiento horizontal | Autorización por recurso en cada consulta | Un solo punto de verificación, sin RLS |
| Divulgación | Lectura de imágenes por URL | Enlaces firmados de 10 minutos ligados al recurso | — |
| Divulgación | Prediagnóstico al paciente | Filtrado en la serialización | — (corregida el 24 de septiembre) |
| Divulgación | Enumeración de correos | — | Tiempo de respuesta distinto (brecha 20) |
| Negación de servicio | Fotos enormes a la inferencia | Límite de tamaño en el backend | La inferencia no limita píxeles (brecha 22) |
| Elevación | Token robado reutilizado | Vida de 15 minutos | Renovación sin revocación (brecha 2) |

## 3. Resistencia cuantitativa de los factores

### 3.1 El segundo factor

Con códigos de 6 dígitos y una ventana de tolerancia de $\pm 1$ periodo, cada intento aleatorio acierta
con probabilidad $q = 3 \times 10^{-6}$. El bloqueo admite 5 intentos cada 15 minutos, es decir, 480 al
día, y se reinicia al expirar (brecha 13). Para un atacante que ya tiene la contraseña:

$$
P(\text{éxito en } n \text{ intentos}) = 1 - (1-q)^n \approx 1 - e^{-qn}.
$$

| Horizonte | Intentos | Probabilidad de éxito |
|---|---|---|
| Un día | 480 | 0.0014 |
| Un mes | 14 400 | 0.042 |
| Un año | 175 200 | 0.41 |
| Con tope de 100 fallos y desactivación (NIST SP 800-63B) | 100 | 0.0003 |

El cálculo muestra que la brecha 13, clasificada como baja, no es trivial: sin un tope acumulado, el
factor se degrada con el tiempo frente a un atacante paciente que ya tiene la contraseña. La guía del
NIST pide limitar los intentos fallidos consecutivos a 100 por cuenta. El anti-replay (último periodo
aceptado, con actualización condicional atómica) protege contra la reutilización de un código observado,
no contra la fuerza bruta.

### 3.2 El código de activación

Alfabeto de 31 símbolos y longitud 8: $31^8 \approx 8.5 \times 10^{11}$, unos 39.6 bits. Con 5
intentos cada 15 minutos por correo y vigencia de 7 días, el máximo de intentos sobre un código es 3 360 y
la probabilidad de acierto es del orden de $4 \times 10^{-9}$. La vigencia acota el problema mejor que el
bloqueo.

### 3.3 Derivación de contraseñas

scrypt (Percival, 2009) es una función de derivación con dureza de memoria. Con $N = 2^{14}$ y, si se
usan los parámetros por defecto de Node, $r = 8$ y $p = 1$, la memoria por derivación es
$128 \cdot N \cdot r = 16$ MiB. La recomendación de OWASP es $N = 2^{17}$ (128 MiB), lo que multiplica
por 8 el costo de cada intento fuera de línea. La migración propuesta (volver a derivar al siguiente
inicio de sesión) es la estándar y no exige forzar un cambio de contraseña. La sal es aleatoria por
usuario, lo que impide tablas precalculadas.

### 3.4 Cifrado de secretos TOTP

Los secretos TOTP deben ser recuperables, así que se cifran con AES-256-GCM con nonce aleatorio de 96
bits. NIST SP 800-38D limita el uso de nonces aleatorios a $2^{32}$ cifrados por clave para mantener la
probabilidad de colisión por debajo de $2^{-32}$; el sistema cifra un secreto por usuario, muy por debajo
del límite. El riesgo real no es criptográfico sino de gestión: la clave vive como secreto de la
Container App, y una base filtrada junto con esa clave expone todos los segundos factores.

## 4. Sesiones sin estado y revocación

Los JWT HS256 de acceso (15 minutos) y de renovación (7 días) no tienen estado en el servidor. Cada
renovación emite otro token de renovación de 7 días, así que la ventana de exposición de un token de
renovación robado es **no acotada** mientras el atacante lo use antes de que venza. El cierre de sesión,
el cambio de contraseña y el reinicio del segundo factor no invalidan nada.

La corrección propuesta, un `token_version` por usuario que viaja en el JWT y se compara al renovar, es
una revocación por época: convierte la ventana en «hasta la próxima renovación» para el token de acceso
(15 minutos) y en cero para el de renovación. Es la solución de menor costo que conserva la ausencia de
estado en el camino caliente: sólo `/auth/refresh` consulta la base.

Hay un riesgo no registrado en el nivel 2: con HS256, el secreto que firma también verifica. Su
compromiso permite forjar tokens de cualquier usuario y rol, y no hay rotación de claves documentada
(no existe un identificador de clave en el encabezado). La rotación por `kid` con dos claves vigentes es
el patrón habitual.

## 5. Autorización

El modelo es una mezcla de control por rol (paciente, médico, administrador) y por relación: el médico
accede a un paciente si es titular o si existe la relación `patient_doctors`. Es, en la terminología
actual, un control basado en relaciones expresado como una consulta SQL única. Sus propiedades:

- **Correcto por construcción en cada consulta**, porque no se cachea: un cambio de titular surte efecto
  en la siguiente petición.
- **Sin segunda barrera.** Una ruta nueva que olvide invocar la función tiene acceso irrestricto. La
  seguridad por renglón de PostgreSQL (RLS), con el identificador del médico en una variable de sesión,
  sería la defensa en profundidad; su costo es reestructurar el pool de conexiones para fijar la
  variable por transacción.
- **Inyección SQL descartada** por consultas parametrizadas en todo el almacén y validación de cuerpos
  con zod antes del dominio.

Los enlaces firmados de imágenes son capacidades: el backend verifica el acceso una vez y emite un token
corto ligado al recurso. Es la solución correcta para etiquetas `<img>`, que no pueden mandar el
encabezado de autorización.

## 6. Marco normativo

| Marco | Qué pide | Situación |
|---|---|---|
| LFPDPPP | Consentimiento, finalidad, minimización, derechos ARCO para datos sensibles | Minimización parcial (fotos 90 días); sin aviso de privacidad ni flujo ARCO en el sistema |
| NOM-024-SSA3-2012 | Firma electrónica avanzada, bitácora de accesos, cifrado | Firma simple (limitación declarada); bitácora sin lecturas (brecha 10); cifrado en tránsito |
| NIST SP 800-63B | Autenticadores, límites de intentos, almacenamiento de secretos | TOTP conforme; tope de intentos ausente (brecha 13) |
| OWASP ASVS | Verificación de controles de aplicación por niveles | No se verificó formalmente; el análisis del 24 de septiembre cubre parte del nivel 2 |
| ISO/IEC 27001 | Sistema de gestión de seguridad de la información | Referencia, sin certificar |

La brecha normativa más relevante para un uso clínico es la firma: la NOM-024 exige firma electrónica
avanzada para documentos clínicos y la del sistema es una contraseña. La salida práctica es integrar la
e.firma del SAT, que es un certificado X.509 emitido por una autoridad reconocida.

## 7. Seguridad del componente de aprendizaje automático

Tres amenazas propias del componente de IA, con su evaluación:

- **Entradas adversarias.** Una foto manipulada para forzar una clase. El lector determinista y la
  validación médica reducen el impacto: el sistema no actúa sobre la predicción sin un humano.
- **Envenenamiento por las correcciones.** Las correcciones de los médicos son los rótulos de un modelo
  futuro. Una cuenta de médico comprometida podría sesgarlos. Antes de reentrenar con ellas hace falta
  un control de calidad de rótulos (concordancia entre médicos, revisión de las correcciones atípicas).
- **Inferencia de pertenencia o inversión del modelo.** De bajo riesgo: el modelo se entrenó con un
  conjunto público y la inferencia no es alcanzable desde fuera.

## 8. Cadena de suministro

Las dependencias de Python están fijadas con `constraints.txt` desde el 21 de septiembre, después de que
una versión nueva de Starlette rompió las pruebas sin cambios en el código. Las de Node tienen archivo de
bloqueo, pero el CI no corre `npm audit` ni Dependabot (brecha 12), y las tres imágenes corren como root
(brecha 19). Ninguna de las dos es explotable de forma directa en el estado actual, pero ambas amplían el
radio de impacto de una vulnerabilidad en una dependencia.

## 9. Priorización

El nivel 2 ordena el plan por costo y cobertura. Visto como riesgo (probabilidad por impacto) y con los
cálculos de la sección 3, el orden para un piloto sería:

1. Revocación de sesiones (brecha 2) y límite de intentos en contraseña y firma con tope acumulado
   (brechas 3 y 13).
2. Encabezados de seguridad y token fuera de `localStorage` (brechas 4 y 6), porque la combinación de XSS
   y token legible es la vía más directa a la elevación.
3. Mínimo privilegio en la base, bitácora inmutable, TLS verificado y firewall cerrado (brechas 8, 9 y 26).
4. Bitácora de lecturas (brecha 10), por la NOM-024.
5. Firma electrónica avanzada (brecha 1), si las recetas van a tener validez legal.

## 10. Agenda

| Trabajo | Método |
|---|---|
| Verificación formal de controles | OWASP ASVS nivel 2 con evidencia por requisito |
| Prueba de penetración | Externa, con alcance acordado, contra un entorno de prueba igual al de producción |
| Evaluación de impacto en la privacidad | Inventario de tratamientos, finalidades, bases de legitimación y riesgos para el titular |
| Modelo de amenazas del componente de IA | Árboles de ataque para entradas adversarias y envenenamiento de rótulos |

## 11. Preguntas de un comité de posgrado

**¿Por qué implementar TOTP a mano?** Son 82 líneas, sin dependencias, probadas contra los vectores del
RFC 6238. El riesgo de un error sutil es real; los vectores oficiales y la comparación en tiempo
constante lo mitigan. Una librería mantenida habría sido igual de válida.

**¿No basta con HTTPS para proteger el token en la web?** No contra XSS: un script inyectado lee
`localStorage`. Una cookie HttpOnly lo pone fuera del alcance de los scripts; el proxy de nginx ya pone
web y API en el mismo origen, lo que facilita `SameSite`.

**¿Qué pasa si se filtra la base?** Las contraseñas resisten por scrypt (mejor con $N = 2^{17}$), los
segundos factores resisten mientras la clave de cifrado no se filtre con ella, y los datos clínicos
quedan expuestos en claro: no hay cifrado a nivel de aplicación.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Dworkin, M. (2007). *Recommendation for block cipher modes of operation: Galois/Counter Mode (GCM)
  and GMAC* (NIST SP 800-38D).
- Grassi, P. A., et al. (2017). *Digital identity guidelines: Authentication and lifecycle management*
  (NIST SP 800-63B).
- M'Raihi, D., et al. (2011). *TOTP: Time-based one-time password algorithm* (RFC 6238).
- OWASP Foundation. *Application Security Verification Standard* y *Password Storage Cheat Sheet*.
- Percival, C. (2009). Stronger key derivation via sequential memory-hard functions. *BSDCan*.
- Shostack, A. (2014). *Threat modeling: Designing for security*. Wiley.
