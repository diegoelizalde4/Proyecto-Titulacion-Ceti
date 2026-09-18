// Vista de recetas hacia los clientes: nombre del fármaco resuelto desde el catálogo
// (o el nombre libre de un medicamento «Otro») y nombre del médico que la emitió.
import { store } from "../store/index.js";
import { OTHER_MEDICATION_KEY, type Prescription } from "../types.js";

export async function withDetails(list: Prescription[]): Promise<Array<Prescription & {
  doctor_name: string;
  items: Array<Prescription["items"][number] & { medication_name: string; presentation: string | null }>;
}>> {
  const meds = new Map((await store.medications()).map((m) => [m.key, m]));
  const doctors = new Map<string, string>();
  for (const id of new Set(list.map((r) => r.doctor_id))) {
    doctors.set(id, (await store.findUserById(id))?.full_name ?? "");
  }
  return list
    .map((rx) => ({
      ...rx,
      doctor_name: doctors.get(rx.doctor_id) ?? "",
      items: rx.items.map((it) => {
        const med = meds.get(it.medication_key);
        const other = it.medication_key === OTHER_MEDICATION_KEY;
        return {
          ...it,
          medication_name: other ? (it.medication_name ?? "Otro medicamento") : (med?.name ?? it.medication_key),
          presentation: other ? null : (med?.presentation ?? null),
        };
      }),
    }))
    .sort((a, b) => b.created_at.localeCompare(a.created_at));
}
