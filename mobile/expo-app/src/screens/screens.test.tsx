import { configure, fireEvent, render, screen } from "@testing-library/react-native";
import { Alert, Linking, Platform } from "react-native";
import { PrescriptionDetailScreen } from "./PrescriptionDetailScreen";
import { PasswordInput } from "../components/PasswordInput";
import { api } from "../api";
import { StudiesScreen } from "./StudiesScreen";
import { PrescriptionsScreen } from "./PrescriptionsScreen";

jest.mock("../api", () => ({
  api: { studies: jest.fn(), prescriptions: jest.fn() },
}));

const mockApi = api as jest.Mocked<typeof api>;

// Con la CPU ocupada (CI, cobertura) el primer render puede tardar más de 1 s.
configure({ asyncUtilTimeout: 5000 });

describe("Pantalla Mis estudios", () => {
  beforeEach(() => jest.resetAllMocks());

  it("sin estudios muestra el estado vacío", async () => {
    mockApi.studies.mockResolvedValue([]);
    await render(<StudiesScreen navigate={jest.fn()} />);
    expect(await screen.findByText("No tienes estudios todavía.")).toBeTruthy();
  });

  it("si la API falla no se queda cargando: muestra el estado vacío", async () => {
    mockApi.studies.mockRejectedValue(new Error("sin red"));
    await render(<StudiesScreen navigate={jest.fn()} />);
    expect(await screen.findByText("No tienes estudios todavía.")).toBeTruthy();
  });

  it("lista los estudios con el diagnóstico del médico o en qué van, y abre el detalle", async () => {
    mockApi.studies.mockResolvedValue([
      { id: "s1", created_at: "2026-09-10T15:00:00Z", status: "validado",
        validation: { final_class: "MI", validated_at: "2026-09-10T16:00:00Z" } },
      // Aunque un servidor viejo mandara el prediagnóstico, la app no lo muestra.
      { id: "s2", created_at: "2026-09-11T15:00:00Z", status: "prediagnosticado",
        prediction: { predicted_class: "HB" } },
    ]);
    const navigate = jest.fn();
    await render(<StudiesScreen navigate={navigate} />);

    expect(await screen.findByText("Infarto (MI)")).toBeTruthy();
    expect(screen.getByText("En revisión")).toBeTruthy();
    expect(screen.queryByText("Latido anormal")).toBeNull();
    await fireEvent.press(screen.getByText("Infarto (MI)"));
    expect(navigate).toHaveBeenCalledWith("studyDetail", { id: "s1" });
  });
});

const recetaFirmada = {
  id: "r1", created_at: "2026-09-10T15:00:00Z", status: "signed",
  doctor_name: "Dr. Diego Elizalde", signed_at: "2026-09-10T16:00:00Z",
  items: [{ medication_key: "0501", medication_name: "Losartán", presentation: "Tableta 50 mg", dose: "50 mg",
    frequency: "cada 24 horas", route: "Oral", duration: "30 días" }],
  diet_recommendations: "Dieta baja en sodio.",
};

describe("Pantalla Mis recetas (RF-M04, RF-M05)", () => {
  beforeEach(() => jest.resetAllMocks());

  it("sin recetas muestra el estado vacío", async () => {
    mockApi.prescriptions.mockResolvedValue([]);
    await render(<PrescriptionsScreen />);
    expect(await screen.findByText("No tienes recetas emitidas todavía.")).toBeTruthy();
  });

  it("muestra la receta firmada con dosis, frecuencia, duración y dieta", async () => {
    mockApi.prescriptions.mockResolvedValue([recetaFirmada]);
    await render(<PrescriptionsScreen />);
    expect(await screen.findByText("Firmada")).toBeTruthy();
    expect(screen.getByText(/Losartán · 50 mg · cada 24 horas · vía oral · 30 días/)).toBeTruthy();
    expect(screen.getByText(/Dieta baja en sodio\./)).toBeTruthy();
  });

  it("RF-M05: muestra el médico y abre el detalle al tocar la receta", async () => {
    mockApi.prescriptions.mockResolvedValue([recetaFirmada]);
    const navigate = jest.fn();
    await render(<PrescriptionsScreen navigate={navigate} />);
    expect(await screen.findByText("Dr. Diego Elizalde")).toBeTruthy();
    await fireEvent.press(screen.getByTestId("rx-r1"));
    expect(navigate).toHaveBeenCalledWith("prescriptionDetail", { prescription: recetaFirmada });
  });
});

describe("Detalle de la receta y alarma", () => {
  const realOS = Platform.OS;
  afterEach(() => { Object.defineProperty(Platform, "OS", { value: realOS, configurable: true }); jest.restoreAllMocks(); });

  it("muestra fármaco, presentación, vía, médico y dieta", async () => {
    await render(<PrescriptionDetailScreen prescription={recetaFirmada} navigate={jest.fn()} />);
    expect(screen.getByText("Losartán")).toBeTruthy();
    expect(screen.getByText("Tableta 50 mg")).toBeTruthy();
    expect(screen.getByText("Oral")).toBeTruthy();
    expect(screen.getByText("Dr. Diego Elizalde")).toBeTruthy();
    expect(screen.getByText("Dieta baja en sodio.")).toBeTruthy();
  });

  it("en Android abre el reloj con la etiqueta del medicamento", async () => {
    Object.defineProperty(Platform, "OS", { value: "android", configurable: true });
    const send = jest.spyOn(Linking, "sendIntent").mockResolvedValue(undefined as never);
    await render(<PrescriptionDetailScreen prescription={recetaFirmada} navigate={jest.fn()} />);
    await fireEvent.press(screen.getByText("Configurar alarma para medicamento"));
    expect(send).toHaveBeenCalledWith("android.intent.action.SET_ALARM", [
      { key: "android.intent.extra.alarm.MESSAGE", value: "Tomar Losartán 50 mg" },
      { key: "android.intent.extra.alarm.SKIP_UI", value: false },
    ]);
  });

  it("si el reloj no abre (falta el permiso) lleva a los ajustes de la app, sin mensaje de error", async () => {
    Object.defineProperty(Platform, "OS", { value: "android", configurable: true });
    jest.spyOn(Linking, "sendIntent").mockRejectedValue(new Error("Permission Denial"));
    const ajustes = jest.spyOn(Linking, "openSettings").mockResolvedValue(undefined);
    const alert = jest.spyOn(Alert, "alert").mockImplementation(() => {});
    await render(<PrescriptionDetailScreen prescription={recetaFirmada} navigate={jest.fn()} />);
    await fireEvent.press(screen.getByTestId("alarm-0"));
    expect(ajustes).toHaveBeenCalled();
    expect(alert).not.toHaveBeenCalled();
    expect(await screen.findByText(/Activa el permiso de alarmas/)).toBeTruthy();
  });

  it("si tampoco se pueden abrir los ajustes, explica cómo crearla a mano en la misma pantalla", async () => {
    Object.defineProperty(Platform, "OS", { value: "android", configurable: true });
    jest.spyOn(Linking, "sendIntent").mockRejectedValue(new Error("No Activity found"));
    jest.spyOn(Linking, "openSettings").mockRejectedValue(new Error("no"));
    await render(<PrescriptionDetailScreen prescription={recetaFirmada} navigate={jest.fn()} />);
    await fireEvent.press(screen.getByTestId("alarm-0"));
    expect(await screen.findByText(/Tomar Losartán 50 mg/)).toBeTruthy();
  });
});

describe("Campo de contraseña", () => {
  it("el ojo muestra y vuelve a ocultar lo escrito", async () => {
    await render(<PasswordInput testID="password" value="Secreta2026" onChangeText={() => {}} />);
    expect(screen.getByTestId("password").props.secureTextEntry).toBe(true);
    await fireEvent.press(screen.getByLabelText("Mostrar contraseña"));
    expect(screen.getByTestId("password").props.secureTextEntry).toBe(false);
    await fireEvent.press(screen.getByLabelText("Ocultar contraseña"));
    expect(screen.getByTestId("password").props.secureTextEntry).toBe(true);
  });
});
