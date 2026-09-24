// Pestaña «Mensajes» del expediente: la misma conversación que en la bandeja de
// mensajes (/mensajes), dentro del expediente del paciente.
import { Link } from "react-router-dom";
import { ChatThread } from "../../components/ChatThread";

export function Messages({ patient, studyId }: { patient: any; studyId?: string | null }) {
  return (
    <div className="card" style={{ marginTop: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 12 }}>
        <h2 style={{ marginTop: 0 }}>Mensajes con {patient.full_name.split(" ")[0]}</h2>
        <Link to={`/mensajes?paciente=${patient.id}`} className="small">Abrir en la bandeja de mensajes</Link>
      </div>
      <ChatThread patient={patient} studyId={studyId} />
    </div>
  );
}
