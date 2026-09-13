import { render, screen, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { vi, beforeEach, describe, it, expect } from "vitest";

vi.mock("../api", () => ({
  api: { createPatient: vi.fn() },
  ApiError: class ApiError extends Error {},
}));

import { api } from "../api";
import { NewPatient } from "./NewPatient";

const createPatient = api.createPatient as unknown as ReturnType<typeof vi.fn>;

function renderPage() {
  const view = render(<MemoryRouter><NewPatient /></MemoryRouter>);
  const field = (id: string) => view.container.querySelector(`#${id}`) as HTMLInputElement;
  return { ...view, field };
}

beforeEach(() => {
  vi.clearAllMocks();
  window.scrollTo = vi.fn() as unknown as typeof window.scrollTo; // jsdom no lo implementa
});

describe("Alta de paciente", () => {
  it("envía la ficha con listas y números, y muestra el código de activación", async () => {
    createPatient.mockResolvedValue({
      id: "p9", full_name: "Rosa Martínez", record_number: "EXP-001051", email: "rosa@correo.mx",
      activation: { code: "ABCD-EFGH", expires_at: "2026-09-20T15:00:00Z" },
    });
    const { field } = renderPage();

    await userEvent.type(field("full_name"), "Rosa Martínez");
    fireEvent.change(field("birth_date"), { target: { value: "1971-05-20" } });
    fireEvent.change(field("sex"), { target: { value: "F" } });
    await userEvent.type(field("email"), "rosa@correo.mx");
    await userEvent.type(field("phone"), "33 2222 1111");
    await userEvent.type(field("weight_kg"), "68,5");
    await userEvent.type(field("height_cm"), "160");
    await userEvent.type(field("allergies"), "Penicilina, Sulfas");
    expect(screen.getByText(/IMC: 26\.8/)).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Registrar paciente" }));
    expect(createPatient).toHaveBeenCalledWith(expect.objectContaining({
      full_name: "Rosa Martínez", sex: "F", birth_date: "1971-05-20", email: "rosa@correo.mx",
      weight_kg: 68.5, height_cm: 160, allergies: ["Penicilina", "Sulfas"], family_history: [],
    }));

    expect(await screen.findByTestId("activation-code")).toHaveTextContent("ABCD-EFGH");
    expect(screen.getByText("EXP-001051")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Abrir expediente" })).toHaveAttribute("href", "/pacientes/p9");
  });

  it("muestra los errores del servidor junto a cada campo", async () => {
    createPatient.mockRejectedValue(Object.assign(new Error("Revisa los datos marcados."), {
      status: 422, errors: { email: ["El correo es obligatorio."], curp: ["CURP inválida: son 18 caracteres."] },
    }));
    renderPage();

    await userEvent.click(screen.getByRole("button", { name: "Registrar paciente" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Revisa los datos marcados.");
    expect(screen.getByText("El correo es obligatorio.")).toBeInTheDocument();
    expect(screen.getByText("CURP inválida: son 18 caracteres.")).toBeInTheDocument();
  });
});
