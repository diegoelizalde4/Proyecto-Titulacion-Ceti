// Ronda del 2026-09-23: panel centrado en la cola de riesgo (sin estadísticas),
// bandeja de mensajes estilo mensajería y lista de pacientes con acciones.
import { render, screen, within, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes, useLocation } from "react-router-dom";
import { vi, beforeEach, describe, it, expect } from "vitest";
import { Providers } from "../test/providers";

vi.mock("../api", () => ({
  api: {
    dashboardOverview: vi.fn(), messageThreads: vi.fn(), patient: vi.fn(), messages: vi.fn(),
    readMessages: vi.fn(), sendMessage: vi.fn(), prescriptions: vi.fn(), patients: vi.fn(), createStudy: vi.fn(),
  },
}));

import { api } from "../api";
import { Dashboard, ago } from "./Dashboard";
import { Inbox } from "./Inbox";
import { Patients } from "./Patients";

const m = api as any;
const hace = (min: number) => new Date(Date.now() - min * 60000).toISOString();

beforeEach(() => {
  vi.clearAllMocks();
  m.prescriptions.mockResolvedValue([]);
  m.readMessages.mockResolvedValue({ read: 1 });
});

function Where() {
  const loc = useLocation();
  return <div data-testid="where">{loc.pathname + loc.search}</div>;
}

describe("Panel del médico", () => {
  const OVERVIEW = {
    counts: { patients: 3, pending: 2, high_risk: 1, unreadable_photos: 1, unread_messages: 2, appointments_today: 1, drafts: 0 },
    queue: [
      { study_id: "s1", patient_id: "p1", full_name: "María López", record_number: "EXP-1", age: 63, sex: "F",
        created_at: hace(90), status: "prediagnosticado", risk: "alta", reasons: ["IA: infarto (92 %)", "QTc 510 ms"],
        predicted_class: "MI", confidence: 0.92 },
      { study_id: "s2", patient_id: "p2", full_name: "Juan Pérez", record_number: "EXP-2", age: 50, sex: "M",
        created_at: hace(30), status: "no_procesado", risk: "media", reasons: ["La IA no leyó la foto: pedir otra"],
        predicted_class: null, confidence: null },
    ],
    today: [{ id: "a1", patient_id: "p3", patient_name: "Ana Ruiz", starts_at: "2026-09-23T16:00:00Z",
      ends_at: "2026-09-23T16:30:00Z", reason: "Control", created_by: "patient" }],
    messages: [{ patient_id: "p1", full_name: "María López", unread: 2, body: "¿Ya vio mi ECG?", created_at: hace(10) }],
    drafts: [],
  };

  it("pone la cola de riesgo primero, con el motivo y los botones para atender", async () => {
    m.dashboardOverview.mockResolvedValue(OVERVIEW);
    render(<MemoryRouter><Dashboard /></MemoryRouter>, { wrapper: Providers });

    const cola = await screen.findByRole("region", { name: "Cola de riesgo" });
    const filas = await within(cola).findAllByRole("listitem");
    expect(within(filas[0]).getByText("María López")).toBeInTheDocument();
    expect(within(filas[0]).getByText("QTc 510 ms")).toBeInTheDocument();
    expect(within(filas[0]).getByRole("link", { name: "Revisar" })).toHaveAttribute("href", "/estudios/s1");
    expect(within(filas[0]).getByRole("link", { name: "Mensaje" })).toHaveAttribute("href", "/mensajes?paciente=p1");
    expect(within(filas[1]).getByText("Sin leer")).toBeInTheDocument();
    // Lo del día a un lado.
    expect(screen.getByText("Ana Ruiz")).toBeInTheDocument();
    expect(screen.getByText("¿Ya vio mi ECG?")).toBeInTheDocument();
    // Sin gráficas ni indicadores de desempeño.
    expect(screen.queryByText(/Concordancia/)).not.toBeInTheDocument();
    expect(screen.queryByText(/Diagnósticos por mes/)).not.toBeInTheDocument();
  });

  it("filtra la cola por riesgo", async () => {
    m.dashboardOverview.mockResolvedValue(OVERVIEW);
    render(<MemoryRouter><Dashboard /></MemoryRouter>, { wrapper: Providers });
    const cola = await screen.findByRole("region", { name: "Cola de riesgo" });
    await userEvent.click(within(cola).getByRole("button", { name: "Riesgo alto" }));
    expect(within(cola).getAllByRole("listitem")).toHaveLength(1);
    await userEvent.click(within(cola).getByRole("button", { name: "Foto sin leer" }));
    expect(within(cola).getByText("Juan Pérez")).toBeInTheDocument();
    expect(within(cola).queryByText("María López")).not.toBeInTheDocument();
  });

  it("«hace …» en palabras", () => {
    const now = Date.parse("2026-09-23T12:00:00Z");
    expect(ago("2026-09-23T11:55:00Z", now)).toBe("hace 5 min");
    expect(ago("2026-09-23T09:00:00Z", now)).toBe("hace 3 h");
    expect(ago("2026-09-21T12:00:00Z", now)).toBe("hace 2 días");
  });
});

describe("Bandeja de mensajes", () => {
  const THREADS = [
    { patient_id: "p1", full_name: "María López", record_number: "EXP-1", has_app: true, unread: 2,
      last: { body: "¿Ya vio mi ECG?", created_at: hace(5), sender_role: "patient" } },
    { patient_id: "p2", full_name: "Juan Pérez", record_number: "EXP-2", has_app: false, unread: 0, last: null },
  ];

  it("lista las conversaciones y abre el chat del paciente elegido", async () => {
    m.messageThreads.mockResolvedValue(THREADS);
    m.patient.mockResolvedValue({ id: "p1", full_name: "María López", record_number: "EXP-1", age: 63, studies: [] });
    m.messages.mockResolvedValue({ unread: 2, data: [
      { id: "m1", sender_role: "patient", sender_name: "María López", body: "¿Ya vio mi ECG?", created_at: hace(5), read_at: null },
    ] });
    render(<MemoryRouter initialEntries={["/mensajes"]}><Routes>
      <Route path="/mensajes" element={<><Inbox /><Where /></>} /></Routes></MemoryRouter>);

    const lista = await screen.findByRole("complementary", { name: "Conversaciones" });
    expect(within(lista).getByLabelText("2 sin leer")).toBeInTheDocument();
    expect(within(lista).getByText(/aún no activa la app/)).toBeInTheDocument();
    await userEvent.click(within(lista).getByText("María López"));
    expect(screen.getByTestId("where").textContent).toBe("/mensajes?paciente=p1");
    const hilo = await screen.findByTestId("hilo");
    expect(within(hilo).getByText("¿Ya vio mi ECG?")).toBeInTheDocument();
    await waitFor(() => expect(m.readMessages).toHaveBeenCalledWith("p1"));
  });

  it("Enter envía y el mensaje del médico sale a la derecha con su acuse", async () => {
    m.messageThreads.mockResolvedValue(THREADS);
    m.patient.mockResolvedValue({ id: "p1", full_name: "María López", record_number: "EXP-1", age: 63, studies: [] });
    m.messages.mockResolvedValueOnce({ unread: 0, data: [] }).mockResolvedValue({ unread: 0, data: [
      { id: "m2", sender_role: "doctor", sender_name: "Dr. Diego Elizalde", body: "Sí, está bien.", created_at: hace(0), read_at: null },
    ] });
    m.sendMessage.mockResolvedValue({ id: "m2" });
    render(<MemoryRouter initialEntries={["/mensajes?paciente=p1"]}><Routes>
      <Route path="/mensajes" element={<Inbox />} /></Routes></MemoryRouter>);

    const caja = await screen.findByLabelText("Mensaje");
    await userEvent.type(caja, "Sí, está bien.{Enter}");
    await waitFor(() => expect(m.sendMessage).toHaveBeenCalledWith("p1", { body: "Sí, está bien." }));
    const burbuja = (await screen.findByText("Sí, está bien.")).closest(".wa-row") as HTMLElement;
    expect(burbuja.className).toContain("mine");
    expect(within(burbuja).getByLabelText("Enviado")).toBeInTheDocument();
  });
});

describe("Lista de pacientes", () => {
  const LISTA = [
    { id: "p1", full_name: "María López", record_number: "EXP-1", age: 63, sex: "F", last_result: "MI",
      last_study_at: "2026-09-20T10:00:00Z", has_app: true, pending_studies: 1, unread_messages: 2 },
    { id: "p2", full_name: "Juan Pérez", record_number: "EXP-2", age: 50, sex: "M", last_result: null,
      last_study_at: null, has_app: false, pending_studies: 0, unread_messages: 0 },
  ];

  it("muestra el nombre y las acciones junto a él", async () => {
    m.patients.mockResolvedValue({ data: LISTA });
    render(<MemoryRouter><Patients /></MemoryRouter>);
    const acciones = await screen.findByLabelText("Acciones para María López");
    expect(within(acciones).getByRole("link", { name: "Expediente" })).toHaveAttribute("href", "/pacientes/p1");
    expect(within(acciones).getByRole("link", { name: "Mensaje a María López" })).toHaveAttribute("href", "/mensajes?paciente=p1");
    expect(within(acciones).getByRole("link", { name: "Cita para María López" })).toHaveAttribute("href", "/calendario?paciente=p1");
    expect(within(acciones).getByRole("link", { name: "Receta para María López" })).toHaveAttribute("href", "/pacientes/p1?tab=recetas");
    expect(within(acciones).getByRole("button", { name: "Subir ECG de María López" })).toBeInTheDocument();
    expect(screen.getByText("1 por validar")).toBeInTheDocument();
  });

  it("filtra por lo pendiente", async () => {
    m.patients.mockResolvedValue({ data: LISTA });
    render(<MemoryRouter><Patients /></MemoryRouter>);
    await screen.findByText("Juan Pérez");
    await userEvent.click(screen.getByRole("button", { name: /Por validar/ }));
    expect(screen.queryByText("Juan Pérez")).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Sin app/ }));
    expect(screen.getByText("Juan Pérez")).toBeInTheDocument();
    expect(screen.queryByText("María López")).not.toBeInTheDocument();
  });
});
