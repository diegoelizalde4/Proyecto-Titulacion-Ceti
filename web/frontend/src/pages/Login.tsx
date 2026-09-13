import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { Logo, Mascot } from "../components/Logo";

export function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      await login(email, password);
      nav("/");
    } catch (err: any) {
      setError(err.status === 401 ? "Correo o contraseña incorrectos." : "No se pudo iniciar sesión.");
    } finally { setBusy(false); }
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
        <form className="card" style={{ width: 380 }} onSubmit={submit}>
          <h2 style={{ marginTop: 0 }}>Inicia sesión</h2>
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
      </div>
    </div>
  );
}
