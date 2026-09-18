// Almacenamiento de archivos: imágenes de ECG, adjuntos del expediente y fotos
// de perfil.
//
// Los binarios NO se guardan en la base de datos ni se exponen como URL pública:
// se guardan en un almacén de objetos y se sirven a través del backend, que
// comprueba el acceso con un enlace firmado.
//
// - En Azure (AZURE_STORAGE_ACCOUNT definido) se usa Blob Storage con la
//   identidad administrada del contenedor, sin claves.
// - En local y en pruebas, disco (IMAGE_DIR).
//
// El tipo de objeto decide el contenedor, y con él la retención: las fotos de
// ECG van a `ecg`, donde una regla de ciclo de vida las borra a los 90 días;
// adjuntos y fotos de perfil van a `expedientes`, que no caduca.
import { randomUUID } from "node:crypto";
import { mkdir, readFile, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { BlobServiceClient } from "@azure/storage-blob";
import { DefaultAzureCredential } from "@azure/identity";
import { config } from "../config.js";

export interface StoredObject {
  buffer: Buffer;
  contentType: string;
}

export type Bucket = "ecg" | "files" | "avatars" | "announcements";

export interface ObjectStorage {
  /** Guarda el objeto y devuelve la clave con la que recuperarlo. */
  save(bucket: Bucket, buffer: Buffer, contentType: string): Promise<string>;
  /** Recupera el objeto por su clave; undefined si no existe (o ya caducó). */
  read(key: string): Promise<StoredObject | undefined>;
  /** Borra el objeto si existe. */
  remove(key: string): Promise<void>;
}

const EXT: Record<string, string> = {
  "image/jpeg": "jpg",
  "image/jpg": "jpg",
  "image/png": "png",
  "image/webp": "webp",
  "application/pdf": "pdf",
};

const TYPE_BY_EXT: Record<string, string> = {
  jpg: "image/jpeg",
  png: "image/png",
  webp: "image/webp",
  pdf: "application/pdf",
};

const FOLDER: Record<Bucket, string> = { ecg: "", files: "adjuntos/", avatars: "perfiles/", announcements: "anuncios/" };

function containerFor(bucket: Bucket): string {
  return bucket === "ecg" ? config.ecgContainer : config.filesContainer;
}

/** Clave nueva: "<contenedor>/[carpeta/]<uuid>.<ext>". */
export function newKey(bucket: Bucket, contentType: string): string {
  const ext = EXT[contentType.toLowerCase()] ?? "bin";
  return `${containerFor(bucket)}/${FOLDER[bucket]}${randomUUID()}.${ext}`;
}

// Sólo se aceptan claves con la forma que genera newKey (defensa contra path
// traversal). Las del almacén en disco anterior eran "<uuid>.<ext>" a secas y se
// siguen admitiendo.
const KEY_RE = /^(?:[a-z0-9-]{3,63}\/(?:[a-z]+\/)?)?[0-9a-f-]{36}\.[a-z0-9]{2,5}$/;

export const isSafeKey = (key: string): boolean => KEY_RE.test(key);

export function contentTypeOf(key: string): string {
  return TYPE_BY_EXT[path.extname(key).slice(1).toLowerCase()] ?? "application/octet-stream";
}

/** Guarda en disco (por defecto ./data/uploads). Apto para local y para un volumen montado. */
export class LocalDiskStorage implements ObjectStorage {
  constructor(private dir: string) {}

  private fullPath(key: string): string {
    return path.join(this.dir, ...key.split("/"));
  }

  async save(bucket: Bucket, buffer: Buffer, contentType: string): Promise<string> {
    const key = newKey(bucket, contentType);
    const file = this.fullPath(key);
    await mkdir(path.dirname(file), { recursive: true });
    await writeFile(file, buffer);
    return key;
  }

  async read(key: string): Promise<StoredObject | undefined> {
    if (!isSafeKey(key)) return undefined;
    try {
      const buffer = await readFile(this.fullPath(key));
      return { buffer, contentType: contentTypeOf(key) };
    } catch {
      return undefined;
    }
  }

  async remove(key: string): Promise<void> {
    if (isSafeKey(key)) await rm(this.fullPath(key), { force: true });
  }
}

/** Azure Blob Storage autenticado con la identidad administrada (sin claves). */
export class AzureBlobStorage implements ObjectStorage {
  private service: BlobServiceClient;

  /** Con el nombre de la cuenta usa la identidad administrada; las pruebas pasan un cliente de Azurite. */
  constructor(account: string | BlobServiceClient) {
    this.service = typeof account === "string"
      ? new BlobServiceClient(`https://${account}.blob.core.windows.net`, new DefaultAzureCredential())
      : account;
  }

  private blob(key: string) {
    const [container, ...name] = key.split("/");
    return this.service.getContainerClient(container).getBlockBlobClient(name.join("/"));
  }

  async save(bucket: Bucket, buffer: Buffer, contentType: string): Promise<string> {
    const key = newKey(bucket, contentType);
    await this.blob(key).uploadData(buffer, { blobHTTPHeaders: { blobContentType: contentType } });
    return key;
  }

  async read(key: string): Promise<StoredObject | undefined> {
    if (!isSafeKey(key) || !key.includes("/")) return undefined;
    try {
      const buffer = await this.blob(key).downloadToBuffer();
      return { buffer, contentType: contentTypeOf(key) };
    } catch (e) {
      if ((e as { statusCode?: number }).statusCode === 404) return undefined;
      throw e;
    }
  }

  async remove(key: string): Promise<void> {
    if (isSafeKey(key) && key.includes("/")) await this.blob(key).deleteIfExists();
  }
}

export const storage: ObjectStorage = config.azureStorageAccount
  ? new AzureBlobStorage(config.azureStorageAccount)
  : new LocalDiskStorage(config.imageDir);
