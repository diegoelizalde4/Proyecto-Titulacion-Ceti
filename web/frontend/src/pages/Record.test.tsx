import { render, screen, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { Providers } from "../test/providers";
import { vi, beforeEach, describe, it, expect } from "vitest";

vi.mock("../api", () => ({
  api: {
    patient: vi.fn(), notes: vi.fn(), files: vi.fn(), prescriptions: vi.fn(), medications: vi.fn(),
    updatePatient: vi.fn(), addNote: vi.fn(),
  },
  ApiError: class ApiError extends Error {},
}));

import { api } from "../api";
import { Record } from "./Record";

// (el componente se llama Record y tapa el tipo global Record<K, V>)
const mocked = api as unknown as { [name: string]: ReturnType<typeof vi.fn> };

const PATIENT = {
  id: "p1", full_name: "María López", record_number: "EXP-001023", age: 58, sex: "F",
  birth_date: "1968-03-14", phone: null, email: null,
  emergency_contact_name: null, emergency_contact_phone: null,
  background: ["Hipertensión"], allergies: [],
  studies: [{ id: "s1", image_url: "/ecg.jpg", status: "validado", created_at: "2026-09-10T15:00:00Z",
    predicted_class: "MI", final_class: "MI" }],
};

function renderAt(url: string) {
  return render(
    <MemoryRouter initialEntries={[url]}>
      <Routes><Route path="/pacientes/:id" element={<Record />} /></Routes>
    </MemoryRouter>,
    { wrapper: Providers },
  );
}

beforeEach(() => {
  vi.clearAllMocks();
  mocked.patient.mockResolvedValue(PATIENT);
  mocked.notes.mockResolvedValue([
    { id: "n1", body: "Refiere dolor torácico al esfuerzo.", doctor_name: "Dr. Diego Elizalde", created_at: "2026-09-11T16:30:00Z" },
  ]);
  mocked.files.mockResolvedValue([]);
  mocked.prescriptions.mockResolvedValue([]);
  mocked.medications.mockResolvedValue([]);
});

describe("Expediente del paciente", () => {
  it("muestra las notas con su autor y la galería de electrocardiogramas", async () => {
    renderAt("/pacientes/p1");
    expect(await screen.findByText("Refiere dolor torácico al esfuerzo.")).toBeInTheDocument();
    expect(screen.getByText("Dr. Diego Elizalde")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Electrocardiogramas" })).toBeInTheDocument();
    expect(screen.getByAltText("Trazado del ECG")).toBeInTheDocument();
  });

  it("al editar calcula la edad con la fecha de nacimiento y envía los datos", async () => {
    mocked.updatePatient.mockImplementation(async (_id: string, body: any) => ({ ...PATIENT, ...body, age: 36 }));
    const { container } = renderAt("/pacientes/p1?tab=datos");

    await userEvent.click(await screen.findByRole("button", { name: "Editar datos" }));
    const date = container.querySelector('input[type="date"]') as HTMLInputElement;
    fireEvent.change(date, { target: { value: "1990-01-15" } });
    expect(screen.getByText(/Edad calculada: \d+ años/)).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Guardar cambios" }));
    expect(mocked.updatePatient).toHaveBeenCalledWith("p1",
      expect.objectContaining({ birth_date: "1990-01-15", background: ["Hipertensión"], allergies: [] }));
    expect(await screen.findByText("Datos del paciente guardados.")).toBeInTheDocument();
  });

  it("la pestaña Recetas permite empezar una receta nueva", async () => {
    renderAt("/pacientes/p1?tab=recetas");
    await userEvent.click(await screen.findByRole("button", { name: "Nueva receta" }));
    expect(screen.getByRole("button", { name: "+ Agregar medicamento" })).toBeInTheDocument();
    // Sin medicamento, dosis, frecuencia y duración no se puede guardar.
    expect(screen.getByRole("button", { name: "Guardar y firmar" })).toBeDisabled();
  });
});
