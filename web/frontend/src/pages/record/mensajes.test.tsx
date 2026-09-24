// Hilo de mensajes con el paciente (pestaña del expediente).
//
// Lo que importa: que se distinga quién escribió cada mensaje, que abrir el hilo
// lo marque como leído —si no, la campana no se apaga nunca—, que la referencia
// al estudio viaje con el mensaje y que el aviso de que esto no sustituye a la
// receta esté a la vista del médico.
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { vi, beforeEach, describe, it, expect } from "vitest";

vi.mock("../../api", () => ({
  api: { messages: vi.fn(), sendMessage: vi.fn(), readMessages: vi.fn(), prescriptions: vi.fn() },
}));

import { api } from "../../api";
import { Messages } from "./Messages";

const m = api as any;

const PACIENTE = {
  id: "p1", full_name: "María López Hernández",
  studies: [{ id: "s1", created_at: "2026-09-14T15:00:00Z" }],
};

const HILO = [
  { id: "m1", sender_role: "patient", sender_name: "María López Hernández", body: "¿Qué significa mi resultado?",
    created_at: "2026-09-18T10:00:00Z", read_at: null,
    anchor: { kind: "study", id: "s1", label: "ECG del 14 de septiembre" } },
  { id: "m2", sender_role: "doctor", sender_name: "Dr. Diego Elizalde", body: "Lo vemos en tu cita del jueves.",
    created_at: "2026-09-18T11:00:00Z", read_at: "2026-09-18T11:30:00Z", anchor: null },
];

beforeEach(() => {
  vi.clearAllMocks();
  m.prescriptions.mockResolvedValue([{ id: "r1", created_at: "2026-09-12T15:00:00Z" }]);
  m.readMessages.mockResolvedValue({ read: 1 });
});

describe("Mensajes con el paciente", () => {
  it("pinta el hilo con autor, referencia y acuse de lectura", async () => {
    m.messages.mockResolvedValue({ unread: 1, data: HILO });
    render(<MemoryRouter><Messages patient={PACIENTE} /></MemoryRouter>);

    const hilo = await screen.findByTestId("hilo");
    expect(within(hilo).getByText("¿Qué significa mi resultado?")).toBeTruthy();
    expect(within(hilo).getByText(/📎 ECG del 14 de septiembre/)).toBeTruthy();
    expect(hilo.textContent).toContain("Dr. Diego Elizalde");
    expect(hilo.textContent).toContain("Leído");
  });

  it("abrir el hilo marca como leídos los mensajes del paciente", async () => {
    m.messages.mockResolvedValue({ unread: 1, data: HILO });
    render(<MemoryRouter><Messages patient={PACIENTE} /></MemoryRouter>);
    await waitFor(() => expect(m.readMessages).toHaveBeenCalledWith("p1"));
  });

  it("sin mensajes nuevos no llama a marcar leído", async () => {
    m.messages.mockResolvedValue({ unread: 0, data: HILO });
    render(<MemoryRouter><Messages patient={PACIENTE} /></MemoryRouter>);
    await screen.findByText("Lo vemos en tu cita del jueves.");
    expect(m.readMessages).not.toHaveBeenCalled();
  });

  it("advierte que el mensaje no sustituye a la receta", async () => {
    m.messages.mockResolvedValue({ unread: 0, data: [] });
    render(<MemoryRouter><Messages patient={PACIENTE} /></MemoryRouter>);
    expect(await screen.findByText(/no sustituye a la receta/i)).toBeTruthy();
  });

  it("envía con el estudio anclado y limpia el formulario", async () => {
    m.messages.mockResolvedValue({ unread: 0, data: [] });
    m.sendMessage.mockResolvedValue({ id: "m3" });
    render(<MemoryRouter><Messages patient={PACIENTE} /></MemoryRouter>);

    const caja = await screen.findByLabelText("Mensaje");
    await userEvent.selectOptions(screen.getByLabelText(/Anclar el mensaje/), `study:s1`);
    await userEvent.type(caja, "Tu ECG salió con un dato que quiero explicarte.");
    await userEvent.click(screen.getByRole("button", { name: "Enviar" }));

    await waitFor(() => expect(m.sendMessage).toHaveBeenCalledWith("p1", {
      body: "Tu ECG salió con un dato que quiero explicarte.", study_id: "s1",
    }));
    expect((caja as HTMLTextAreaElement).value).toBe("");
  });

  it("llegando desde «Explicar al paciente», el estudio ya viene seleccionado", async () => {
    m.messages.mockResolvedValue({ unread: 0, data: [] });
    render(<MemoryRouter><Messages patient={PACIENTE} studyId="s1" /></MemoryRouter>);
    const select = await screen.findByLabelText(/Anclar el mensaje/);
    expect((select as HTMLSelectElement).value).toBe("study:s1");
  });

  it("con el mensaje vacío el botón de enviar está deshabilitado", async () => {
    m.messages.mockResolvedValue({ unread: 0, data: [] });
    render(<MemoryRouter><Messages patient={PACIENTE} /></MemoryRouter>);
    expect((await screen.findByRole("button", { name: "Enviar" })).hasAttribute("disabled")).toBe(true);
  });

  it("si la carga falla lo dice", async () => {
    m.messages.mockRejectedValue(new Error("sin red"));
    render(<MemoryRouter><Messages patient={PACIENTE} /></MemoryRouter>);
    expect(await screen.findByText("No se pudo cargar la conversación.")).toBeTruthy();
  });
});
