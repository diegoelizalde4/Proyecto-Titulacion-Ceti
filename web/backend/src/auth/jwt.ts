import jwt from "jsonwebtoken";
import { config } from "../config.js";
import type { User } from "../types.js";

export interface TokenPayload {
  sub: string;
  role: string;
  type: "access" | "refresh";
}

export function signAccess(user: User): string {
  return jwt.sign({ sub: user.id, role: user.role, type: "access" },
    config.jwtSecret, { expiresIn: config.accessTtlSec });
}

export function signRefresh(user: User): string {
  return jwt.sign({ sub: user.id, role: user.role, type: "refresh" },
    config.jwtSecret, { expiresIn: config.refreshTtlSec });
}

export function verify(token: string): TokenPayload {
  return jwt.verify(token, config.jwtSecret) as TokenPayload;
}
