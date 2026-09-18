import { useEffect, useRef } from "react";

/**
 * Amplía la zona de un hallazgo sobre la foto original. La ventana se abre con una
 * animación que parte del tamaño del recuadro y crece hasta la vista ampliada.
 * Flechas izquierda y derecha pasan al hallazgo anterior o siguiente; Esc cierra.
 */
export function AnomalyZoom({ src, imageSize, anomaly, index, total, onNavigate, onClose }: {
  src: string;
  imageSize: { w: number; h: number };
  anomaly: any;
  index: number;
  total: number;
  onNavigate: (i: number) => void;
  onClose: () => void;
}) {
  const closeRef = useRef(onClose);
  closeRef.current = onClose;
  const navRef = useRef({ index, total, onNavigate });
  navRef.current = { index, total, onNavigate };

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const n = navRef.current;
      if (e.key === "Escape") closeRef.current();
      else if (e.key === "ArrowRight" && n.total > 1) n.onNavigate((n.index + 1) % n.total);
      else if (e.key === "ArrowLeft" && n.total > 1) n.onNavigate((n.index - 1 + n.total) % n.total);
    };
    window.addEventListener("keydown", onKey);
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { window.removeEventListener("keydown", onKey); document.body.style.overflow = overflow; };
  }, []);

  // Margen del 12 % alrededor del recuadro para ver el contexto del trazo.
  const [bx, by, bw, bh] = anomaly.bbox;
  const mx = bw * 0.12, my = bh * 0.12;
  const x = Math.max(0, bx - mx), y = Math.max(0, by - my);
  const w = Math.min(imageSize.w - x, bw + 2 * mx), h = Math.min(imageSize.h - y, bh + 2 * my);

  const crop = {
    backgroundImage: `url("${src}")`,
    backgroundSize: `${(imageSize.w / w) * 100}% ${(imageSize.h / h) * 100}%`,
    backgroundPosition: `${imageSize.w === w ? 0 : (x / (imageSize.w - w)) * 100}% ${imageSize.h === h ? 0 : (y / (imageSize.h - h)) * 100}%`,
    aspectRatio: `${w} / ${h}`,
  };
  // Recuadro del hallazgo dentro de la zona ampliada.
  const box = {
    left: `${((bx - x) / w) * 100}%`, top: `${((by - y) / h) * 100}%`,
    width: `${(bw / w) * 100}%`, height: `${(bh / h) * 100}%`,
  };

  return (
    <div className="modal-backdrop viewer-backdrop zoom-backdrop" onClick={onClose}>
      <div className="viewer zoom-viewer" role="dialog" aria-modal="true"
        aria-label={`Zona ampliada: derivación ${anomaly.lead}, ${anomaly.label}`} onClick={(e) => e.stopPropagation()}>
        <div className="viewer-head">
          <div>
            <b>Derivación {anomaly.lead} · {anomaly.label}</b>
            <div className="muted small">
              |z| = {Math.abs(anomaly.z ?? 0).toFixed(1)}
              {anomaly.value != null && <> · valor {anomaly.value} mV ({anomaly.direction}) frente a {anomaly.normal_mean} ± {anomaly.normal_std} mV</>}
            </div>
          </div>
          <button type="button" className="viewer-close" onClick={onClose} aria-label="Cerrar" autoFocus>×</button>
        </div>
        <div key={index} className="zoom-crop" style={crop}>
          <span className="zoom-box" style={box} />
        </div>
        {total > 1 && (
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 10 }}>
            <button className="btn btn-ghost" onClick={() => onNavigate((index - 1 + total) % total)}>← Anterior</button>
            <span className="muted small">Hallazgo {index + 1} de {total}</span>
            <button className="btn btn-ghost" onClick={() => onNavigate((index + 1) % total)}>Siguiente →</button>
          </div>
        )}
      </div>
    </div>
  );
}
