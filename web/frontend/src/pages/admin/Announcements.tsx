// Anuncios del administrador: redactar, ver cómo quedará y publicar.
//
// Tres tipos: mantenimiento (con ventana de fechas opcional, que además se
// muestra como franja mientras no termina), aviso y promoción. El resumen es lo
// que se ve en la notificación; el mensaje extendido (texto largo, imágenes y
// enlaces) se abre al tocarla.
import { useEffect, useState, type FormEvent } from "react";
import { api } from "../../api";
import { useFeedback } from "../../components/Feedback";
import { AUDIENCE_LABEL, AnnouncementView, KIND_LABEL } from "../../components/AnnouncementView";
import { fmtDateTime } from "../../format";

const MAX_IMAGES = 4;
const MAX_LINKS = 5;

interface Draft {
  kind: "mantenimiento" | "aviso" | "promocion";
  audience: "todos" | "medicos" | "pacientes";
  title: string;
  summary: string;
  extended: boolean;
  body: string;
  images: Array<{ key: string; preview: string }>;
  links: Array<{ label: string; url: string }>;
  starts_at: string; // datetime-local
  ends_at: string;
}

const EMPTY: Draft = {
  kind: "aviso", audience: "todos", title: "", summary: "", extended: false, body: "",
  images: [], links: [], starts_at: "", ends_at: "",
};

/** datetime-local (hora del navegador) → ISO con zona. */
const toIso = (local: string) => (local ? new Date(local).toISOString() : null);

export function Announcements() {
  const [draft, setDraft] = useState<Draft>(EMPTY);
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [history, setHistory] = useState<any[]>([]);
  const { confirm, toast } = useFeedback();

  const load = () => api.admin.announcements().then(setHistory).catch(() => {});
  useEffect(() => { load(); }, []);

  const set = <K extends keyof Draft>(k: K, v: Draft[K]) => setDraft((d) => ({ ...d, [k]: v }));
  const err = (k: string) => errors[k]?.[0];

  async function addImages(files: FileList | null) {
    if (!files) return;
    setUploading(true); setError("");
    try {
      for (const file of Array.from(files).slice(0, MAX_IMAGES - draft.images.length)) {
        const { key } = await api.admin.uploadAnnouncementImage(file);
        setDraft((d) => ({ ...d, images: [...d.images, { key, preview: URL.createObjectURL(file) }] }));
      }
    } catch (e: any) { setError(e.message ?? "No se pudo subir la imagen."); }
    finally { setUploading(false); }
  }

  async function publish(e: FormEvent) {
    e.preventDefault();
    setErrors({}); setError("");
    const destinatarios = AUDIENCE_LABEL[draft.audience].toLowerCase();
    if (!(await confirm({
      title: "¿Publicar el anuncio?",
      message: <>Llegará de inmediato a <b>{destinatarios}</b> como notificación. Un anuncio publicado no se puede retirar.</>,
      confirmLabel: "Publicar",
    }))) return;
    setBusy(true);
    try {
      const body = {
        kind: draft.kind, audience: draft.audience, title: draft.title, summary: draft.summary,
        body: draft.extended ? draft.body || null : null,
        images: draft.extended ? draft.images.map((i) => i.key) : [],
        links: draft.extended ? draft.links.filter((l) => l.label || l.url) : [],
        starts_at: draft.kind === "mantenimiento" ? toIso(draft.starts_at) : null,
        ends_at: draft.kind === "mantenimiento" ? toIso(draft.ends_at) : null,
      };
      const created = await api.admin.createAnnouncement(body);
      toast(`Anuncio publicado: ${created.recipients} ${created.recipients === 1 ? "persona" : "personas"} lo recibieron.`);
      setDraft(EMPTY);
      load();
    } catch (e: any) {
      setErrors(e.errors ?? {});
      setError(e.message ?? "No se pudo publicar.");
    } finally { setBusy(false); }
  }

  const preview = {
    kind: draft.kind, title: draft.title, summary: draft.summary,
    body: draft.extended ? draft.body : null,
    images: draft.extended ? draft.images.map((i) => i.preview) : [],
    links: draft.extended ? draft.links.filter((l) => l.label && l.url) : [],
    starts_at: draft.kind === "mantenimiento" ? toIso(draft.starts_at) : null,
    ends_at: draft.kind === "mantenimiento" ? toIso(draft.ends_at) : null,
  };

  return (
    <div style={{ display: "grid", gridTemplateColumns: "minmax(0, 1.1fr) minmax(0, 1fr)", gap: 16, alignItems: "start" }}>
      <form className="card" onSubmit={publish} aria-label="Nuevo anuncio">
        <h3 style={{ marginTop: 0 }}>Nuevo anuncio</h3>
        <div className="form-grid">
          <div>
            <label className="label" htmlFor="a-kind">Tipo</label>
            <select id="a-kind" className="input" value={draft.kind} onChange={(e) => set("kind", e.target.value as Draft["kind"])}>
              {Object.entries(KIND_LABEL).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
            </select>
          </div>
          <div>
            <label className="label" htmlFor="a-audience">Para</label>
            <select id="a-audience" className="input" value={draft.audience}
              onChange={(e) => set("audience", e.target.value as Draft["audience"])}>
              {Object.entries(AUDIENCE_LABEL).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
            </select>
          </div>
        </div>

        <label className="label" htmlFor="a-title" style={{ marginTop: 14 }}>Título<span className="req"> *</span></label>
        <input id="a-title" className="input" value={draft.title} maxLength={120} required
          onChange={(e) => set("title", e.target.value)} aria-invalid={Boolean(err("title")) || undefined} />
        {err("title") && <div className="field-error">{err("title")}</div>}

        <label className="label" htmlFor="a-summary" style={{ marginTop: 14 }}>
          Resumen (lo que se ve en la notificación)<span className="req"> *</span></label>
        <textarea id="a-summary" className="input" rows={2} value={draft.summary} maxLength={200} required
          onChange={(e) => set("summary", e.target.value)} aria-invalid={Boolean(err("summary")) || undefined} />
        <div className="muted small" style={{ textAlign: "right" }}>{draft.summary.length}/200</div>
        {err("summary") && <div className="field-error">{err("summary")}</div>}

        {draft.kind === "mantenimiento" && (
          <div className="form-grid" style={{ marginTop: 8 }}>
            <div>
              <label className="label" htmlFor="a-start">Inicio de la pausa</label>
              <input id="a-start" className="input" type="datetime-local" value={draft.starts_at}
                onChange={(e) => set("starts_at", e.target.value)} />
            </div>
            <div>
              <label className="label" htmlFor="a-end">Fin de la pausa</label>
              <input id="a-end" className="input" type="datetime-local" value={draft.ends_at}
                onChange={(e) => set("ends_at", e.target.value)} />
              {err("ends_at") && <div className="field-error">{err("ends_at")}</div>}
            </div>
            <p className="muted small" style={{ gridColumn: "1 / -1", margin: 0 }}>
              Con fecha de fin, la web y la app muestran una franja de aviso hasta que termine.</p>
          </div>
        )}

        <label style={{ display: "flex", gap: 8, alignItems: "center", marginTop: 16, fontSize: 14, fontWeight: 600 }}>
          <input type="checkbox" checked={draft.extended} onChange={(e) => set("extended", e.target.checked)} />
          Mensaje extendido (texto largo, fotos y enlaces)
        </label>

        {draft.extended && (
          <div className="extended-box">
            <label className="label" htmlFor="a-body">Texto</label>
            <textarea id="a-body" className="input" rows={6} value={draft.body} maxLength={5000}
              placeholder="Deja una línea en blanco entre párrafos."
              onChange={(e) => set("body", e.target.value)} />
            {err("body") && <div className="field-error">{err("body")}</div>}

            <div className="label" style={{ marginTop: 12 }}>Fotos ({draft.images.length}/{MAX_IMAGES})</div>
            <div className="announcement-thumbs">
              {draft.images.map((img, i) => (
                <div key={img.key} className="announcement-thumb">
                  <img src={img.preview} alt={`Foto ${i + 1}`} />
                  <button type="button" aria-label={`Quitar la foto ${i + 1}`}
                    onClick={() => set("images", draft.images.filter((x) => x.key !== img.key))}>×</button>
                </div>
              ))}
              {draft.images.length < MAX_IMAGES && (
                <label className="announcement-add">
                  <input type="file" accept="image/jpeg,image/png,image/webp" multiple hidden
                    onChange={(e) => { void addImages(e.target.files); e.target.value = ""; }} />
                  {uploading ? "Subiendo…" : "+ Agregar foto"}
                </label>
              )}
            </div>
            <p className="muted small" style={{ margin: "4px 0 0" }}>JPG, PNG o WebP de hasta 5 MB.</p>

            <div className="label" style={{ marginTop: 12 }}>Enlaces ({draft.links.length}/{MAX_LINKS})</div>
            {draft.links.map((l, i) => (
              <div key={i} style={{ display: "grid", gridTemplateColumns: "1fr 1.6fr auto", gap: 8, marginBottom: 8 }}>
                <input className="input" placeholder="Texto del botón" aria-label={`Texto del enlace ${i + 1}`}
                  value={l.label} maxLength={60}
                  onChange={(e) => set("links", draft.links.map((x, j) => j === i ? { ...x, label: e.target.value } : x))} />
                <input className="input" placeholder="https://…" aria-label={`Dirección del enlace ${i + 1}`}
                  value={l.url} type="url"
                  onChange={(e) => set("links", draft.links.map((x, j) => j === i ? { ...x, url: e.target.value } : x))} />
                <button type="button" className="btn btn-ghost" aria-label={`Quitar el enlace ${i + 1}`}
                  onClick={() => set("links", draft.links.filter((_, j) => j !== i))}>×</button>
              </div>
            ))}
            {Object.keys(errors).some((k) => k.startsWith("links")) && (
              <div className="field-error">Revisa los enlaces: deben empezar con http:// o https://.</div>)}
            {draft.links.length < MAX_LINKS && (
              <button type="button" className="btn btn-ghost" onClick={() => set("links", [...draft.links, { label: "", url: "" }])}>
                + Agregar enlace</button>
            )}
          </div>
        )}

        {error && <div className="alert alert-error" style={{ marginTop: 12 }}>{error}</div>}
        <div style={{ display: "flex", gap: 8, marginTop: 16 }}>
          <button className="btn btn-primary" disabled={busy || uploading}>{busy ? "Publicando…" : "Publicar"}</button>
          <button type="button" className="btn btn-ghost" onClick={() => { setDraft(EMPTY); setErrors({}); setError(""); }}>
            Limpiar</button>
        </div>
      </form>

      <div>
        <div className="card">
          <div className="muted small" style={{ marginBottom: 8 }}>Vista previa</div>
          <AnnouncementView a={preview} />
        </div>

        <div className="card" style={{ marginTop: 16 }}>
          <h3 style={{ marginTop: 0 }}>Publicados</h3>
          {history.length === 0 ? <p className="muted">Todavía no hay anuncios.</p> : (
            <ul className="announcement-history">
              {history.map((a) => (
                <li key={a.id}>
                  <div><b>{a.title}</b> <span className="chip chip-muted">{KIND_LABEL[a.kind]}</span></div>
                  <div className="muted small">
                    {fmtDateTime(a.created_at)} · {AUDIENCE_LABEL[a.audience]} · {a.recipients} destinatarios
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
