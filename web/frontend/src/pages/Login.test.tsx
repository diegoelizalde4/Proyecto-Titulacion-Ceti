import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { Login } from "./Login";

// Mock del contexto de auth para aislar el componente.
const loginMock = vi.fn();
vi.mock("../auth", () => ({ useAuth: () => ({ login: loginMock }) }));

function renderLogin() {
  return render(<MemoryRouter><Login /></MemoryRouter>);
}

describe("Login (TDD)", () => {
  it("muestra el formulario de inicio de sesión", () => {
    renderLogin();
    expect(screen.getByRole("heading", { name: /inicia sesión/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/correo/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /ingresar al panel/i })).toBeInTheDocument();
  });

  it("envía las credenciales al hacer submit", async () => {
    loginMock.mockResolvedValueOnce(undefined);
    renderLogin();
    await userEvent.type(screen.getByLabelText(/correo/i), "diego@cardiodetect.local");
    await userEvent.type(screen.getByLabelText(/contraseña/i), "CardioDetect2026!");
    await userEvent.click(screen.getByRole("button", { name: /ingresar/i }));
    expect(loginMock).toHaveBeenCalledWith("diego@cardiodetect.local", "CardioDetect2026!");
  });

  it("muestra error si las credenciales son inválidas", async () => {
    loginMock.mockRejectedValueOnce({ status: 401 });
    renderLogin();
    await userEvent.type(screen.getByLabelText(/correo/i), "x@y.z");
    await userEvent.type(screen.getByLabelText(/contraseña/i), "mala");
    await userEvent.click(screen.getByRole("button", { name: /ingresar/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent(/incorrectos/i);
  });
});
