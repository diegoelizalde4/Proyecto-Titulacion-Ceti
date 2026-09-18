// Ventana de derivaciones: marcar el sitio del hallazgo y acomodar a mano la
// cuadrícula para que la IA vuelva a analizar (opcional).
import { fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi, beforeEach, describe, it, expect } from "vitest";
import { Providers } from "../../test/providers";
import { apply, gridMaps } from "../../lib/homography";

vi.mock("../../api", () => ({
  api: { study: vi.fn(), validate: vi.fn(), categories: vi.fn(), reanalyzeStudy: vi.fn() },
}));

import { api } from "../../api";
import { Study } from "../Study";
import { LeadsDialog, leadPolygon } from "./LeadsDialog";

const m = api as any;
const LAYOUT = { quad: [[100, 200], [1900, 210], [1910, 1300], [90, 1290]], rows: [0.27, 0.51, 0.76], cols: [0.27, 0.5, 0.74] };
const STUDY = {
  id: "s1", patient_id: "p1", image_url: "/ecg.jpg", status: "prediagnosticado", created_at: "2026-09-18T10:00:00Z",
  prediction: { model_version: "1.1.0", predicted_class: "PMI", confidence: { PMI: 0.7, HB: 0.2, MI: 0.05, Normal: 0.05 },
    anomalies: [], quality: { is_ecg: true, grid: "estimada" }, layout: LAYOUT, visuals: {} },
};

/** jsdom no carga imágenes: se dispara el load con el tamaño de la foto. */
function cargarFoto(w = 2000, h = 1450) {
  const imgs = screen.getAllByAltText("Electrocardiograma");
  const img = imgs[imgs.length - 1] as HTMLImageElement;
  Object.defineProperty(img, "naturalWidth", { value: w, configurable: true });
  Object.defineProperty(img, "naturalHeight", { value: h, configurable: true });
  fireEvent.load(img);
}

beforeEach(() => { vi.clearAllMocks(); m.categories.mockResolvedValue([]); });

describe("Homografía de la cuadrícula", () => {
  it("las esquinas del recuadro unitario caen en las de la foto y vuelven", () => {
    const { toPhoto, toGrid } = gridMaps(LAYOUT.quad as any);
    LAYOUT.quad.forEach((q, i) => {
      const [x, y] = apply(toPhoto, ([[0, 0], [1, 0], [1, 1], [0, 1]] as any)[i]);
      expect(x).toBeCloseTo(q[0], 6); expect(y).toBeCloseTo(q[1], 6);
    });
    const [u, v] = apply(toGrid, apply(toPhoto, [0.3, 0.6]));
    expect(u).toBeCloseTo(0.3, 6); expect(v).toBeCloseTo(0.6, 6);
  });

  it("la tira de ritmo ocupa todo el ancho bajo la tercera fila", () => {
    const [a, b] = leadPolygon(LAYOUT as any, "Ritmo");
    const [tl] = leadPolygon(LAYOUT as any, "III");
    // Empieza sobre el borde izquierdo, que va de x=100 (arriba) a x=90 (abajo).
    expect(a[0]).toBeGreaterThan(90); expect(a[0]).toBeLessThan(100);
    expect(b[0]).toBeGreaterThan(1850); // y llega a la derecha
    expect(a[1]).toBeGreaterThan(tl[1]);
  });
});

describe("Acomodar las derivaciones (opcional)", () => {
  it("el botón es opcional y la IA sólo se llama al pedirlo", async () => {
    m.study.mockResolvedValue(STUDY);
    render(<MemoryRouter initialEntries={["/estudios/s1"]}><Routes><Route path="/estudios/:id" element={<Study />} /></Routes></MemoryRouter>,
      { wrapper: Providers });
    await userEvent.click(await screen.findByRole("button", { name: /Ajustar derivaciones a mano/ }));
    expect(screen.getByRole("dialog", { name: "Acomodar las 12 derivaciones" })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(m.reanalyzeStudy).not.toHaveBeenCalled();
  });

  it("con el teclado mueve una línea y reanaliza con esa distribución", async () => {
    m.reanalyzeStudy.mockResolvedValue({ ...STUDY, prediction: { ...STUDY.prediction, quality: { grid: "manual" } } });
    const onReanalyzed = vi.fn();
    const onClose = vi.fn();
    render(<LeadsDialog study={STUDY} mode="ajustar" onClose={onClose} onReanalyzed={onReanalyzed} />);
    cargarFoto();
    const linea = screen.getByRole("slider", { name: "Límite derecho de la columna 1" });
    fireEvent.keyDown(linea, { key: "ArrowLeft", shiftKey: true }); // 2 % a la izquierda
    const esquina = screen.getByRole("slider", { name: "Esquina superior izquierda de la cuadrícula" });
    fireEvent.keyDown(esquina, { key: "ArrowDown" }); // 0.5 % del alto hacia abajo
    await userEvent.click(screen.getByRole("button", { name: "Volver a analizar con esta distribución" }));

    const [id, layout] = m.reanalyzeStudy.mock.calls[0];
    expect(id).toBe("s1");
    expect(layout.cols[0]).toBeCloseTo(0.25, 4);
    expect(layout.cols.slice(1)).toEqual([0.5, 0.74]);
    expect(layout.quad[0]).toEqual([100, 207.3]);
    expect(onReanalyzed).toHaveBeenCalled();
    expect(onClose).toHaveBeenCalled();
  });

  it("no deja encimar dos líneas", async () => {
    render(<LeadsDialog study={STUDY} mode="ajustar" onClose={vi.fn()} onReanalyzed={vi.fn()} />);
    cargarFoto();
    const linea = screen.getByRole("slider", { name: "Límite derecho de la columna 2" });
    for (let i = 0; i < 30; i++) fireEvent.keyDown(linea, { key: "ArrowLeft", shiftKey: true });
    expect(Number(linea.getAttribute("aria-valuenow"))).toBe(33); // 0.27 + 0.06 de separación mínima
  });

  it("si la IA rechaza la distribución lo explica y no cierra", async () => {
    m.reanalyzeStudy.mockRejectedValue(new Error("La distribucion manual no es valida."));
    const onClose = vi.fn();
    render(<LeadsDialog study={STUDY} mode="ajustar" onClose={onClose} onReanalyzed={vi.fn()} />);
    cargarFoto();
    await userEvent.click(screen.getByRole("button", { name: "Volver a analizar con esta distribución" }));
    expect(await screen.findByText("La distribucion manual no es valida.")).toBeInTheDocument();
    expect(onClose).not.toHaveBeenCalled();
  });
});

describe("Marcar dónde se vio el hallazgo", () => {
  it("se marca en los recuadros de la foto o en la lista, y desde ahí se puede acomodar y volver", async () => {
    const onConfirmLeads = vi.fn();
    m.reanalyzeStudy.mockResolvedValue(STUDY);
    render(<LeadsDialog study={STUDY} mode="marcar" onClose={vi.fn()} onReanalyzed={vi.fn()} onConfirmLeads={onConfirmLeads} />);
    cargarFoto();
    const dialogo = screen.getByRole("dialog");
    // En la foto (recuadro) y en la lista (botón) es la misma selección.
    const recuadros = within(dialogo).getAllByRole("button", { name: "Derivación V1" });
    await userEvent.click(recuadros[0]);
    expect(within(dialogo).getByRole("button", { name: "V1" })).toHaveAttribute("aria-pressed", "true");

    // La cuadrícula estaba mal: se acomoda, se reanaliza y se regresa a marcar.
    await userEvent.click(within(dialogo).getByRole("button", { name: /Acomodarlos a mano/ }));
    await userEvent.click(screen.getByRole("button", { name: "Volver a analizar con esta distribución" }));
    expect(await screen.findByRole("dialog", { name: /En qué derivación viste el hallazgo/ })).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Corregir con V1" }));
    expect(onConfirmLeads).toHaveBeenCalledWith(["V1"]);
  });
});
