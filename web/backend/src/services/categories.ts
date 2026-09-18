// Categorías de diagnóstico.
//
// El modelo de IA predice sólo 4 clases. Al corregir un prediagnóstico el médico
// puede elegir una de ellas o una categoría del catálogo compartido (por ejemplo,
// «Fibrilación auricular»). Esas categorías quedan como diagnóstico final y sirven
// de etiqueta para un reentrenamiento futuro; no cambian lo que predice el modelo.
import type { DiagnosisCategory } from "../types.js";

export const BUILTIN_CATEGORIES: DiagnosisCategory[] = [
  { key: "MI", label: "Infarto de miocardio (MI)", builtin: true },
  { key: "HB", label: "Latidos anormales (HB)", builtin: true },
  { key: "PMI", label: "Historial de infarto (PMI)", builtin: true },
  { key: "Normal", label: "Normal", builtin: true },
];

/** Clave estable a partir del nombre: «Fibrilación auricular» -> "fibrilacion-auricular". */
export function categoryKey(label: string): string {
  return label
    .normalize("NFD").replace(/[̀-ͯ]/g, "")
    .toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "")
    .slice(0, 60);
}
