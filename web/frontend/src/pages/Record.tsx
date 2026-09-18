import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";
import { useFeedback } from "../components/Feedback";
import { Icon } from "../components/Icon";
import { PatientData } from "./record/PatientData";
import { TransferPatient } from "./record/TransferPatient";
import { Expediente } from "./record/Expediente";
import { Prescriptions } from "./record/Prescriptions";
import { Messages } from "./record/Messages";

const TABS = [
  { key: "expediente", label: "Expediente" },
  { key: "datos", label: "Datos del paciente" },
  { key: "recetas", label: "Recetas" },
  { key: "mensajes", label: "Mensajes" },
];

export function Record() {
  const { id } = useParams();
  const nav = useNavigate();
  const [params, setParams] = useSearchParams();
  const [rec, setRec] = useState<any>(null);
  const [loadError, setLoadError] = useState("");
  const [uploadError, setUploadError] = useState("");
  const [uploading, setUploading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);
  const [transferring, setTransferring] = useState(false);
  const { user } = useAuth();
  const { toast } = useFeedback();

  const tab = TABS.some((t) => t.key === params.get("tab")) ? params.get("tab")! : "expediente";

  const load = () => api.patient(id!).then(setRec).catch(() => setLoadError("No se pudo cargar el expediente."));
  useEffect(() => { load(); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [id]);

  async function upload(file: File) {
    setUploading(true); setUploadError("");
    try {
      const study = await api.createStudy(id!, file);
      nav(`/estudios/${study.id}`);
    } catch (e: any) {
      setUploadError(e.message ?? "No se pudo procesar el estudio.");
    } finally { setUploading(false); }
  }

  if (loadError) return <div className="alert alert-error">{loadError}</div>;
  if (!rec) return <p className="muted">Cargando…</p>;

  const principal = rec.doctors?.find((d: any) => d.is_principal);
  const isPrincipal = principal?.doctor_id === user?.id;

  return (
    <div>
      <Link to="/pacientes" className="muted">← Pacientes</Link>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", gap: 16, marginTop: 8 }}>
        <div>
          <h1 style={{ margin: 0 }}>{rec.full_name}</h1>
          <div className="muted">
            {rec.record_number} · {rec.age} años · {rec.sex === "F" ? "Femenino" : "Masculino"}
          </div>
          {principal && (
            <div className="muted small" style={{ marginTop: 4 }}>
              Médico titular: <b style={{ color: "var(--navy)" }}>{isPrincipal ? "tú" : principal.full_name}</b>
              {!isPrincipal && " · tienes acceso compartido"}
            </div>
          )}
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          {isPrincipal && (
            <button className="btn btn-ghost" style={{ display: "flex", alignItems: "center", gap: 6 }}
              onClick={() => setTransferring(true)}><Icon name="transfer" size={16} />Transferir paciente</button>
          )}
          <button className="btn btn-primary" disabled={uploading} onClick={() => fileRef.current?.click()}>
            {uploading ? "Analizando con IA…" : "Subir ECG"}
          </button>
          <input ref={fileRef} type="file" accept="image/jpeg,image/png,image/webp" hidden
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (file) upload(file);
            }} />
        </div>
      </div>
      {uploadError && <div className="alert alert-error" style={{ marginTop: 12 }}>{uploadError}</div>}

      <div className="tabs" role="tablist">
        {TABS.map((t) => (
          <button key={t.key} role="tab" aria-selected={tab === t.key}
            className={`tab${tab === t.key ? " active" : ""}`}
            onClick={() => setParams({ tab: t.key })}>{t.label}</button>
        ))}
      </div>

      {tab === "expediente" && <Expediente patient={rec} />}
      {tab === "datos" && <PatientData patient={rec} onSaved={(p) => setRec({ ...rec, ...p })} />}
      {tab === "recetas" && <Prescriptions patient={rec} studyId={params.get("study")} />}
      {tab === "mensajes" && <Messages patient={rec} studyId={params.get("study")} />}

      {transferring && (
        <TransferPatient patient={rec} onClose={() => setTransferring(false)}
          onDone={({ toName, keepAccess }) => {
            setTransferring(false);
            toast(`${rec.full_name} ahora está a cargo de ${toName}. Se avisó al médico y al paciente.`);
            if (keepAccess) load(); else nav("/pacientes");
          }} />
      )}
    </div>
  );
}
