import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api, getToken, setToken } from "./api";

interface User { id: string; role: string; full_name: string; email: string; }

/** Lo que falta tras escribir la contraseña. */
export type LoginStep =
  | { kind: "done" }
  | { kind: "code"; mfaToken: string }
  | { kind: "setup"; mfaToken: string; secret: string; qrDataUrl: string; otpauthUrl: string };

interface AuthCtx {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<LoginStep>;
  verifyCode: (mfaToken: string, code: string) => Promise<void>;
  logout: () => void;
}

const Ctx = createContext<AuthCtx>(null as any);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!getToken()) { setLoading(false); return; }
    api.me().then(setUser).catch(() => setToken(null)).finally(() => setLoading(false));
  }, []);

  function startSession(res: any) {
    setToken(res.access_token);
    setUser(res.user);
  }

  async function login(email: string, password: string): Promise<LoginStep> {
    const res = await api.login(email, password);
    if (res.mfa_required) return { kind: "code", mfaToken: res.mfa_token };
    if (res.mfa_setup_required) {
      return {
        kind: "setup", mfaToken: res.mfa_token, secret: res.secret,
        qrDataUrl: res.qr_data_url, otpauthUrl: res.otpauth_url,
      };
    }
    startSession(res);
    return { kind: "done" };
  }

  async function verifyCode(mfaToken: string, code: string) {
    startSession(await api.verifyMfa(mfaToken, code));
  }

  function logout() { setToken(null); setUser(null); }

  return <Ctx.Provider value={{ user, loading, login, verifyCode, logout }}>{children}</Ctx.Provider>;
}
