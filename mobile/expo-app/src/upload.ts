import * as ImagePicker from "expo-image-picker";
import { Platform } from "react-native";
import { postForm } from "./api";

/**
 * - escaner: ML Kit Document Scanner. Detecta los bordes de la hoja, la endereza y
 *   recorta sólo el electrocardiograma. Es la opción principal en Android.
 * - camara: cámara con recorte manual 4:3 (respaldo si el escáner no está disponible).
 * - galeria: una foto que el paciente ya tenía.
 */
export type FuenteImagen = "escaner" | "camara" | "galeria";

export interface EcgAsset {
  uri: string;
  name: string;
  type: string;
  file?: File; // sólo en web
}

// El recorte manual lo hace el sistema operativo. En Android la relación se fija a
// 4:3, que es la proporción de un ECG impreso de 12 derivaciones; sin ella el
// recorte sale cuadrado y corta derivaciones.
const OPCIONES: ImagePicker.ImagePickerOptions = {
  mediaTypes: ["images"],
  allowsEditing: true,
  aspect: [4, 3],
  quality: 0.9,
};

/** Pide el permiso que corresponda. Devuelve false si el usuario lo niega. */
async function permiso(fuente: "camara" | "galeria"): Promise<boolean> {
  if (Platform.OS === "web") return true;
  const r = fuente === "camara"
    ? await ImagePicker.requestCameraPermissionsAsync()
    : await ImagePicker.requestMediaLibraryPermissionsAsync();
  return r.granted;
}

/**
 * Escáner de documentos de ML Kit (Google Play services). Se carga con require
 * para que la web y las pruebas no intenten cargar el módulo nativo.
 * Devuelve null si el usuario cancela; lanza si el escáner no está disponible.
 */
async function escanear(): Promise<EcgAsset | null> {
  const scanner = require("@infinitered/react-native-mlkit-document-scanner") as
    typeof import("@infinitered/react-native-mlkit-document-scanner");
  const result = await scanner.launchDocumentScannerAsync({
    pageLimit: 1,
    galleryImportAllowed: true,
    scannerMode: scanner.ScannerModeOptions.FULL,
    resultFormats: scanner.ResultFormatOptions.JPEG,
  });
  if (result.canceled || !result.pages?.length) return null;
  return { uri: result.pages[0], name: "ecg-escaneado.jpg", type: "image/jpeg" };
}

/**
 * Obtiene la imagen del ECG desde la fuente elegida. Devuelve null si el usuario
 * cancela.
 */
export async function elegirEcg(fuente: FuenteImagen): Promise<EcgAsset | null> {
  if (fuente === "escaner") {
    if (Platform.OS === "android") {
      try {
        return await escanear();
      } catch (e) {
        // Sin Google Play services o sin el módulo nativo: cámara con recorte manual.
        console.warn("[upload] Escáner no disponible, se usa la cámara:", e);
      }
    }
    fuente = "camara";
  }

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

/** Sube al backend la imagen ya elegida (ver postForm: en el teléfono no usa fetch). */
export async function subirEcg(asset: EcgAsset): Promise<any> {
  const fd = new FormData();
  if (Platform.OS === "web" && asset.file) {
    fd.append("image", asset.file); // File del navegador
  } else {
    fd.append("image", { uri: asset.uri, name: asset.name, type: asset.type } as any);
  }
  return postForm<any>("/studies", fd);
}

/** Flujo completo: obtener la imagen y subirla. */
export async function pickAndUploadEcg(fuente: FuenteImagen = "escaner"): Promise<any> {
  const asset = await elegirEcg(fuente);
  if (!asset) return null;
  return subirEcg(asset);
}
