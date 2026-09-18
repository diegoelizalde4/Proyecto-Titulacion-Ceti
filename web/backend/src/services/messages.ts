// Hilo de mensajes de un paciente, listo para pintar.
//
// El almacén guarda ids; la pantalla necesita nombres y a qué se refiere cada
// anclaje ("ECG del 14 de septiembre", "Receta del 2 de agosto"). Resolverlo
// aquí evita que la web y la app repitan la misma traducción, y que la app
// móvil tenga que pedir el estudio entero sólo para poner un título.
import { store } from "../store/index.js";
import type { Message } from "../types.js";

export interface MessageView extends Message {
  sender_name: string;
  /** Texto del estudio o la receta a la que se ancló el mensaje, si sigue existiendo. */
  anchor: { kind: "study" | "prescription"; id: string; label: string } | null;
}

const FECHA = new Intl.DateTimeFormat("es-MX", { day: "numeric", month: "long" });
const fecha = (iso: string) => FECHA.format(new Date(iso));

export async function threadView(patientId: string): Promise<MessageView[]> {
  const messages = await store.messagesOf(patientId);
  if (messages.length === 0) return [];

  const nombres = new Map<string, string>();
  for (const id of new Set(messages.map((m) => m.sender_id))) {
    const u = await store.findUserById(id);
    nombres.set(id, u?.full_name ?? "Usuario dado de baja");
  }

  const estudios = new Map((await store.studiesOf(patientId)).map((s) => [s.id, s]));
  const recetas = new Map((await store.prescriptionsOf(patientId)).map((r) => [r.id, r]));

  return messages.map((m) => {
    let anchor: MessageView["anchor"] = null;
    if (m.study_id && estudios.has(m.study_id)) {
      anchor = { kind: "study", id: m.study_id, label: `ECG del ${fecha(estudios.get(m.study_id)!.created_at)}` };
    } else if (m.prescription_id && recetas.has(m.prescription_id)) {
      anchor = { kind: "prescription", id: m.prescription_id, label: `Receta del ${fecha(recetas.get(m.prescription_id)!.created_at)}` };
    }
    return { ...m, sender_name: nombres.get(m.sender_id)!, anchor };
  });
}

/** Mensajes que el lector aún no ha visto (los escritos por la otra parte). */
export const unreadFor = (thread: Message[], readerRole: Message["sender_role"]) =>
  thread.filter((m) => m.sender_role !== readerRole && !m.read_at).length;
