import { useId, useMemo, useState } from "react";

const normalize = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

/**
 * Buscador de pacientes: filtra por nombre o número de expediente mientras se
 * escribe, sin distinguir acentos. Se maneja con flechas, Enter y Escape.
 */
export function PatientPicker({ patients, value, onChange, label = "Paciente" }:
  { patients: any[]; value: string; onChange: (id: string) => void; label?: string }) {
  const id = useId();
  const selected = patients.find((p) => p.id === value);
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);

  const matches = useMemo(() => {
    const q = normalize(query.trim());
    const list = q
      ? patients.filter((p) => normalize(p.full_name).includes(q) || normalize(p.record_number ?? "").includes(q))
      : patients;
    return list.slice(0, 50);
  }, [patients, query]);

  function choose(p: any) {
    onChange(p.id);
    setQuery("");
    setOpen(false);
  }

  return (
    <div className="combo">
      <label className="label" htmlFor={id}>{label}</label>
      <input id={id} className="input" role="combobox" aria-expanded={open} aria-controls={`${id}-list`}
        aria-autocomplete="list" autoComplete="off"
        placeholder="Busca por nombre o expediente…"
        value={open ? query : (selected?.full_name ?? query)}
        onFocus={() => { setOpen(true); setQuery(""); setActive(0); }}
        onBlur={() => window.setTimeout(() => setOpen(false), 120)}
        onChange={(e) => { setQuery(e.target.value); setOpen(true); setActive(0); if (value) onChange(""); }}
        onKeyDown={(e) => {
          if (e.key === "ArrowDown") { e.preventDefault(); setActive(Math.min(active + 1, matches.length - 1)); }
          else if (e.key === "ArrowUp") { e.preventDefault(); setActive(Math.max(active - 1, 0)); }
          else if (e.key === "Enter" && open && matches[active]) { e.preventDefault(); choose(matches[active]); }
          else if (e.key === "Escape") setOpen(false);
        }} />
      {open && (
        <ul id={`${id}-list`} className="combo-list" role="listbox">
          {matches.length === 0 && <li className="combo-option muted">Sin coincidencias</li>}
          {matches.map((p, i) => (
            <li key={p.id} role="option" aria-selected={i === active} className="combo-option"
              onMouseDown={(e) => { e.preventDefault(); choose(p); }} onMouseEnter={() => setActive(i)}>
              {p.full_name}{p.record_number && <small>{p.record_number}</small>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
