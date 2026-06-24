---
tipo: capitulo
capitulo: 6
subcapitulo: c
titulo: Desarrollo — Web (médico) y Móvil (paciente)
estado: 🔴 pendiente
actualizado: 2026-06-22
---

# Capítulo 6c — Desarrollo: Web y Móvil

> Las dos interfaces de usuario. La web aloja el flujo HITL crítico; la móvil es la puerta de
> entrada del paciente. Fuente: [WS-4 y WS-5 del Plan](../../docs/PLAN_DESARROLLO.md).

## 6c.1 Plataforma web para médicos (React)
![[componente-web]]

### Arquitectura del frontend
<!-- Vite + React + router + estado + cliente de API tipado + design tokens. -->

### Flujo HITL (corazón del sistema)
<!-- Estudio + IA: visor de ECG con anomalías resaltadas, confianza por clase,
     autorizar/denegar/corregir. Manejo de estados normal/carga/error/vacío. -->

### Motor de recetas y firma (NOM-024)
<!-- Modal de firma electrónica simple. -->

## 6c.2 Aplicación móvil para pacientes (Kotlin)
![[componente-movil]]

### Arquitectura
<!-- Jetpack Compose + tokens compartidos + reutilización del cliente de API de la web. -->

### Captura y subida de ECG
<!-- Cámara/galería, JPG/PNG. Lista de estudios y estados. Recetas y dietas. -->

## 6c.3 Reutilización entre web y móvil
<!-- Design tokens + cliente de API. Mitigación del cuello de botella (Roman, 2 frontends). -->

## Referencias cruzadas
- Plan: [WS-4 / WS-5](../../docs/PLAN_DESARROLLO.md) · Diseños: `web/` y `mobile/`
- Concepto: [[hitl]]
