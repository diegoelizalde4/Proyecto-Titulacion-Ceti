// HU-07: el servidor no anuncia su tecnología. La prueba de humo lo comprueba en
// Azure; ésta lo fija en el código para que no regrese.
import { describe, it, expect } from "vitest";
import request from "supertest";
import { app } from "./helpers.js";

describe("encabezados de seguridad", () => {
  it("no envía X-Powered-By", async () => {
    const res = await request(app).get("/health");
    expect(res.status).toBe(200);
    expect(res.headers["x-powered-by"]).toBeUndefined();
  });
});
