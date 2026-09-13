// Serialización de estudios hacia el cliente.
//
// La imagen del ECG no se expone como archivo estático: si el estudio tiene una
// imagen almacenada, se devuelve una URL con un token corto ligado a ese estudio
// (equivalente a una SAS de Blob). Así una etiqueta <img>, que no puede enviar
// la cabecera Authorization, sigue estando sujeta a control de acceso.
import { signImageToken } from "../auth/jwt.js";
import type { Study } from "../types.js";

export function serializeStudy(study: Study) {
  const { image_key, ...rest } = study;
  return {
    ...rest,
    image_url: image_key
      ? `/api/studies/${study.id}/image?t=${signImageToken(study.id)}`
      : study.image_url,
  };
}
