// Nota: los render tests de RN con react-test-renderer no son estables con React 19.
// Probamos la lógica de etiquetas/colores por clase que usa ClassBadge (determinista).
import { CLASS_LABEL, CLASS_COLOR } from "../theme";

describe("Etiquetas de clase (TDD)", () => {
  it("mapea las 4 clases a etiquetas legibles", () => {
    expect(CLASS_LABEL.MI).toBe("Infarto (MI)");
    expect(CLASS_LABEL.HB).toBe("Latido anormal");
    expect(CLASS_LABEL.PMI).toBe("Historial de infarto");
    expect(CLASS_LABEL.Normal).toBe("Normal");
  });

  it("cada clase tiene color de fondo y texto", () => {
    for (const c of ["MI", "HB", "PMI", "Normal"]) {
      expect(CLASS_COLOR[c]).toHaveProperty("bg");
      expect(CLASS_COLOR[c]).toHaveProperty("fg");
    }
  });
});
