// Alerta urgente a pantalla completa (2026-09-24).
import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi, beforeEach, describe, it, expect } from "vitest";

let emitir: (event: string, data: any) => void = () => {};
const cerrarFlujo = vi.fn();

vi.mock("../api", () => ({
  api: { alerts: vi.fn(), ackAlert: vi.fn() },
  openEvents: (fn: (event: string, data: any) => void) => { emitir = fn; return cerrarFlujo; },
}));

import { api } from "../api";
import { UrgentAlerts, NOTIFICATIONS_CHANGED } from "./UrgentAlerts";

const m = api as any;
const alerta = (id: string, nombre: string) => ({
  id, study_id: `s-${id}`, created_at: "2026-09-24T18:00:00Z", study_created_at: "2026-09-24T17:59:00Z",
  patient: { id: `p-${id}`, full_name: nombre, record_number: "EXP-0001", age: 58, sex: "M" },
  predicted_class: "MI", confidence: 0.93, reasons: ["IA: infarto (93 %)", "QTc 512 ms"],
});

function montar() {
  return render(
    <MemoryRouter initialEntries={["/"]}>
      <Routes>
        <Route path="/" element={<><p>Panel</p><UrgentAlerts /></>} />
        <Route path="/estudios/:id" element={<p>Página del estudio</p>} />
      </Routes>
    </MemoryRouter>,
  );
}

beforeEach(() => {
  vi.clearAllMocks();
  m.ackAlert.mockResolvedValue(undefined);
});

describe("Alerta urgente", () => {
  it("cubre la pantalla con el paciente y los motivos; se atienden una por una", async () => {
    m.alerts.mockResolvedValue([alerta("a1", "María López Hernández"), alerta("a2", "Juan Pérez")]);
    montar();
    const dialogo = await screen.findByRole("alertdialog");
    expect(dialogo).toHaveTextContent("Estudio de riesgo alto");
    expect(dialogo).toHaveTextContent("María López Hernández");
    expect(dialogo).toHaveTextContent("IA: infarto (93 %)");
    expect(dialogo).toHaveTextContent("QTc 512 ms");
    expect(dialogo).toHaveTextContent("1 de 2");

    // Escape no la cierra: hay que atenderla.
    await userEvent.keyboard("{Escape}");
    expect(screen.getByRole("alertdialog")).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: /Enterado/ }));
    expect(m.ackAlert).toHaveBeenCalledWith("a1");
    expect(await screen.findByText("Juan Pérez")).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Abrir estudio" }));
    expect(m.ackAlert).toHaveBeenCalledWith("a2");
    expect(await screen.findByText("Página del estudio")).toBeInTheDocument();
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
  });

  it("sin alertas no estorba", async () => {
    m.alerts.mockResolvedValue([]);
    montar();
    await waitFor(() => expect(m.alerts).toHaveBeenCalled());
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
  });

  it("aparece en cuanto llega el aviso en tiempo real, sin recargar", async () => {
    m.alerts.mockResolvedValueOnce([]);
    montar();
    await waitFor(() => expect(m.alerts).toHaveBeenCalledTimes(1));
    const campana = vi.fn();
    window.addEventListener(NOTIFICATIONS_CHANGED, campana);

    m.alerts.mockResolvedValueOnce([alerta("a3", "Rosa Díaz")]);
    act(() => emitir("alert", { id: "a3", type: "study_urgent" }));
    expect(await screen.findByRole("alertdialog")).toHaveTextContent("Rosa Díaz");
    expect(campana).toHaveBeenCalled();
    window.removeEventListener(NOTIFICATIONS_CHANGED, campana);
  });

  it("un aviso normal sólo actualiza la campana", async () => {
    m.alerts.mockResolvedValue([]);
    montar();
    await waitFor(() => expect(m.alerts).toHaveBeenCalledTimes(1));
    const campana = vi.fn();
    window.addEventListener(NOTIFICATIONS_CHANGED, campana);
    act(() => emitir("notification", { id: "n1", type: "message" }));
    expect(campana).toHaveBeenCalled();
    expect(m.alerts).toHaveBeenCalledTimes(1);
    window.removeEventListener(NOTIFICATIONS_CHANGED, campana);
  });
});
