import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuth, type LoginStep } from "../auth";
import { Logo, Mascot } from "../components/Logo";

/** "JBSWY3DPEHPK3PXP" -> "JBSW Y3DP EHPK 3PXP": más fácil de copiar a mano. */
const groupSecret = (s: string) => s.replace(/(.{4})/g, "$1 ").trim();

export function Login() {
  const { login, verifyCode, expired } = useAuth();
  const nav = useNavigate();
  // Tras una sesión vencida se regresa a la página donde estaba el médico.
  const destino = (useLocation().state as { from?: string } | null)?.from ?? "/";
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [code, setCode] = useState("");
  const [step, setStep] = useState<Exclude<LoginStep, { kind: "done" }> | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submitPassword(e: React.FormEvent) {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      const next = await login(email, password);
      if (!next || next.kind === "done") nav(destino);
      else { setCode(""); setStep(next); }
    } catch (err: any) {
      setError(err.status === 401 ? "Correo o contraseña incorrectos." : "No se pudo iniciar sesión.");
    } finally { setBusy(false); }
  }

  async function submitCode(e: React.FormEvent) {
    e.preventDefault();
    if (!step) return;
    setError(""); setBusy(true);
    try {
      await verifyCode(step.mfaToken, code);
      nav(destino);
    } catch (err: any) {
      setError(err.message || "No se pudo verificar el código.");
      setCode("");
    } finally { setBusy(false); }
  }

  function restart() {
    setStep(null); setPassword(""); setCode(""); setError("");
  }

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <div style={{ flex: 1, background: "var(--navy)", color: "#fff", padding: 56,
        display: "flex", flexDirection: "column", justifyContent: "center" }}>
        <Logo size={40} light />
        <div style={{ display: "flex", alignItems: "center", gap: 28, marginTop: 24, flexWrap: "wrap" }}>
          <div>
            <h1 style={{ color: "#fff", fontSize: 34, lineHeight: 1.2 }}>
              Panel clínico<br />para especialistas</h1>
            <p style={{ color: "#9AA8BC", maxWidth: 380 }}>
              Prediagnóstico de ECG asistido por IA bajo revisión médica (Human-in-the-Loop).</p>
          </div>
          <Mascot size={170} />
        </div>
      </div>
      <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", padding: 24 }}>
        {!step ? (
          <form className="card" style={{ width: 380 }} onSubmit={submitPassword}>
            <h2 style={{ marginTop: 0 }}>Inicia sesión</h2>
            {expired && !error && (
              <div className="alert" role="status" style={{ marginBottom: 14, background: "var(--amber-soft)", color: "#8A5A10" }}>
                Tu sesión terminó. Vuelve a entrar para seguir donde te quedaste.
              </div>
            )}
            {error && <div className="alert alert-error" role="alert" style={{ marginBottom: 14 }}>{error}</div>}
            <label className="label" htmlFor="email">Correo institucional</label>
            <input id="email" className="input" type="email" placeholder="doctor@hospital.mx"
              value={email} onChange={(e) => setEmail(e.target.value)} required
              style={{ marginBottom: 14 }} />
            <label className="label" htmlFor="password">Contraseña</label>
            <input id="password" className="input" type="password" placeholder="••••••••"
              value={password} onChange={(e) => setPassword(e.target.value)} required
              style={{ marginBottom: 20 }} />
            <button className="btn btn-primary" style={{ width: "100%" }} disabled={busy} type="submit">
              {busy ? "Ingresando…" : "Ingresar al panel"}
            </button>
          </form>
        ) : (
          <form className="card" style={{ width: 400 }} onSubmit={submitCode}>
            {step.kind === "setup" ? (
              <>
                <h2 style={{ marginTop: 0 }}>Configura la verificación en dos pasos</h2>
                <p className="muted small" style={{ marginTop: -6 }}>
                  Además de tu contraseña, el panel te pedirá un código de tu teléfono. Esto se configura una sola vez.</p>
                <ol className="small steps">
                  <li>Instala <b>Google Authenticator</b> (o Microsoft Authenticator) en tu teléfono.</li>
                  <li>En la app toca <b>+</b> y luego <b>Escanear un código QR</b>:</li>
                </ol>
                <img className="qr" src={step.qrDataUrl} alt="Código QR para la app autenticadora" width={200} height={200} />
                <p className="small muted" style={{ margin: "0 0 6px" }}>
                  ¿No puedes escanearlo? Elige «Ingresar una clave de configuración» y escribe:</p>
                <code className="secret" aria-label="Clave de configuración">{groupSecret(step.secret)}</code>
                <ol className="small steps" start={3}>
                  <li>Escribe el código de 6 dígitos que muestra la app para <b>CardioDetect</b>.</li>
                </ol>
              </>
            ) : (
              <>
                <h2 style={{ marginTop: 0 }}>Verificación en dos pasos</h2>
                <p className="muted small" style={{ marginTop: -6 }}>
                  Abre tu app autenticadora y escribe el código de 6 dígitos de <b>CardioDetect</b>.</p>
              </>
            )}
            {error && <div className="alert alert-error" role="alert" style={{ marginBottom: 14 }}>{error}</div>}
            <label className="label" htmlFor="mfa-code">Código de 6 dígitos</label>
            <input id="mfa-code" className="input code-input" inputMode="numeric" autoComplete="one-time-code"
              autoFocus maxLength={6} placeholder="000000" required style={{ marginBottom: 16 }}
              value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g, "").slice(0, 6))} />
            <button className="btn btn-primary" style={{ width: "100%" }} disabled={busy || code.length !== 6} type="submit">
              {busy ? "Verificando…" : "Verificar e ingresar"}
            </button>
            <button type="button" className="btn btn-ghost" style={{ width: "100%", marginTop: 8 }}
              disabled={busy} onClick={restart}>Volver</button>
          </form>
        )}
      </div>
    </div>
  );
}
