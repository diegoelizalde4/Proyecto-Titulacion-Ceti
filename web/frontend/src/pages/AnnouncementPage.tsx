// Anuncio del administrador abierto desde la campana.
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { AnnouncementView } from "../components/AnnouncementView";

export function AnnouncementPage() {
  const { id } = useParams();
  const [a, setA] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.announcement(id!).then(setA).catch((e) => setError(e.message ?? "No se pudo abrir el anuncio."));
  }, [id]);

  return (
    <div style={{ maxWidth: 720 }}>
      <Link to="/" className="muted">← Panel</Link>
      {error && <div className="alert alert-error" style={{ marginTop: 12 }}>{error}</div>}
      {!a && !error && <p className="muted">Cargando…</p>}
      {a && <div className="card" style={{ marginTop: 12 }}><AnnouncementView a={a} /></div>}
    </div>
  );
}
