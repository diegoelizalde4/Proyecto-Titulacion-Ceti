// Transferencia del paciente a otro médico titular.
//
// La hace el médico titular desde el expediente o el administrador desde su
// panel. El médico anterior conserva acceso compartido salvo que se pida lo
// contrario (así puede seguir consultando lo que atendió). Se avisa al nuevo
// titular en su campana y al paciente en su app.
import { store } from "../store/index.js";
import { notify, notifyPatient } from "./notify.js";
import type { Patient } from "../types.js";

export interface TransferOptions {
  keepAccess: boolean;
  /** Quién hizo el cambio, para el aviso («Dra. Ruiz», «El administrador»). */
  byName: string;
  reason?: string;
}

export async function transferPatient(p: Patient, toDoctorId: string, opts: TransferOptions) {
  const fromId = p.doctor_id;
  if (fromId === toDoctorId) return;
  const [from, to] = await Promise.all([store.findUserById(fromId), store.findUserById(toDoctorId)]);

  await store.setPrincipalDoctor(p.id, toDoctorId);
  if (!opts.keepAccess) await store.unsharePatient(p.id, fromId);

  const motivo = opts.reason ? ` Motivo: ${opts.reason}` : "";
  await notify([toDoctorId], "patient_transferred", "Nuevo paciente a tu cargo",
    `${opts.byName} te asignó como médico titular de ${p.full_name}.${motivo}`, `/pacientes/${p.id}`);
  await notifyPatient(p, "doctor_changed", "Cambio de médico titular",
    `A partir de ahora tu médico titular es ${to?.full_name ?? "otro médico"}.`
      + (opts.keepAccess && from ? ` ${from.full_name} sigue teniendo acceso a tu expediente.` : ""),
    "app:profile");
}
