import { useEffect, useRef } from "react";

/**
 * Visor de imagen dentro de la misma página (en lugar de abrir otra pestaña).
 * Se cierra con el botón, con Esc o haciendo clic fuera de la imagen.
 */
export function ImageViewer({ src, title, caption, onClose }:
  { src: string; title: string; caption?: string; onClose: () => void }) {
  const closeRef = useRef(onClose);
  closeRef.current = onClose;

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") closeRef.current(); };
    window.addEventListener("keydown", onKey);
    // Evita que la página de fondo se desplace mientras el visor está abierto.
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = overflow;
    };
  }, []);

  return (
    <div className="modal-backdrop viewer-backdrop" onClick={onClose}>
      <div className="viewer" role="dialog" aria-modal="true" aria-label={title} onClick={(e) => e.stopPropagation()}>
        <div className="viewer-head">
          <b>{title}</b>
          <button type="button" className="viewer-close" onClick={onClose} aria-label="Cerrar" autoFocus>×</button>
        </div>
        <img src={src} alt={title} />
        {caption && <p className="muted small" style={{ margin: "10px 2px 0" }}>{caption}</p>}
      </div>
    </div>
  );
}
