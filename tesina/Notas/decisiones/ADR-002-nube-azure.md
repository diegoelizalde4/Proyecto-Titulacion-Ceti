---
tipo: ADR
id: ADR-002
titulo: Microsoft Azure como nube
estado: aceptada
fecha: 2026-06-22
decididores: Diego Baca, Diego Elizalde
---

# ADR-002 — Microsoft Azure como nube

## Contexto
El sistema necesita alojar 4 componentes heterogéneos (IA Python, backend PHP, BD, almacenamiento de
imágenes) con presupuesto académico acotado y requisitos de seguridad/cumplimiento.

## Opciones consideradas
1. **Azure** — Container Apps con scale-to-zero, App Service, PostgreSQL Flexible, Blob, Key Vault.
2. **AWS / GCP** — equivalentes, pero menor familiaridad del equipo.

## Decisión
Adoptar **Azure** con: App Service (Laravel), Container Apps (IA, scale-to-zero), PostgreSQL
Flexible Server, Blob Storage, Key Vault y Container Registry.

## Consecuencias
- ✅ Scale-to-zero del microservicio de IA controla el costo (riesgo R-03).
- ✅ Key Vault centraliza secretos; encaja con los requisitos de seguridad.
- ⚠️ Acoplamiento a servicios específicos de Azure; mitigable con contenedores e IaC.

## Enlaces
- Componente: [[componente-infraestructura]] · Capítulo: [[08-Despliegue]] · Riesgo: R-03
