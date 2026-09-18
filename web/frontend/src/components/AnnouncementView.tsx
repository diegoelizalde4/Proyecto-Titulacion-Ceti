// Cómo se ve un anuncio del administrador: el mismo componente sirve para la
// vista previa mientras se redacta y para la página que abre el médico desde
// la campana. El texto es texto plano (nunca HTML): los saltos de línea se
// respetan y nada de lo escrito se interpreta como código.
import { Icon } from "./Icon";
import { fmtDateTime } from "../format";

export const KIND_LABEL: Record<string, string> = {
  mantenimiento: "Mantenimiento", aviso: "Aviso", promocion: "Promoción",
};
export const AUDIENCE_LABEL: Record<string, string> = {
  todos: "Médicos y pacientes", medicos: "Sólo médicos", pacientes: "Sólo pacientes",
};

export interface AnnouncementLike {
  kind: string;
  title: string;
  summary: string;
  body?: string | null;
  images: string[];
  links: Array<{ label: string; url: string }>;
  starts_at?: string | null;
  ends_at?: string | null;
  created_at?: string;
}

export function AnnouncementView({ a }: { a: AnnouncementLike }) {
  const paragraphs = (a.body ?? "").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
  return (
    <article className={`announcement announcement-${a.kind}`}>
      <div className="announcement-kind">
        <Icon name={a.kind === "mantenimiento" ? "shield" : "megaphone"} size={16} />
        {KIND_LABEL[a.kind] ?? a.kind}
        {a.created_at && <span className="muted" style={{ fontWeight: 400 }}> · {fmtDateTime(a.created_at)}</span>}
      </div>
      <h2 style={{ margin: "6px 0 4px" }}>{a.title || "Título del anuncio"}</h2>
      <p style={{ margin: 0, fontWeight: 600, color: "var(--navy)" }}>{a.summary || "Resumen que se ve en la notificación."}</p>
      {a.kind === "mantenimiento" && (a.starts_at || a.ends_at) && (
        <p className="announcement-window">
          {a.starts_at && <>Desde {fmtDateTime(a.starts_at)}</>}
          {a.starts_at && a.ends_at && " · "}
          {a.ends_at && <>hasta {fmtDateTime(a.ends_at)}</>}
        </p>
      )}
      {a.images.length > 0 && (
        <div className={`announcement-images n${Math.min(a.images.length, 4)}`}>
          {a.images.map((src, i) => <img key={i} src={src} alt="" loading="lazy" />)}
        </div>
      )}
      {paragraphs.map((p, i) => <p key={i} className="announcement-body">{p}</p>)}
      {a.links.length > 0 && (
        <div className="announcement-links">
          {a.links.map((l, i) => (
            <a key={i} className={`btn ${i === 0 ? "btn-primary" : "btn-ghost"}`} href={l.url}
              target="_blank" rel="noopener noreferrer">{l.label}</a>
          ))}
        </div>
      )}
    </article>
  );
}
