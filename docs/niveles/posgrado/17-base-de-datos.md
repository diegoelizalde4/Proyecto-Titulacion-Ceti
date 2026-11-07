# La base de datos de CardioDetect: análisis de posgrado

> **Nivel 3 de 3: posgrado.** Para lectores con formación de posgrado en bases de datos o sistemas
> distribuidos. Da por leído el **nivel 2**, `docs/estudio/08-base-de-datos.md` (19 tablas, índices,
> consultas, transacciones y código), y analiza el modelo de consistencia, los niveles de aislamiento,
> la corrección de cada patrón de concurrencia y la evolución del esquema. El **nivel 1** está en
> `docs/niveles/basico/17-base-de-datos.md`. Estado al 6 de noviembre de 2026.

## 1. Resumen del diseño

PostgreSQL 16 administrado (servidor flexible B1ms, sin alta disponibilidad), 19 tablas en un esquema
mayoritariamente normalizado con columnas JSONB para los artefactos de la inferencia, 6 tipos
enumerados, 14 índices declarados, acceso exclusivo desde el backend con un pool de 10 conexiones y
consultas parametrizadas. La persistencia se abstrae tras la interfaz `Store`, con un adaptador en
memoria verificado contra el de PostgreSQL por 25 pruebas de contrato.

## 2. Aislamiento y anomalías

PostgreSQL usa por defecto **Read Committed**, y el backend no eleva el nivel en ninguna transacción. En
Read Committed cada sentencia ve una instantánea al inicio de la sentencia, no de la transacción, así que
son posibles las lecturas no repetibles y las anomalías de escritura sesgada (*write skew*) entre
sentencias (Berenson et al., 1995). El diseño las evita con tres técnicas distintas, que conviene
analizar una por una porque cada una cierra una anomalía concreta.

### 2.1 Actualización condicional (comparar y escribir en una sentencia)

El anti-replay del TOTP es el caso típico de *lost update* entre «leer el último periodo» y «escribirlo».
La implementación lo cierra moviendo la condición al `WHERE` de la actualización:

```sql
UPDATE users SET totp_last_step = $2
WHERE id = $1 AND (totp_last_step IS NULL OR totp_last_step < $2)
```

En Read Committed, si dos transacciones actualizan la misma fila, la segunda espera el candado de fila,
y al liberarse **reevalúa la condición sobre la versión nueva** (el comportamiento de
*EvalPlanQual*). La segunda encuentra `totp_last_step = $2` y no actualiza; `rowCount = 0` señala que
perdió. Es una operación de comparar e intercambiar (*compare-and-swap*) correcta sin elevar el
aislamiento. El mismo patrón protege la activación de cuentas y el registro del autenticador.

### 2.2 Candado consultivo para el número de expediente

`MAX(...) + 1` es la anomalía clásica de *write skew*: dos transacciones leen el mismo máximo e insertan el
mismo número. El diseño serializa la sección crítica con `pg_advisory_xact_lock(hashtext(...))`, que se
libera al terminar la transacción, y deja la restricción `UNIQUE` como red final. Es correcto y barato
con baja concurrencia de altas. Dos alternativas: una secuencia (`nextval`), que no serializa pero deja
huecos al abortar, y aislamiento Serializable (Ports y Grittner, 2012), que detectaría el conflicto y
abortaría una transacción con necesidad de reintento. Para un número de expediente visible para humanos,
el candado sin huecos es una elección razonable.

### 2.3 Unicidad parcial para las citas

La reserva doble de un hueco es otra forma de *write skew* («comprobar que está libre» e «insertar»). Se
resuelve declarativamente con un índice único parcial:

```sql
CREATE UNIQUE INDEX uq_appointments_doctor_slot
  ON appointments(doctor_id, starts_at) WHERE status = 'confirmada';
```

La base garantiza la invariante sin importar el aislamiento; el backend traduce el código `23505` a una
respuesta de conflicto. La parcialidad hace que una cancelación libere el hueco sin borrar la fila,
conservando la historia. Una limitación: la invariante es de igualdad en `starts_at`, no de traslape de
intervalos. Si el médico cambiara la duración de sus citas, dos citas podrían traslaparse con inicios
distintos. La restricción correcta para traslapes es una de exclusión con un índice GiST sobre rangos
(`EXCLUDE USING gist (doctor_id WITH =, tstzrange(starts_at, ends_at) WITH &&)`).

### 2.4 Atomicidad de las operaciones compuestas

Las operaciones que escriben varias tablas (alta de paciente, validación, borrado de estudio, receta con
partidas) usan una conexión dedicada con `BEGIN`/`COMMIT`/`ROLLBACK` y la liberan en `finally`. Es la
atomicidad clásica; el `finally` evita la fuga de conexiones que agotaría un pool de 10 tras 10 errores.

## 3. Idempotencia y la semántica de reemplazo

Reanalizar y revalidar usan `INSERT ... ON CONFLICT (study_id) DO UPDATE`. Es una operación idempotente
para el reanálisis (la última predicción es la vigente) pero **destruye historia** en la validación: la
tabla conserva sólo la última decisión, y la segunda validación sobrescribe la primera (brecha 28). Para
un registro clínico, la semántica correcta es de sólo anexar: o se rechaza la segunda validación con un
conflicto, o se guardan todas con marca de tiempo y la vigente se deriva. La bitácora conserva las dos
acciones, pero la bitácora tampoco es inmutable (sección 5).

## 4. Evolución del esquema

El esquema se aplica completo en cada arranque y es idempotente por construcción: `IF NOT EXISTS`, `ADD
COLUMN IF NOT EXISTS` y bloques `DO` que atrapan `duplicate_object` o consultan el catálogo antes de un
cambio de tipo. Es una forma de migración declarativa convergente: el estado final no depende del estado
inicial, siempre que los cambios sean aditivos.

Sus límites formales:

1. **Sólo cambios aditivos son seguros.** Renombrar o eliminar una columna no se expresa de forma
   convergente sin conocer el estado previo; el bloque condicional que convirtió `final_class` de
   enumerado a texto muestra el costo de un cambio no aditivo.
2. **Sin registro de versión.** No se puede responder «qué versión del esquema tiene esta base» salvo
   inspeccionándola.
3. **Acoplamiento al arranque.** Un error en el esquema impide arrancar el backend; Container Apps
   mantiene la revisión anterior, lo que convierte el fallo en no disruptivo, pero el despliegue queda
   bloqueado.
4. **Compatibilidad entre versiones.** Durante un despliegue conviven la revisión vieja y la nueva contra
   el mismo esquema ya ampliado. La convención de cambios aditivos garantiza compatibilidad hacia atrás
   (la versión vieja ignora columnas nuevas); un cambio destructivo la rompería.

## 5. Integridad de la bitácora

El diseño declara `audit_log` de sólo inserción, pero el backend se conecta como dueño de las tablas, que
puede actualizar y borrar. La inmutabilidad es una propiedad del código, no de la base. Tres niveles de
garantía, de menor a mayor:

| Nivel | Mecanismo | Qué protege |
|---|---|---|
| Permisos | Usuario de aplicación sin `UPDATE` ni `DELETE` sobre `audit_log` | Contra errores y contra un backend comprometido sin credenciales de dueño |
| Disparador | `BEFORE UPDATE OR DELETE` que lanza error | Lo mismo, incluso para usuarios con permiso |
| Encadenamiento criptográfico | Cada fila guarda el hash de la anterior | Detecta alteraciones hechas por un dueño, sin impedirlas |

Para cumplir la NOM-024 en trazabilidad, además hay que registrar lecturas del expediente, lo que cambia
el perfil de escritura: cada consulta clínica genera una inserción.

## 6. JSONB y el modelo de los artefactos de inferencia

Las salidas de la inferencia (hallazgos, señales, calidad, imágenes, distribución, mediciones) se guardan
como JSONB en `predictions`. La elección es correcta para artefactos que se leen enteros y cuya forma
evoluciona con el modelo. Tiene dos costos. No hay validación de esquema en la base (la forma la impone el
contrato JSON de la inferencia y el código), y las consultas analíticas sobre esos campos (por ejemplo,
«estudios con QTc mayor de 500 ms») exigen índices de expresión o columnas generadas. Para la regla de
riesgo, que lee mediciones, una columna generada con las mediciones clave permitiría ordenar la cola en
la base en lugar de en el backend.

## 7. Seguridad de los datos en la base

| Riesgo | Estado | Corrección |
|---|---|---|
| Conexión TLS sin verificar certificado (`rejectUnauthorized: false`) | Vulnerable a suplantación del servidor en la ruta | Verificar contra la raíz de Azure |
| Usuario de aplicación es el dueño | Radio de impacto total ante compromiso del backend | Mínimo privilegio |
| Aislamiento entre médicos sólo en el código | Un olvido en una ruta expone todo | RLS con el médico en una variable de sesión, fijada por transacción (`SET LOCAL`) |
| Firewall «cualquier servicio de Azure» | La autenticación queda como única barrera | Red privada o IP de salida del entorno |

RLS merece una nota técnica. Con un pool compartido, la variable de sesión debe fijarse dentro de cada
transacción con `SET LOCAL` (o `set_config(..., true)`), porque una conexión reutilizada conservaría la
identidad del médico anterior. Es la razón por la que RLS se implementa mal con frecuencia en aplicaciones
con pool.

## 8. Calidad de datos según ISO/IEC 25012

El nivel 2 mapea las características de calidad inherente (exactitud, completitud, consistencia,
credibilidad, actualidad) y dependiente del sistema (confidencialidad, trazabilidad, recuperabilidad,
disponibilidad). Desde un punto de vista de evaluación, el mapeo es una lista de mecanismos, no una
medición: la norma pide métricas (por ejemplo, proporción de registros completos o con valores en rango).
Las restricciones `CHECK` garantizan que la exactitud sintáctica sea 1 por construcción; la exactitud
semántica (que el peso registrado sea el real) no es verificable por la base.

## 9. Operación y recuperación

Respaldos automáticos de 7 días con restauración a un punto en el tiempo en un servidor nuevo. El objetivo
de punto de recuperación (RPO) es de minutos y el de tiempo de recuperación (RTO), desconocido: nunca se
ha probado una restauración. Un respaldo no probado tiene un valor esperado incierto; la práctica estándar
es un simulacro periódico con medición del tiempo hasta volver a servir. Los blobs no tienen respaldo, así
que la recuperación de un estudio borrado por error recupera sus datos y no su foto.

## 10. Agenda

| Trabajo | Resultado esperado |
|---|---|
| Simulacro de restauración | RTO medido y procedimiento escrito |
| Restricción de exclusión para citas | Invariante de no traslape, independiente de la duración |
| Validaciones de sólo anexar | Historia completa de decisiones clínicas |
| Mínimo privilegio, disparador de inmutabilidad y bitácora de lecturas | Bitácora conforme a la NOM-024 |
| RLS como segunda barrera | Aislamiento entre médicos garantizado por la base |
| Herramienta de migraciones con versión | Migraciones no aditivas y reversibles |

## 11. Preguntas de un comité de posgrado

**¿Por qué no Serializable para todo?** Porque las tres anomalías relevantes se cierran con técnicas más
baratas y sin reintentos (comparar y escribir, candado consultivo, unicidad parcial). Serializable exigiría
reintentar transacciones abortadas en el backend, y ese código no existe.

**¿La prueba de contrato garantiza equivalencia entre adaptadores?** Garantiza equivalencia en los 25
casos. No prueba concurrencia: el adaptador en memoria es de un solo hilo y no exhibe las anomalías que la
sección 2 cierra en PostgreSQL. Las propiedades de concurrencia sólo se prueban contra la base real.

**¿Por qué JSONB y no tablas normalizadas para los hallazgos?** Porque se leen siempre con su estudio,
cambian de forma con el modelo y no se consultan por separado. Si se consultaran (análisis de cohortes),
convendría proyectarlos a columnas o a una tabla.

## Lecturas de referencia

Citadas de memoria; conviene verificarlas antes de usarlas en un documento formal.

- Berenson, H., et al. (1995). A critique of ANSI SQL isolation levels. *ACM SIGMOD*.
- Kleppmann, M. (2017). *Designing data-intensive applications*. O'Reilly.
- Ports, D. R. K., y Grittner, K. (2012). Serializable snapshot isolation in PostgreSQL. *Proceedings of
  the VLDB Endowment*.
- PostgreSQL Global Development Group. *PostgreSQL 16 documentation*: capítulos de control de
  concurrencia, candados consultivos, índices parciales y seguridad por renglón.
