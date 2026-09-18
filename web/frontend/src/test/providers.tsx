// Proveedores con que se monta una página en las pruebas: sesión de un médico
// y los diálogos/avisos propios de la plataforma.
import type { ReactNode } from "react";
import { AuthContext } from "../auth";
import { FeedbackProvider } from "../components/Feedback";

export const TEST_DOCTOR = { id: "d1", role: "doctor", full_name: "Dr. Diego Elizalde", email: "diego@cardiodetect.local" };

export function Providers({ children, user = TEST_DOCTOR }: { children: ReactNode; user?: typeof TEST_DOCTOR }) {
  const auth = { user, loading: false, login: async () => ({ kind: "done" as const }), verifyCode: async () => {},
    logout: () => {}, expired: false };
  return (
    <AuthContext.Provider value={auth}>
      <FeedbackProvider>{children}</FeedbackProvider>
    </AuthContext.Provider>
  );
}
