// Abre la app de reloj del teléfono para crear una alarma del medicamento.
//
// En Android se usa el intent AlarmClock.ACTION_SET_ALARM: el reloj se abre con la
// etiqueta ya escrita y el paciente elige la hora. Requiere el permiso
// com.android.alarm.permission.SET_ALARM (app.json). iOS no permite que una app
// cree alarmas en el reloj: se abre la app Reloj si el sistema lo permite.
import { Linking, Platform } from "react-native";

const ACTION_SET_ALARM = "android.intent.action.SET_ALARM";
const EXTRA_MESSAGE = "android.intent.extra.alarm.MESSAGE";
const EXTRA_SKIP_UI = "android.intent.extra.alarm.SKIP_UI";

/** Texto de la alarma: «Tomar Losartán 50 mg». El reloj de Android corta etiquetas largas. */
export function alarmLabel(item: { medication_name?: string; medication_key?: string; dose?: string }): string {
  const name = item.medication_name ?? item.medication_key ?? "medicamento";
  return `Tomar ${name}${item.dose ? ` ${item.dose}` : ""}`.slice(0, 60);
}

export type AlarmResult = "opened" | "unsupported";

/**
 * Abre el panel de la app en los ajustes del teléfono (permisos). Es lo que
 * hace falta cuando el reloj no abre: el paciente activa ahí el permiso y
 * vuelve. false si ni siquiera los ajustes se pudieron abrir.
 */
export async function openAppSettings(): Promise<boolean> {
  try {
    await Linking.openSettings();
    return true;
  } catch {
    return false;
  }
}

export async function openMedicationAlarm(label: string): Promise<AlarmResult> {
  try {
    if (Platform.OS === "android") {
      await Linking.sendIntent(ACTION_SET_ALARM, [
        { key: EXTRA_MESSAGE, value: label },
        { key: EXTRA_SKIP_UI, value: false },
      ]);
      return "opened";
    }
    if (Platform.OS === "ios" && (await Linking.canOpenURL("clock-alarm://"))) {
      await Linking.openURL("clock-alarm://");
      return "opened";
    }
  } catch {
    // Sin app de reloj compatible: se avisa al paciente.
  }
  return "unsupported";
}
