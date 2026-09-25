import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { api } from "../api";
import { fmtDateTime, initials } from "../format";
import { Logo } from "./Logo";
import { Icon } from "./Icon";
import { NOTIFICATIONS_CHANGED, UrgentAlerts } from "./UrgentAlerts";

const NAV = [
  { to: "/", label: "Panel", icon: "home" },
  { to: "/pacientes", label: "Pacientes", icon: "users" },
  { to: "/pacientes/nuevo", label: "Nuevo paciente", icon: "userPlus" },
  { to: "/mensajes", label: "Mensajes", icon: "chat" },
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

  // Mensajes de pacientes sin leer (se muestra junto a «Mensajes» en el menú).
  const [unreadMsgs, setUnreadMsgs] = useState(0);
  useEffect(() => {
    if (isAdmin) return;
    const load = () => api.messageThreads()
      .then((t) => setUnreadMsgs(t.reduce((n: number, x: any) => n + (x.unread ?? 0), 0))).catch(() => {});
    load();
    const id = window.setInterval(load, 60_000);
    return () => window.clearInterval(id);
  }, [isAdmin, loc.pathname]);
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
              }}><Icon name={n.icon} />{n.label}
                {n.to === "/mensajes" && unreadMsgs > 0 && <span className="nav-badge" aria-label={`${unreadMsgs} sin leer`}>{unreadMsgs}</span>}
              </Link>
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
        {!isAdmin && <MaintenanceBanner />}
        <main style={{ padding: 28, flex: 1 }}>{children}</main>
      </div>
      {!isAdmin && <UrgentAlerts />}
    </div>
  );
}

/** Mantenimientos programados que aún no terminan (anuncios del administrador). */
function MaintenanceBanner() {
  const [list, setList] = useState<any[]>([]);
  useEffect(() => {
    const load = () => api.currentAnnouncements().then(setList).catch(() => {});
    load();
    const id = window.setInterval(load, 5 * 60_000);
    return () => window.clearInterval(id);
  }, []);
  if (list.length === 0) return null;
  const a = list[0];
  return (
    <div className="maintenance-banner" role="status">
      <Icon name="shield" size={18} />
      <span style={{ flex: 1 }}>
        <b>{a.title}.</b> {a.summary}
        {a.starts_at && <> Desde {fmtDateTime(a.starts_at)}</>}{a.ends_at && <> hasta {fmtDateTime(a.ends_at)}</>}.
      </span>
      <Link to={`/anuncios/${a.id}`}>Ver aviso</Link>
    </div>
  );
}

const NOTIF_ICON: Record<string, string> = {
  study_uploaded: "activity", study_urgent: "alert", appointment_requested: "calendar", appointment_cancelled: "calendar",
  message: "chat", patient_transferred: "transfer", patient_updated: "pencil", announcement: "megaphone",
};

/** Campana: estudios subidos, citas, mensajes, pacientes transferidos y anuncios. */
export function Notifications() {
  const [data, setData] = useState<{ unread: number; data: any[] }>({ unread: 0, data: [] });
  const [open, setOpen] = useState(false);
  const nav = useNavigate();
  const ref = useRef<HTMLDivElement>(null);

  const load = () => api.notifications().then(setData).catch(() => {});
  useEffect(() => {
    load();
    const id = window.setInterval(load, POLL_MS);
    // Con el aviso en tiempo real (UrgentAlerts) la campana se actualiza al momento.
    window.addEventListener(NOTIFICATIONS_CHANGED, load);
    return () => { window.clearInterval(id); window.removeEventListener(NOTIFICATIONS_CHANGED, load); };
  }, []);

  useEffect(() => {
    if (!open) return;
    const onClick = (e: MouseEvent) => { if (!ref.current?.contains(e.target as Node)) setOpen(false); };
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") setOpen(false); };
    document.addEventListener("mousedown", onClick);
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("mousedown", onClick); document.removeEventListener("keydown", onKey); };
  }, [open]);

  // Abrir una notificación la quita de la campana: ya cumplió su función.
  async function go(n: any) {
    setOpen(false);
    setData((d) => ({ unread: d.unread - (n.read_at ? 0 : 1), data: d.data.filter((x) => x.id !== n.id) }));
    await api.deleteNotification(n.id).catch(() => {});
    load();
    if (n.link) nav(n.link);
  }

  async function dismiss(n: any) {
    setData((d) => ({ unread: d.unread - (n.read_at ? 0 : 1), data: d.data.filter((x) => x.id !== n.id) }));
    await api.deleteNotification(n.id).catch(() => {});
    load();
  }

  async function clearAll() {
    setData({ unread: 0, data: [] });
    await api.clearNotifications().catch(() => {});
    load();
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
            {data.data.length > 0 && (
              <button className="link-btn" onClick={clearAll}>Limpiar todas</button>
            )}
          </div>
          {data.data.length === 0 ? <p className="muted small" style={{ padding: "8px 14px" }}>Sin notificaciones.</p> : (
            <ul className="notif-list">
              {data.data.map((n) => (
                <li key={n.id} className="notif-row">
                  <button className="notif-dismiss" aria-label={`Quitar: ${n.title}`} onClick={() => dismiss(n)}>×</button>
                  <button className={`notif-item${n.read_at ? "" : " unread"}`} onClick={() => go(n)}>
                    <span className="notif-icon"><Icon name={NOTIF_ICON[n.type] ?? "bell"} size={16} /></span>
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
