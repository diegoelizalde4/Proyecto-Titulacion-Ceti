import * as ImagePicker from "expo-image-picker";
import { Platform } from "react-native";
import { API_BASE, getToken } from "./api";

// Selecciona una imagen y la sube a POST /studies. Compatible con web y native.
export async function pickAndUploadEcg(): Promise<any> {
  const result = await ImagePicker.launchImageLibraryAsync({
    mediaTypes: ["images"], quality: 0.9,
  });
  if (result.canceled || !result.assets?.length) return null;
  const asset: any = result.assets[0];

  const fd = new FormData();
  if (Platform.OS === "web" && asset.file) {
    fd.append("image", asset.file); // File del navegador
  } else {
    fd.append("image", {
      uri: asset.uri,
      name: asset.fileName ?? "ecg.jpg",
      type: asset.mimeType ?? "image/jpeg",
    } as any);
  }

  const headers: Record<string, string> = {};
  const t = getToken();
  if (t) headers["Authorization"] = `Bearer ${t}`;
  const res = await fetch(`${API_BASE}/studies`, { method: "POST", headers, body: fd });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.message ?? "No se pudo subir el estudio.");
  return data;
}
