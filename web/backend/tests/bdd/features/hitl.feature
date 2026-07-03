# language: es
Característica: Flujo clínico Human-in-the-Loop (HITL)
  Como médico especialista
  Quiero revisar el prediagnóstico de la IA y decidir sobre él
  Para emitir un diagnóstico responsable y trazable

  Antecedentes:
    Dado que inicio sesión como el médico especial
    Y tengo un paciente asignado

  Escenario: La IA prediagnostica y el médico autoriza
    Cuando subo una imagen de ECG del paciente
    Entonces el estudio queda "prediagnosticado" con una clase predicha
    Cuando autorizo el prediagnóstico
    Entonces el estudio queda "validado"
    Y la clase final coincide con la predicha por la IA

  Escenario: El médico corrige el prediagnóstico
    Cuando subo una imagen de ECG del paciente
    Y corrijo el prediagnóstico a "Normal"
    Entonces el estudio queda "validado"
    Y la clase final es "Normal"

  Escenario: Emitir y firmar una receta (NOM-024)
    Cuando creo una receta con un medicamento del catálogo
    Entonces la receta queda en estado "draft"
    Cuando firmo la receta con mi contraseña de firma
    Entonces la receta queda en estado "signed"
