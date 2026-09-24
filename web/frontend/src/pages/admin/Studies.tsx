// Estudios sin validar de todos los pacientes. El administrador revisa aquí la
// foto de un estudio reportado y quita la que no debió subirse (foto indebida,
// algo que no es un ECG, la foto equivocada o un duplicado). La foto se abre
// sólo al pedirla; los validados no aparecen porque ya no se pueden eliminar.
import { useEffect, useState } from "react";
import { api } from "../../api";
import { fmtDateTime } from "../../format";
import { useFeedback } from "../../components/Feedback";
import { ImageViewer } from "../../components/ImageViewer";
import { DeleteStudyDialog } from "../study/DeleteStudyDialog";

const STATUS: Record<string, string> = {
  procesando: "Procesando", prediagnosticado: "Por validar", no_procesado: "La IA no pudo leerlo",
};

export function Studies() {
  const [studies, setStudies] = useState<any[] | null>(null);
  const [error, setError] = useState("");
  const [viewing, setViewing] = useState<any>(null);
  const [deleting, setDeleting] = useState<any>(null);
  const { toast } = useFeedback();

  const load = () => api.admin.studies().then(setStudies).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Estudios sin validar{studies ? ` (${studies.length})` : ""}</h3>
      <p className="muted small" style={{ marginTop: -6 }}>
        Si alguien usó la cámara para algo indebido o subió una foto que no es un ECG, ábrela y elimínala. Un estudio
        que el médico ya validó forma parte del expediente y no se puede eliminar.
      </p>
      {error && <div className="alert alert-error" style={{ marginBottom: 12 }}>{error}</div>}
      {studies === null ? <p className="muted">Cargando…</p> : studies.length === 0 ? (
        <p className="muted">No hay estudios pendientes de validar.</p>
      ) : (
        <table className="table">
          <thead><tr><th>Subido</th><th>Paciente</th><th>Estado</th><th>Prediagnóstico</th><th></th></tr></thead>
          <tbody>
            {studies.map((s) => (
              <tr key={s.id}>
                <td className="muted small" style={{ whiteSpace: "nowrap" }}>{fmtDateTime(s.created_at)}</td>
                <td>{s.patient_name}<div className="muted small">{s.record_number}</div></td>
                <td>{STATUS[s.status] ?? s.status}</td>
                <td>{s.predicted_class ?? "—"}</td>
                <td style={{ textAlign: "right", whiteSpace: "nowrap" }}>
                  <button type="button" className="btn btn-ghost" style={{ padding: "4px 10px" }}
                    onClick={() => setViewing(s)}>Ver foto</button>{" "}
                  <button type="button" className="btn btn-danger" style={{ padding: "4px 10px" }}
                    onClick={() => setDeleting(s)}>Eliminar</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {viewing && (
        <ImageViewer src={viewing.image_url} title={`ECG de ${viewing.patient_name}`}
          caption={`Subido el ${fmtDateTime(viewing.created_at)}`} onClose={() => setViewing(null)} />
      )}
      {deleting && (
        <DeleteStudyDialog studyId={deleting.id} onClose={() => setDeleting(null)}
          onDeleted={() => {
            setStudies((list) => (list ?? []).filter((x) => x.id !== deleting.id));
            setDeleting(null);
            toast("Estudio eliminado.");
          }} />
      )}
    </div>
  );
}
