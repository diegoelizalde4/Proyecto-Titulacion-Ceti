# Modelo de Datos (ERD) — CardioDetect

> **Congelado en Sprint 0.** Esquema relacional de referencia (PostgreSQL).
> Las migraciones de Laravel deben implementar este modelo; `schema.sql` es el reflejo SQL.

## Diagrama (entidad–relación)

```mermaid
erDiagram
    users ||--o| doctors        : "perfil 1-1"
    users ||--o| patients       : "perfil 1-1"
    doctors ||--o{ patients     : "atiende (RBAC)"
    patients ||--o{ studies     : "tiene"
    studies ||--o| predictions  : "genera"
    studies ||--o| validations  : "es validado por"
    doctors ||--o{ validations  : "realiza"
    patients ||--o{ prescriptions : "recibe"
    doctors ||--o{ prescriptions  : "emite"
    prescriptions ||--o{ prescription_items : "contiene"
    medications_catalog ||--o{ prescription_items : "referencia"
    users ||--o{ audit_log      : "actor"

    users {
        uuid id PK
        string role "patient|doctor"
        string email UK
        string password_hash
        string signature_password_hash "solo médicos (firma NOM-024)"
        timestamptz created_at
    }
    doctors {
        uuid id PK,FK
        string full_name
        string professional_license "cédula profesional"
        string specialty
    }
    patients {
        uuid id PK,FK
        uuid doctor_id FK
        string full_name
        string record_number UK "EXP-000000"
        int age
        char sex "M|F"
        jsonb background "antecedentes"
        jsonb allergies
    }
    studies {
        uuid id PK
        uuid patient_id FK
        string image_blob_url "Azure Blob"
        string status "procesando|prediagnosticado|validado|no_procesado"
        timestamptz created_at
    }
    predictions {
        uuid id PK
        uuid study_id FK,UK
        string model_version
        string predicted_class "MI|HB|PMI|Normal"
        jsonb confidence "por clase"
        jsonb anomalies "[{lead,label,bbox}]"
        timestamptz created_at
    }
    validations {
        uuid id PK
        uuid study_id FK,UK
        uuid doctor_id FK
        string action "authorize|deny|correct"
        string final_class "MI|HB|PMI|Normal"
        text note
        timestamptz validated_at
    }
    prescriptions {
        uuid id PK
        uuid patient_id FK
        uuid doctor_id FK
        uuid study_id FK "nullable"
        text general_instructions
        text diet_recommendations
        string status "draft|signed"
        timestamptz signed_at "nullable"
        timestamptz created_at
    }
    prescription_items {
        uuid id PK
        uuid prescription_id FK
        string medication_key FK "Cuadro Básico"
        string dose
        string frequency
        string route
        string duration
    }
    medications_catalog {
        string key PK "clave oficial"
        string name
        string presentation
    }
    audit_log {
        uuid id PK
        uuid actor_id FK
        string action
        string entity
        uuid entity_id
        inet ip
        jsonb metadata
        timestamptz created_at
    }
```

## Notas de diseño

- **RBAC (RNF-03):** `patients.doctor_id` vincula paciente↔médico. Un paciente solo ve lo
  suyo; un médico solo accede a pacientes con su `doctor_id`. Se aplica en *policies* de Laravel.
- **Firma electrónica (NOM-024):** `users.signature_password_hash` es una **segunda** credencial,
  distinta de la de acceso, exigida para firmar recetas. Hash con bcrypt/argon2, igual que la de login.
- **Recetas estructuradas:** los fármacos viven en `prescription_items` y **siempre** referencian
  `medications_catalog.key` (FK) → no se permite texto libre en el medicamento. Instrucciones/dieta
  sí son texto libre porque no son el fármaco.
- **Auditoría:** `audit_log` registra login, validaciones HITL, creación/firma de recetas y accesos a
  expedientes. Tabla **append-only** (sin UPDATE/DELETE desde la app).
- **Cifrado (RNF-02):** campos sensibles (datos personales, contenido de receta) cifrados a nivel de
  aplicación con clave ≥128 bits gestionada en Key Vault, además de TLS en tránsito.
- **1-1 study↔prediction y study↔validation:** un estudio tiene a lo sumo una predicción vigente y
  una validación (se versiona en `audit_log` si hay correcciones sucesivas).
- **UUID** como PK en todas las entidades de negocio para evitar enumeración.
