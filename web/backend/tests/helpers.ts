import request from "supertest";
import { createApp } from "../src/app.js";
import { config } from "../src/config.js";

export const app = createApp();

export async function login(email = config.specialUser.email, password = config.specialUser.password) {
  const res = await request(app).post("/api/auth/login").send({ email, password });
  return res;
}

export async function authToken(): Promise<string> {
  const res = await login();
  return res.body.access_token as string;
}
