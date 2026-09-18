import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { Providers } from "../test/providers";
import { vi, beforeEach, describe, it, expect } from "vitest";

vi.mock("../api", () => ({
  api: {
    appointments: vi.fn(), patients: vi.fn(), schedule: vi.fn(),
    saveSchedule: vi.fn(), createAppointment: vi.fn(), cancelAppointment: vi.fn(),
  },
}));

import { api } from "../api";
import { Calendar } from "./Calendar";
import { localDate } from "../format";

const mocked = api as unknown as Record<string, ReturnType<typeof vi.fn>>;
const SCHEDULE = { doctor_id: "d1", slot_minutes: 30, blocks: [{ weekday: 1, start: "09:00", end: "17:00" }] };

beforeEach(() => {
  vi.clearAllMocks();
  const today = localDate(new Date());
  // 16:00 UTC son las 10:00 en Ciudad de México: cae en el mismo día local.
  mocked.appointments.mockResolvedValue([
    { id: "a1", patient_name: "María López", starts_at: `${today}T16:00:00.000Z`, ends_at: `${today}T16:30:00.000Z`,
      status: "confirmada", created_by: "patient", reason: "Control" },
  ]);
  mocked.patients.mockResolvedValue({ data: [
    { id: "p1", full_name: "María López", record_number: "EXP-001023" },
    { id: "p2", full_name: "José Ramírez", record_number: "EXP-001044" },
  ] });
  mocked.schedule.mockResolvedValue(SCHEDULE);
  mocked.saveSchedule.mockImplementation(async (body: any) => ({ doctor_id: "d1", ...body }));
});

describe("Calendario del médico", () => {
  it("muestra las citas de la semana, incluidas las pedidas desde la app", async () => {
    render(<MemoryRouter><Calendar /></MemoryRouter>, { wrapper: Providers });
    expect(await screen.findByText("Desde la app")).toBeInTheDocument();
    expect(screen.getByText("Control")).toBeInTheDocument();
  });

  it("busca al paciente por nombre sin acentos o por expediente y agenda con él", async () => {
    mocked.createAppointment.mockResolvedValue({ patient_name: "José Ramírez", starts_at: new Date().toISOString() });
    render(<MemoryRouter><Calendar /></MemoryRouter>, { wrapper: Providers });
    const buscador = await screen.findByRole("combobox", { name: "Paciente" });
    await userEvent.click(buscador);
    await userEvent.type(buscador, "ramirez");
    expect(within(screen.getByRole("listbox")).getAllByRole("option")).toHaveLength(1);
    await userEvent.clear(buscador);
    await userEvent.type(buscador, "001044");
    await userEvent.keyboard("{Enter}");
    expect(buscador).toHaveValue("José Ramírez");

    await userEvent.click(screen.getByRole("button", { name: "Agendar" }));
    expect(mocked.createAppointment).toHaveBeenCalledWith(expect.objectContaining({ patient_id: "p2" }));
  });

  it("muestra el horario y guarda los cambios", async () => {
    render(<MemoryRouter><Calendar /></MemoryRouter>, { wrapper: Providers });
    expect(await screen.findByText("Mi horario de atención")).toBeInTheDocument();
    // Sólo el lunes tiene horario; los otros seis días aparecen como "No atiende".
    expect(screen.getAllByText("No atiende")).toHaveLength(6);

    await userEvent.click(screen.getByRole("button", { name: "Guardar horario" }));
    expect(mocked.saveSchedule).toHaveBeenCalledWith({ slot_minutes: 30, blocks: SCHEDULE.blocks });
    expect(await screen.findByText(/Horario guardado/)).toBeInTheDocument();
  });
});
