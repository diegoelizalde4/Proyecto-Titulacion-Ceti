import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";
import { fmtDateTime, initials } from "../format";
import { Logo } from "./Logo";
import { Icon } from "./Icon";

const NAV = [
  { to: "/", label: "Panel", icon: "home" },
  { to: "/pacientes", label: "Pacientes", icon: "users" },
  { to: "/pacientes/nuevo", label: "Nuevo paciente", icon: "userPlus" },
  { to: "/calendario", label: "Calendario", icon: "calendar" },
  { to: "/perfil", label: "Mi perfil", icon: "user" },
];
const ADMIN_NAV = [{ to: "/admin", label: "Administración", icon: "shield" }];

const NEW_PATIENT = "/pacientes/nuevo";
const POLL_MS = 30_000;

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
  const isAdmin = user?.role === "admin";

  // La foto y el nombre del encabezado se refrescan cuando se edita "Mi perfil".
  useEffect(() => {
    if (isAdmin) return;
    const load = () => api.doctorProfile().then(setProfile).catch(() => {});
    load();
    window.addEventListener("profile-updated", load);
    return () => window.removeEventListener("profile-updated", load);
  }, [isAdmin]);

  const name = profile?.full_name ?? user?.full_name ?? "";
  const items = isAdmin ? ADMIN_NAV : NAV;

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <aside style={{ width: 232, background: "var(--navy)", color: "#fff", padding: "22px 14px", flexShrink: 0 }}>
        <div style={{ padding: "0 6px" }}><Logo size={30} light /></div>
        <div style={{ fontSize: 12, color: "#9AA8BC", margin: "6px 6px 26px" }}>
          {isAdmin ? "Administración" : "Panel clínico HITL"}
        </div>
        <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          {items.map((n) => {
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
          {!isAdmin && <Notifications />}
          <Link to={isAdmin ? "/admin" : "/perfil"} style={{ display: "flex", alignItems: "center", gap: 10, color: "var(--navy)" }}>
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

/** Campana con los estudios subidos y las citas pedidas desde la app. */
export function Notifications() {
  const [data, setData] = useState<{ unread: number; data: any[] }>({ unread: 0, data: [] });
  const [open, setOpen] = useState(false);
  const nav = useNavigate();
  const ref = useRef<HTMLDivElement>(null);

  const load = () => api.notifications().then(setData).catch(() => {});
  useEffect(() => {
    load();
    const id = window.setInterval(load, POLL_MS);
    return () => window.clearInterval(id);
  }, []);

  useEffect(() => {
    if (!open) return;
    const onClick = (e: MouseEvent) => { if (!ref.current?.contains(e.target as Node)) setOpen(false); };
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") setOpen(false); };
    document.addEventListener("mousedown", onClick);
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("mousedown", onClick); document.removeEventListener("keydown", onKey); };
  }, [open]);

  async function go(n: any) {
    setOpen(false);
    if (!n.read_at) { await api.readNotification(n.id).catch(() => {}); load(); }
    if (n.link) nav(n.link);
  }

  return (
    <div ref={ref} style={{ position: "relative" }}>
      <button className="bell" aria-label={`Notificaciones${data.unread ? `: ${data.unread} sin leer` : ""}`}
        aria-expanded={open} onClick={() => setOpen(!open)}>
        <Icon name="bell" size={20} />
        {data.unread > 0 && <span className="bell-count">{data.unread > 9 ? "9+" : data.unread}</span>}
      </button>
      {open && (
        <div className="notif-panel" role="dialog" aria-label="Notificaciones">
          <div className="notif-head">
            <b>Notificaciones</b>
            {data.unread > 0 && (
              <button className="link-btn" onClick={async () => { await api.readAllNotifications(); load(); }}>
                Marcar todas como leídas</button>
            )}
          </div>
          {data.data.length === 0 ? <p className="muted small" style={{ padding: "8px 14px" }}>Sin notificaciones.</p> : (
            <ul className="notif-list">
              {data.data.map((n) => (
                <li key={n.id}>
                  <button className={`notif-item${n.read_at ? "" : " unread"}`} onClick={() => go(n)}>
                    <span className="notif-icon"><Icon name={n.type === "study_uploaded" ? "activity" : "calendar"} size={16} /></span>
                    <span style={{ flex: 1, minWidth: 0 }}>
                      <b>{n.title}</b>
                      <span className="notif-body">{n.body}</span>
                      <span className="muted" style={{ fontSize: 11 }}>{fmtDateTime(n.created_at)}</span>
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
