import { useEffect, useState } from "react";
import { api } from "../api";

const LABELS: Record<string, string> = {
  MI: "Infarto (MI)", HB: "Latido anormal", PMI: "Historial MI", Normal: "Normal",
};

// Las categorías agregadas por médicos se piden una sola vez por sesión.
let customLabels: Promise<Record<string, string>> | null = null;
function loadCustomLabels() {
  if (!customLabels) {
    customLabels = Promise.resolve()
      .then(() => api.categories())
      .then((list) => Object.fromEntries((list ?? []).filter((c: any) => !c.builtin).map((c: any) => [c.key, c.label])))
      .catch(() => ({}));
  }
  return customLabels;
}

export function ClassBadge({ cls }: { cls: string }) {
  const builtin = cls in LABELS;
  const [label, setLabel] = useState(LABELS[cls] ?? cls);

  useEffect(() => {
    if (builtin) return;
    let alive = true;
    loadCustomLabels().then((map) => { if (alive && map[cls]) setLabel(map[cls]); });
    return () => { alive = false; };
  }, [cls, builtin]);

  return <span className={`badge ${builtin ? `badge-${cls}` : "badge-custom"}`}>{label}</span>;
}
