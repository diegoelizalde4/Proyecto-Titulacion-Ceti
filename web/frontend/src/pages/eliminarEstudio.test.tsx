// Ronda del 2026-09-23: eliminar un ECG que no debió subirse, desde la pantalla
// del estudio (médico) y desde la pestaña «Estudios» del administrador.
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi, beforeEach, describe, it, expect } from "vitest";
import { Providers } from "../test/providers";

vi.mock("../api", () => ({
  api: {
    study: vi.fn(), validate: vi.fn(), categories: vi.fn(), deleteStudy: vi.fn(),
    admin: { studies: vi.fn() },
  },
}));

import { api } from "../api";
import { Study } from "./Study";
import { Studies } from "./admin/Studies";

const m = api as any;

const STUDY = {
  id: "s1", patient_id: "p1", image_url: "/ecg.jpg", status: "no_procesado", created_at: "2026-09-23T10:00:00Z",
  prediction: null, validation: null,
};

const renderStudy = () => render(
  <MemoryRouter initialEntries={["/estudios/s1"]}>
    <Routes>
      <Route path="/estudios/:id" element={<Study />} />
      <Route path="/pacientes/:id" element={<h1>Expediente</h1>} />
    </Routes>
  </MemoryRouter>, { wrapper: Providers });

beforeEach(() => {
  vi.clearAllMocks();
  m.categories.mockResolvedValue([]);
});

describe("Eliminar un estudio desde su pantalla", () => {
  it("pide el motivo, elimina y regresa al expediente", async () => {
    m.study.mockResolvedValue(STUDY);
    m.deleteStudy.mockResolvedValue(undefined);
    renderStudy();

    await userEvent.click(await screen.findByRole("button", { name: "Eliminar estudio" }));
    const dialogo = screen.getByRole("alertdialog", { name: "¿Eliminar este estudio?" });
    const confirmar = within(dialogo).getByRole("button", { name: "Eliminar estudio" });
    expect(confirmar).toBeDisabled(); // sin motivo no se puede

    await userEvent.click(within(dialogo).getByRole("radio", { name: /Foto indebida/ }));
    await userEvent.click(confirmar);
    expect(m.deleteStudy).toHaveBeenCalledWith("s1", "foto_indebida");
    expect(await screen.findByRole("heading", { name: "Expediente" })).toBeInTheDocument();
    expect(screen.getByText("Estudio eliminado.")).toBeInTheDocument();
  });

  it("«No, volver» cierra sin eliminar", async () => {
    m.study.mockResolvedValue(STUDY);
    renderStudy();
    await userEvent.click(await screen.findByRole("button", { name: "Eliminar estudio" }));
    await userEvent.click(screen.getByRole("button", { name: "No, volver" }));
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
    expect(m.deleteStudy).not.toHaveBeenCalled();
  });

  it("si el servidor lo rechaza, lo explica dentro del diálogo", async () => {
    m.study.mockResolvedValue(STUDY);
    m.deleteStudy.mockRejectedValue(new Error("El estudio ya está validado y forma parte del expediente; no se puede eliminar."));
    renderStudy();
    await userEvent.click(await screen.findByRole("button", { name: "Eliminar estudio" }));
    await userEvent.click(screen.getByRole("radio", { name: /Duplicado/ }));
    await userEvent.click(within(screen.getByRole("alertdialog")).getByRole("button", { name: "Eliminar estudio" }));
    expect(await screen.findByText(/ya está validado/)).toBeInTheDocument();
  });

  it("un estudio validado no ofrece eliminarlo", async () => {
    m.study.mockResolvedValue({ ...STUDY, status: "validado",
      prediction: { model_version: "1.1.0", predicted_class: "MI", confidence: { MI: 0.9 }, anomalies: [], visuals: {} },
      validation: { action: "authorize", final_class: "MI" } });
    renderStudy();
    expect(await screen.findByText(/Estudio validado/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Eliminar estudio" })).not.toBeInTheDocument();
  });
});

describe("Pestaña «Estudios» del administrador", () => {
  it("lista los sin validar y quita de la lista el que elimina", async () => {
    m.admin.studies.mockResolvedValue([
      { id: "s1", patient_name: "María López", record_number: "EXP-0001", status: "prediagnosticado",
        predicted_class: "HB", image_url: "/a.jpg", created_at: "2026-09-23T10:00:00Z" },
      { id: "s2", patient_name: "Juan Pérez", record_number: "EXP-0002", status: "no_procesado",
        predicted_class: null, image_url: "/b.jpg", created_at: "2026-09-22T10:00:00Z" },
    ]);
    m.deleteStudy.mockResolvedValue(undefined);
    render(<Studies />, { wrapper: Providers });

    expect(await screen.findByText("Estudios sin validar (2)")).toBeInTheDocument();
    expect(screen.getByText("La IA no pudo leerlo")).toBeInTheDocument();
    const fila = screen.getByText("Juan Pérez").closest("tr")!;
    await userEvent.click(within(fila).getByRole("button", { name: "Eliminar" }));
    await userEvent.click(screen.getByRole("radio", { name: /No es un electrocardiograma/ }));
    await userEvent.click(within(screen.getByRole("alertdialog")).getByRole("button", { name: "Eliminar estudio" }));

    expect(m.deleteStudy).toHaveBeenCalledWith("s2", "no_es_ecg");
    expect(await screen.findByText("Estudios sin validar (1)")).toBeInTheDocument();
    expect(screen.queryByText("Juan Pérez")).not.toBeInTheDocument();
  });
});
