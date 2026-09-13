import { render, screen, fireEvent } from "@testing-library/react";
import { vi, describe, it, expect } from "vitest";
import { ImageViewer } from "./ImageViewer";

describe("Visor de imagen", () => {
  it("abre dentro de la página y se cierra con el botón, con Esc o al hacer clic fuera", () => {
    const onClose = vi.fn();
    render(<ImageViewer src="/pipeline/capas.jpg" title="2. Estructura de la hoja" onClose={onClose} />);

    const dialog = screen.getByRole("dialog", { name: "2. Estructura de la hoja" });
    expect(screen.getByAltText("2. Estructura de la hoja")).toHaveAttribute("src", "/pipeline/capas.jpg");
    expect(document.body.style.overflow).toBe("hidden");

    fireEvent.click(screen.getByRole("button", { name: "Cerrar" }));
    expect(onClose).toHaveBeenCalledTimes(1);

    fireEvent.keyDown(window, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(2);

    fireEvent.click(dialog); // clic sobre la imagen: no cierra
    expect(onClose).toHaveBeenCalledTimes(2);

    fireEvent.click(dialog.parentElement!); // clic en el fondo
    expect(onClose).toHaveBeenCalledTimes(3);
  });
});
