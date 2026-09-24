import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./auth";
import { Layout } from "./components/Layout";
import { Login } from "./pages/Login";
import { Dashboard } from "./pages/Dashboard";
import { Patients } from "./pages/Patients";
import { NewPatient } from "./pages/NewPatient";
import { Record } from "./pages/Record";
import { Study } from "./pages/Study";
import { Calendar } from "./pages/Calendar";
import { Inbox } from "./pages/Inbox";
import { Profile } from "./pages/Profile";
import { Admin } from "./pages/Admin";
import { AnnouncementPage } from "./pages/AnnouncementPage";
import type { ReactNode } from "react";

function Protected({ children, admin = false }: { children: ReactNode; admin?: boolean }) {
  const { user, loading } = useAuth();
  if (loading) return <div style={{ padding: 40 }}>Cargando…</div>;
  if (!user) return <Navigate to="/login" replace state={{ from: window.location.pathname + window.location.search }} />;
  // El administrador sólo usa su panel; los médicos no entran a él.
  if (admin && user.role !== "admin") return <Navigate to="/" replace />;
  if (!admin && user.role === "admin") return <Navigate to="/admin" replace />;
  return <Layout>{children}</Layout>;
}

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<Protected><Dashboard /></Protected>} />
      <Route path="/pacientes" element={<Protected><Patients /></Protected>} />
      <Route path="/pacientes/nuevo" element={<Protected><NewPatient /></Protected>} />
      <Route path="/pacientes/:id" element={<Protected><Record /></Protected>} />
      <Route path="/estudios/:id" element={<Protected><Study /></Protected>} />
      <Route path="/mensajes" element={<Protected><Inbox /></Protected>} />
      <Route path="/calendario" element={<Protected><Calendar /></Protected>} />
      <Route path="/perfil" element={<Protected><Profile /></Protected>} />
      <Route path="/anuncios/:id" element={<Protected><AnnouncementPage /></Protected>} />
      <Route path="/admin" element={<Protected admin><Admin /></Protected>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
