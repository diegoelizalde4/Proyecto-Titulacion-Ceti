// Contrato del almacenamiento de archivos: las mismas comprobaciones sobre el disco
// local (siempre) y sobre Azure Blob Storage emulado con Azurite (si existe
// AZURITE_URL):
//
//   docker run -d --name cd-azurite -p 10000:10000 mcr.microsoft.com/azure-storage/azurite azurite-blob --blobHost 0.0.0.0 --skipApiVersionCheck
//   $env:AZURITE_URL="http://127.0.0.1:10000/devstoreaccount1"; npx vitest run tests/storage.test.ts
import { describe, it, expect, beforeAll, afterAll } from "vitest";
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { BlobServiceClient, StorageSharedKeyCredential } from "@azure/storage-blob";
import { AzureBlobStorage, LocalDiskStorage, isSafeKey, type ObjectStorage } from "../src/services/storage.js";
import { config } from "../src/config.js";

const AZURITE_URL = process.env.AZURITE_URL;
// Cuenta y clave públicas y fijas del emulador (documentadas por Microsoft).
const AZURITE_KEY = "Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==";

let dir: string;
const targets: Array<[string, () => Promise<ObjectStorage>]> = [
  ["LocalDiskStorage", async () => new LocalDiskStorage(dir)],
];
if (AZURITE_URL) {
  targets.push(["AzureBlobStorage (Azurite)", async () => {
    const service = new BlobServiceClient(AZURITE_URL, new StorageSharedKeyCredential("devstoreaccount1", AZURITE_KEY));
    for (const c of [config.ecgContainer, config.filesContainer]) await service.getContainerClient(c).createIfNotExists();
    return new AzureBlobStorage(service);
  }]);
}

beforeAll(async () => { dir = await mkdtemp(path.join(tmpdir(), "cardiodetect-storage-")); });
afterAll(async () => { await rm(dir, { recursive: true, force: true }); });

const PDF = Buffer.concat([Buffer.from("%PDF-1.4\n"), Buffer.from([0, 1, 2, 250, 251, 252, 253, 254, 255])]);

describe.each(targets)("Almacenamiento de archivos: %s", (_nombre, crear) => {
  let storage: ObjectStorage;
  beforeAll(async () => { storage = await crear(); });

  it("guarda y recupera el archivo idéntico byte a byte, con su tipo", async () => {
    const key = await storage.save("files", PDF, "application/pdf");
    expect(key).toMatch(new RegExp(`^${config.filesContainer}/adjuntos/[0-9a-f-]{36}\\.pdf$`));
    const obj = await storage.read(key);
    expect(obj?.contentType).toBe("application/pdf");
    expect(Buffer.compare(obj!.buffer, PDF)).toBe(0);
  });

  it("cada tipo de objeto va a su contenedor", async () => {
    const ecg = await storage.save("ecg", Buffer.from([0xff, 0xd8, 0xff]), "image/jpeg");
    const foto = await storage.save("avatars", Buffer.from([0x89, 0x50]), "image/png");
    expect(ecg.startsWith(`${config.ecgContainer}/`)).toBe(true);
    expect(ecg.endsWith(".jpg")).toBe(true);
    expect(foto.startsWith(`${config.filesContainer}/perfiles/`)).toBe(true);
  });

  it("después de borrar ya no se encuentra; borrar dos veces no falla", async () => {
    const key = await storage.save("files", PDF, "application/pdf");
    await storage.remove(key);
    expect(await storage.read(key)).toBeUndefined();
    await expect(storage.remove(key)).resolves.toBeUndefined();
  });

  it("una clave inexistente devuelve undefined, no un error", async () => {
    expect(await storage.read(`${config.filesContainer}/adjuntos/00000000-0000-0000-0000-000000000000.pdf`))
      .toBeUndefined();
  });

  it("rechaza claves con recorrido de rutas", async () => {
    for (const key of ["../../etc/passwd", `${config.filesContainer}/../secreto.pdf`, "..\\..\\x.pdf"]) {
      expect(isSafeKey(key)).toBe(false);
      expect(await storage.read(key)).toBeUndefined();
    }
  });
});
