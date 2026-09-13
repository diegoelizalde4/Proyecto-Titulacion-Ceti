import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { Login } from "./Login";

// Mock del contexto de auth para aislar el componente.
const loginMock = vi.fn();
const verifyMock = vi.fn();
vi.mock("../auth", () => ({ useAuth: () => ({ login: loginMock, verifyCode: verifyMock }) }));

function renderLogin() {
  return render(<MemoryRouter><Login /></MemoryRouter>);
}

async function typePassword() {
  await userEvent.type(screen.getByLabelText(/correo/i), "diego@cardiodetect.local");
  await userEvent.type(screen.getByLabelText(/contraseña/i), "CardioDetect2026!");
  await userEvent.click(screen.getByRole("button", { name: /ingresar/i }));
}

describe("Login (TDD)", () => {
  beforeEach(() => { loginMock.mockReset(); verifyMock.mockReset(); });

  it("muestra el formulario de inicio de sesión", () => {
    renderLogin();
    expect(screen.getByRole("heading", { name: /inicia sesión/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/correo/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /ingresar al panel/i })).toBeInTheDocument();
  });

  it("envía las credenciales al hacer submit", async () => {
    loginMock.mockResolvedValueOnce({ kind: "done" });
    renderLogin();
    await typePassword();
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

  it("tras la contraseña pide el código del autenticador y lo verifica", async () => {
    loginMock.mockResolvedValueOnce({ kind: "code", mfaToken: "tok-mfa" });
    verifyMock.mockResolvedValueOnce(undefined);
    renderLogin();
    await typePassword();

    expect(await screen.findByRole("heading", { name: /verificación en dos pasos/i })).toBeInTheDocument();
    const verifyButton = screen.getByRole("button", { name: /verificar/i });
    expect(verifyButton).toBeDisabled();

    await userEvent.type(screen.getByLabelText(/código de 6 dígitos/i), "12a3456");
    await userEvent.click(verifyButton);
    expect(verifyMock).toHaveBeenCalledWith("tok-mfa", "123456");
  });

  it("en el primer acceso muestra el QR y la clave para configurar el autenticador", async () => {
    loginMock.mockResolvedValueOnce({
      kind: "setup", mfaToken: "tok", secret: "JBSWY3DPEHPK3PXP",
      qrDataUrl: "data:image/png;base64,AAAA", otpauthUrl: "otpauth://totp/x",
    });
    verifyMock.mockRejectedValueOnce(new Error("Código incorrecto o ya usado."));
    renderLogin();
    await typePassword();

    expect(await screen.findByAltText(/código qr/i)).toHaveAttribute("src", "data:image/png;base64,AAAA");
    expect(screen.getByLabelText(/clave de configuración/i)).toHaveTextContent("JBSW Y3DP EHPK 3PXP");

    await userEvent.type(screen.getByLabelText(/código de 6 dígitos/i), "000000");
    await userEvent.click(screen.getByRole("button", { name: /verificar/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent(/incorrecto/i);
  });
});
