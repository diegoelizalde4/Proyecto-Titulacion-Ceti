import { useEffect, useState, type ReactNode } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";
import { initials } from "../format";
import { Logo } from "./Logo";
import { Icon } from "./Icon";

const NAV = [
  { to: "/", label: "Panel", icon: "home" },
  { to: "/pacientes", label: "Pacientes", icon: "users" },
  { to: "/pacientes/nuevo", label: "Nuevo paciente", icon: "userPlus" },
  { to: "/calendario", label: "Calendario", icon: "calendar" },
  { to: "/perfil", label: "Mi perfil", icon: "user" },
];

const NEW_PATIENT = "/pacientes/nuevo";

function isActive(to: string, path: string) {
  if (to === "/") return path === "/";
  // "Pacientes" abarca los expedientes, pero no la página de alta.
  if (to === "/pacientes") return path.startsWith(to) && path !== NEW_PATIENT;
  return path.startsWith(to);
}

export function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const loc = useLocation();
  const nav = useNavigate();
  const [profile, setProfile] = useState<any>(null);

  // La foto y el nombre del encabezado se refrescan cuando se edita "Mi perfil".
  useEffect(() => {
    const load = () => api.doctorProfile().then(setProfile).catch(() => {});
    load();
    window.addEventListener("profile-updated", load);
    return () => window.removeEventListener("profile-updated", load);
  }, []);

  const name = profile?.full_name ?? user?.full_name ?? "";

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <aside style={{ width: 232, background: "var(--navy)", color: "#fff", padding: "22px 14px", flexShrink: 0 }}>
        <div style={{ padding: "0 6px" }}><Logo size={30} light /></div>
        <div style={{ fontSize: 12, color: "#9AA8BC", margin: "6px 6px 26px" }}>Panel clínico HITL</div>
        <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          {NAV.map((n) => {
            const active = isActive(n.to, loc.pathname);
            return (
              <Link key={n.to} to={n.to} style={{
                display: "flex", alignItems: "center", gap: 10,
                color: active ? "#fff" : "#9AA8BC", padding: "10px 12px", borderRadius: 8,
                background: active ? "rgba(47,107,237,0.25)" : "transparent", fontWeight: 600, fontSize: 14,
              }}><Icon name={n.icon} />{n.label}</Link>
            );
          })}
        </nav>
      </aside>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
        <header style={{ background: "#fff", borderBottom: "1px solid #E7ECF4", padding: "12px 28px",
          display: "flex", justifyContent: "flex-end", alignItems: "center", gap: 14 }}>
          <Link to="/perfil" style={{ display: "flex", alignItems: "center", gap: 10, color: "var(--navy)" }}>
            {profile?.photo_url
              ? <img className="avatar" src={profile.photo_url} alt="" />
              : <span className="avatar">{initials(name)}</span>}
            <span style={{ fontSize: 14, fontWeight: 600 }}>{name}</span>
          </Link>
          <button className="btn btn-ghost" style={{ display: "flex", alignItems: "center", gap: 6 }}
            onClick={() => { logout(); nav("/login"); }}><Icon name="logout" size={16} />Salir</button>
        </header>
        <main style={{ padding: 28, flex: 1 }}>{children}</main>
      </div>
    </div>
  );
}
