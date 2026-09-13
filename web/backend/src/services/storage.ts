// Almacenamiento de las imágenes de ECG.
//
// La imagen clínica NO se guarda en la base de datos (binario pesado) ni se
// expone como URL pública: se guarda en un almacén de objetos y se sirve a
// través del backend, que comprueba el acceso.
//
// Hoy hay una implementación en disco (volumen local / montado en el
// contenedor). La implementación en Azure Blob Storage se añade detrás de esta
// misma interfaz cuando se configure la nube: sólo cambia la factoría.
import { randomUUID } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { config } from "../config.js";

export interface StoredImage {
  buffer: Buffer;
  contentType: string;
}

export interface ImageStorage {
  /** Guarda la imagen y devuelve la clave con la que recuperarla. */
  save(buffer: Buffer, contentType: string): Promise<string>;
  /** Recupera la imagen por su clave; undefined si no existe. */
  read(key: string): Promise<StoredImage | undefined>;
}

const EXT: Record<string, string> = {
  "image/jpeg": "jpg",
  "image/jpg": "jpg",
  "image/png": "png",
  "image/webp": "webp",
};

function extFor(contentType: string): string {
  return EXT[contentType.toLowerCase()] ?? "bin";
}

function typeFor(key: string): string {
  const ext = path.extname(key).replace(".", "").toLowerCase();
  if (ext === "png") return "image/png";
  if (ext === "webp") return "image/webp";
  return "image/jpeg";
}

/** Guarda en disco (por defecto ./data/uploads). Apto para local y para un volumen montado. */
export class LocalDiskStorage implements ImageStorage {
  constructor(private dir: string) {}

  async save(buffer: Buffer, contentType: string): Promise<string> {
    await mkdir(this.dir, { recursive: true });
    const key = `${randomUUID()}.${extFor(contentType)}`;
    await writeFile(path.join(this.dir, key), buffer);
    return key;
  }

  async read(key: string): Promise<StoredImage | undefined> {
    // Defensa contra path traversal: sólo se admite un nombre de archivo plano.
    if (key.includes("/") || key.includes("\\") || key.includes("..")) return undefined;
    try {
      const buffer = await readFile(path.join(this.dir, key));
      return { buffer, contentType: typeFor(key) };
    } catch {
      return undefined;
    }
  }
}

export const imageStorage: ImageStorage = new LocalDiskStorage(config.imageDir);
