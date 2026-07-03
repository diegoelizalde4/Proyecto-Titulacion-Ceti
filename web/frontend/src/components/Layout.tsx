import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import type { ReactNode } from "react";

const NAV = [
  { to: "/", label: "Panel" },
  { to: "/pacientes", label: "Pacientes" },
];

export function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const loc = useLocation();
  const nav = useNavigate();

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <aside style={{ width: 224, background: "var(--navy)", color: "#fff", padding: "24px 16px", flexShrink: 0 }}>
        <div style={{ fontWeight: 800, fontSize: 18, marginBottom: 4 }}>❤ CardioDetect</div>
        <div style={{ fontSize: 12, color: "#9AA8BC", marginBottom: 28 }}>Panel clínico HITL</div>
        <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          {NAV.map((n) => {
            const active = n.to === "/" ? loc.pathname === "/" : loc.pathname.startsWith(n.to);
            return (
              <Link key={n.to} to={n.to} style={{
                color: active ? "#fff" : "#9AA8BC", padding: "10px 12px", borderRadius: 8,
                background: active ? "rgba(47,107,237,0.25)" : "transparent", fontWeight: 600, fontSize: 14,
              }}>{n.label}</Link>
            );
          })}
        </nav>
      </aside>
      <div style={{ flex: 1, display: "flex", flexDirection: "column" }}>
        <header style={{ background: "#fff", borderBottom: "1px solid #E7ECF4", padding: "14px 28px",
          display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div />
          <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
            <span className="muted" style={{ fontSize: 14 }}>{user?.full_name}</span>
            <button className="btn btn-ghost" onClick={() => { logout(); nav("/login"); }}>Salir</button>
          </div>
        </header>
        <main style={{ padding: 28, flex: 1 }}>{children}</main>
      </div>
    </div>
  );
}
