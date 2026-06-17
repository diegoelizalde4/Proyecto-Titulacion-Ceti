# Backend — CardioDetect (Laravel + PostgreSQL)

API REST central que orquesta clientes (web/móvil), base de datos y microservicio de IA.
**Responsable:** Diego Baca. **Estado:** 🔴 por iniciar (scaffold pendiente, Sprint 0).

## Contratos a respetar
- API: [`../docs/api/openapi.yaml`](../docs/api/openapi.yaml)
- Servicio de IA: [`../docs/api/ia-service.md`](../docs/api/ia-service.md)
- Datos: [`../docs/db/ERD.md`](../docs/db/ERD.md) · [`../docs/db/schema.sql`](../docs/db/schema.sql)

## Stack
- Laravel (PHP) · PostgreSQL · JWT + RBAC · Azure Blob (imágenes) · Key Vault (secretos).

## Scaffold inicial (pendiente)
```bash
composer create-project laravel/laravel .
# auth JWT, paquete de RBAC/policies, conexión pgsql
php artisan migrate   # implementar docs/db/ERD.md
```

## Responsabilidades clave
- Auth (login/refresh/logout) + RBAC paciente/médico (RNF-03).
- Subida de estudios a Blob + orquestación con el microservicio de IA + persistencia de predicción.
- Flujo HITL (validate) y bitácora de auditoría.
- Motor de recetas NOM-024 (estructuradas + firma con segunda contraseña).
- Cifrado ≥128 bits de datos sensibles (RNF-02), HTTPS, rate limiting, OWASP.

> El cuerpo del proyecto Laravel se genera en el scaffold; este README marca el componente
> y sus contratos para no bloquear al resto del equipo.
