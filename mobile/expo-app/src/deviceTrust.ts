// Token de "dispositivo de confianza".
//
// La primera vez que el paciente entra desde un teléfono, el servidor pide el
// código de su app autenticadora y, si es correcto, entrega un token para ESTE
// teléfono. Con él, los siguientes accesos sólo piden correo y contraseña. Se
// guarda en SecureStore (Android Keystore): no sale del teléfono, no entra en las
// copias de seguridad y se borra al desinstalar la app, así que reinstalar cuenta
// como teléfono nuevo.
import * as SecureStore from "expo-secure-store";
import { Platform } from "react-native";

// SecureStore sólo admite letras, números, ".", "-" y "_" en la clave.
const keyFor = (email: string) =>
  `cd_device_${email.trim().toLowerCase().replace(/[^a-z0-9._-]/g, "_")}`;

export async function getDeviceToken(email: string): Promise<string | null> {
  if (Platform.OS === "web" || !email.trim()) return null;
  try {
    return await SecureStore.getItemAsync(keyFor(email));
  } catch {
    return null;
  }
}

export async function saveDeviceToken(email: string, token: string): Promise<void> {
  if (Platform.OS === "web") return;
  try {
    await SecureStore.setItemAsync(keyFor(email), token);
  } catch (e) {
    // Sin almacén seguro el acceso funciona igual; sólo se volverá a pedir el código.
    console.warn("[deviceTrust] No se pudo guardar el token del teléfono:", e);
  }
}

/** Nombre legible del teléfono para la bitácora del servidor ("samsung SM-M356B"). */
export function deviceName(): string {
  const c = Platform.constants as { Brand?: string; Model?: string };
  const name = c?.Model ? `${c.Brand ?? ""} ${c.Model}` : `${Platform.OS} ${Platform.Version}`;
  return name.trim().slice(0, 80);
}
