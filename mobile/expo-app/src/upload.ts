import * as ImagePicker from "expo-image-picker";
import { Platform } from "react-native";
import { API_BASE, getToken } from "./api";

export type FuenteImagen = "camara" | "galeria";

export interface EcgAsset {
  uri: string;
  name: string;
  type: string;
  file?: File; // sólo en web
}

// El recorte lo hace el sistema operativo. En Android la relación se fija a 4:3,
// que es la proporción de un ECG impreso de 12 derivaciones; sin ella el recorte
// sale cuadrado y corta derivaciones.
//
// Esto es una ayuda manual, no el objetivo final: el plan contempla un escáner
// de documento (ML Kit) que detecte los bordes del papel y lo enderece solo.
const OPCIONES: ImagePicker.ImagePickerOptions = {
  mediaTypes: ["images"],
  allowsEditing: true,
  aspect: [4, 3],
  quality: 0.9,
};

/** Pide el permiso que corresponda. Devuelve false si el usuario lo niega. */
async function permiso(fuente: FuenteImagen): Promise<boolean> {
  if (Platform.OS === "web") return true;
  const r = fuente === "camara"
    ? await ImagePicker.requestCameraPermissionsAsync()
    : await ImagePicker.requestMediaLibraryPermissionsAsync();
  return r.granted;
}

/**
 * Abre la cámara o la galería y devuelve la imagen elegida, ya recortada por el
 * usuario. Devuelve null si cancela.
 */
export async function elegirEcg(fuente: FuenteImagen): Promise<EcgAsset | null> {
  if (!(await permiso(fuente))) {
    throw new Error(fuente === "camara"
      ? "Necesitamos permiso para usar la cámara."
      : "Necesitamos permiso para acceder a tus fotos.");
  }

  const result = fuente === "camara"
    ? await ImagePicker.launchCameraAsync(OPCIONES)
    : await ImagePicker.launchImageLibraryAsync(OPCIONES);

  if (result.canceled || !result.assets?.length) return null;
  const a: any = result.assets[0];
  return {
    uri: a.uri,
    name: a.fileName ?? "ecg.jpg",
    type: a.mimeType ?? "image/jpeg",
    file: a.file,
  };
}

/** Sube al backend la imagen ya elegida. */
export async function subirEcg(asset: EcgAsset): Promise<any> {
  const fd = new FormData();
  if (Platform.OS === "web" && asset.file) {
    fd.append("image", asset.file); // File del navegador
  } else {
    fd.append("image", { uri: asset.uri, name: asset.name, type: asset.type } as any);
  }

  const headers: Record<string, string> = {};
  const t = getToken();
  if (t) headers["Authorization"] = `Bearer ${t}`;

  const res = await fetch(`${API_BASE}/studies`, { method: "POST", headers, body: fd });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.message ?? "No se pudo subir el estudio.");
  return data;
}

/** Flujo completo: elegir y subir. */
export async function pickAndUploadEcg(fuente: FuenteImagen = "galeria"): Promise<any> {
  const asset = await elegirEcg(fuente);
  if (!asset) return null;
  return subirEcg(asset);
}
