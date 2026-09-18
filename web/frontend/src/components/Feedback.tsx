// Confirmaciones y avisos propios de la plataforma.
//
// Sustituyen a window.confirm/alert: el cuadro del navegador no se puede
// maquetar, muestra la dirección del sitio como título y en algunos navegadores
// ofrece «impedir que esta página cree más diálogos». Aquí la pregunta lleva el
// estilo de la plataforma, el botón peligroso se ve peligroso y el resultado se
// confirma con un aviso que se cierra solo.
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";

interface ConfirmOptions {
  title: string;
  message?: ReactNode;
  confirmLabel?: string;
  cancelLabel?: string;
  /** Acción que no se deshace (cancelar, desactivar): botón en rojo. */
  danger?: boolean;
}

type ToastKind = "success" | "error" | "info";
interface Toast { id: number; kind: ToastKind; text: string }

interface FeedbackApi {
  confirm: (o: ConfirmOptions) => Promise<boolean>;
  toast: (text: string, kind?: ToastKind) => void;
}

const FeedbackContext = createContext<FeedbackApi | null>(null);

export function useFeedback(): FeedbackApi {
  const ctx = useContext(FeedbackContext);
  if (!ctx) throw new Error("useFeedback fuera de <FeedbackProvider>");
  return ctx;
}

const TOAST_MS = 4500;

export function FeedbackProvider({ children }: { children: ReactNode }) {
  const [pending, setPending] = useState<(ConfirmOptions & { resolve: (ok: boolean) => void }) | null>(null);
  const [toasts, setToasts] = useState<Toast[]>([]);
  const nextId = useRef(1);

  const confirm = useCallback((o: ConfirmOptions) =>
    new Promise<boolean>((resolve) => setPending({ ...o, resolve })), []);

  const toast = useCallback((text: string, kind: ToastKind = "success") => {
    const id = nextId.current++;
    setToasts((t) => [...t, { id, kind, text }]);
    window.setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), TOAST_MS);
  }, []);

  function close(ok: boolean) {
    pending?.resolve(ok);
    setPending(null);
  }

  return (
    <FeedbackContext.Provider value={{ confirm, toast }}>
      {children}
      {pending && <ConfirmDialog options={pending} onClose={close} />}
      <div className="toasts" role="status" aria-live="polite">
        {toasts.map((t) => (
          <div key={t.id} className={`toast toast-${t.kind}`}>
            <span aria-hidden="true">{t.kind === "error" ? "!" : t.kind === "info" ? "i" : "✓"}</span>
            <span>{t.text}</span>
            <button type="button" aria-label="Cerrar aviso"
              onClick={() => setToasts((all) => all.filter((x) => x.id !== t.id))}>×</button>
          </div>
        ))}
      </div>
    </FeedbackContext.Provider>
  );
}

function ConfirmDialog({ options, onClose }: { options: ConfirmOptions; onClose: (ok: boolean) => void }) {
  const cancelRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    // El foco empieza en «No»: Enter por inercia no debe ejecutar algo que no se deshace.
    cancelRef.current?.focus();
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(false); };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div className="modal-backdrop" onClick={() => onClose(false)}>
      <div className="card modal confirm" role="alertdialog" aria-modal="true" aria-labelledby="confirm-title"
        onClick={(e) => e.stopPropagation()}>
        <h3 id="confirm-title" style={{ marginTop: 0 }}>{options.title}</h3>
        {options.message && <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>{options.message}</div>}
        <div style={{ display: "flex", justifyContent: "flex-end", gap: 8, marginTop: 20 }}>
          <button ref={cancelRef} type="button" className="btn btn-ghost" onClick={() => onClose(false)}>
            {options.cancelLabel ?? "No, volver"}</button>
          <button type="button" className={`btn ${options.danger ? "btn-danger" : "btn-primary"}`} onClick={() => onClose(true)}>
            {options.confirmLabel ?? "Sí, continuar"}</button>
        </div>
      </div>
    </div>
  );
}
