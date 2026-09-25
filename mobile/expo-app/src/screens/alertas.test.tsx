// 2026-09-24: la app ya no muestra el prediagnóstico de la IA; si el estudio
// podría ser grave, muestra la alerta con precauciones.
import { configure, fireEvent, render, screen, waitFor } from "@testing-library/react-native";
import { Linking } from "react-native";
import { SafeAreaProvider } from "react-native-safe-area-context";
import { api } from "../api";
import { pickAndUploadEcg } from "../upload";
import { StudyDetailScreen } from "./StudyDetailScreen";
import { HomeScreen } from "./HomeScreen";

jest.mock("../api", () => ({
  api: { study: jest.fn(), studies: jest.fn(), notifications: jest.fn(), readNotification: jest.fn(),
    currentAnnouncements: jest.fn() },
}));
jest.mock("../upload", () => ({ pickAndUploadEcg: jest.fn() }));

const m = api as any;
const subir = pickAndUploadEcg as jest.Mock;
configure({ asyncUtilTimeout: 5000 });

const METRICAS = { frame: { x: 0, y: 0, width: 390, height: 844 }, insets: { top: 0, left: 0, right: 0, bottom: 0 } };
const conArea = (ui: React.ReactElement) => <SafeAreaProvider initialMetrics={METRICAS}>{ui}</SafeAreaProvider>;

const ALERTA = { level: "urgente", message: "La revisión automática de tu electrocardiograma encontró algo que podría ser grave." };
const estudio = (extra: object = {}) => ({
  id: "s1", patient_id: "p1", status: "prediagnosticado", review: "en_revision",
  created_at: "2026-09-24T17:00:00Z", image_url: "/api/studies/s1/image?t=x", validation: null, ia_error: null,
  alert: null, ...extra,
});

beforeEach(() => {
  jest.resetAllMocks();
  m.currentAnnouncements.mockResolvedValue([]);
  m.studies.mockResolvedValue([]);
  m.notifications.mockResolvedValue({ unread: 0, data: [] });
  m.readNotification.mockResolvedValue({});
});

describe("Detalle del estudio", () => {
  it("en revisión no muestra clase ni porcentajes, aunque un servidor viejo los mande", async () => {
    m.study.mockResolvedValue(estudio({
      prediction: { predicted_class: "MI", confidence: { MI: 0.93, HB: 0.03, PMI: 0.03, Normal: 0.01 },
        anomalies: [{ lead: "V2", label: "Desnivel ST" }] },
    }));
    await render(<StudyDetailScreen id="s1" navigate={jest.fn()} />);
    expect(await screen.findByTestId("en-revision")).toBeTruthy();
    expect(screen.getByText("Tu médico está revisando tu estudio")).toBeTruthy();
    expect(screen.queryByText(/%/)).toBeNull();
    expect(screen.queryByText("Infarto (MI)")).toBeNull();
    expect(screen.queryByText(/Desnivel ST/)).toBeNull();
  });

  it("si podría ser grave: precauciones, 911 y escribir al médico", async () => {
    m.study.mockResolvedValue(estudio({ alert: ALERTA }));
    const navigate = jest.fn();
    const abrir = jest.spyOn(Linking, "openURL").mockResolvedValue(true);
    await render(conArea(<StudyDetailScreen id="s1" navigate={navigate} />));
    expect(await screen.findByTestId("alerta-grave")).toBeTruthy();
    expect(screen.getByText("Tu electrocardiograma podría mostrar algo grave")).toBeTruthy();
    expect(screen.getByText(/Dolor, presión u opresión en el pecho/)).toBeTruthy();
    await fireEvent.press(screen.getByTestId("llamar-911"));
    expect(abrir).toHaveBeenCalledWith("tel:911");
    await fireEvent.press(screen.getByTestId("escribir-medico"));
    expect(navigate).toHaveBeenCalledWith("messages", expect.objectContaining({
      anchor: expect.objectContaining({ kind: "study", id: "s1" }) }));
    abrir.mockRestore();
  });

  it("validado: muestra el diagnóstico de su médico", async () => {
    m.study.mockResolvedValue(estudio({ status: "validado", review: "validado",
      validation: { final_class: "Normal", validated_at: "2026-09-24T18:00:00Z" } }));
    await render(<StudyDetailScreen id="s1" navigate={jest.fn()} />);
    expect(await screen.findByTestId("resultado-medico")).toBeTruthy();
    expect(screen.getByText("Revisado por tu médico ✓")).toBeTruthy();
    expect(screen.getByText("Normal")).toBeTruthy();
  });
});

describe("Al subir un estudio que podría ser grave", () => {
  it("la alerta cubre la pantalla y, al entenderla, se marca el aviso y abre el estudio", async () => {
    subir.mockResolvedValue(estudio({ alert: ALERTA }));
    m.notifications.mockResolvedValue({ unread: 1, data: [
      { id: "n9", type: "study_alert", link: "app:study:s1", read_at: null, created_at: "2026-09-24T17:00:01Z" },
      { id: "n8", type: "message", link: "app:messages", read_at: null, created_at: "2026-09-24T16:00:00Z" },
    ] });
    const navigate = jest.fn();
    await render(conArea(<HomeScreen user={{ full_name: "María López" }} navigate={navigate} />));
    await fireEvent.press(await screen.findByTestId("upload-scan"));

    expect(await screen.findByTestId("alerta-grave-modal")).toBeTruthy();
    expect(navigate).not.toHaveBeenCalledWith("studyDetail", expect.anything());
    await fireEvent.press(screen.getByTestId("alerta-entendido"));
    await waitFor(() => expect(navigate).toHaveBeenCalledWith("studyDetail", { id: "s1" }));
    expect(m.readNotification).toHaveBeenCalledWith("n9");
    expect(m.readNotification).not.toHaveBeenCalledWith("n8");
  });

  it("sin riesgo alto va directo al estudio", async () => {
    subir.mockResolvedValue(estudio());
    const navigate = jest.fn();
    await render(conArea(<HomeScreen user={{ full_name: "María López" }} navigate={navigate} />));
    await fireEvent.press(await screen.findByTestId("upload-scan"));
    await waitFor(() => expect(navigate).toHaveBeenCalledWith("studyDetail", { id: "s1" }));
    expect(screen.queryByTestId("alerta-grave-modal")).toBeNull();
  });
});
