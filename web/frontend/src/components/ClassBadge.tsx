const LABELS: Record<string, string> = {
  MI: "Infarto (MI)", HB: "Latido anormal", PMI: "Historial MI", Normal: "Normal",
};

export function ClassBadge({ cls }: { cls: string }) {
  return <span className={`badge badge-${cls}`}>{LABELS[cls] ?? cls}</span>;
}
