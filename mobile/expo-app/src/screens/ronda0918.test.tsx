// Ronda del 2026-09-18 (2): editar el perfil desde la app, lista de avisos,
// anuncio con enlaces y el teclado que tapaba lo que se escribía en Mensajes.
import { act, configure, fireEvent, render, screen, waitFor } from "@testing-library/react-native";
import { Keyboard, Linking, Platform, View } from "react-native";
import { api } from "../api";
import { ProfileScreen } from "./ProfileScreen";
import { NotificationsScreen } from "./NotificationsScreen";
import { AnnouncementScreen } from "./AnnouncementScreen";
import { MessagesScreen } from "./MessagesScreen";

jest.mock("../api", () => ({
  api: {
    profile: jest.fn(), updateProfile: jest.fn(), notifications: jest.fn(), readNotification: jest.fn(),
    readAllNotifications: jest.fn(), announcement: jest.fn(), messages: jest.fn(), readMessages: jest.fn(),
    sendMessage: jest.fn(),
  },
  absoluteUrl: (p: string) => `https://api.test${p}`,
}));
// La lista de avisos sólo usa destinoDe; el resto del módulo toca módulos nativos.
jest.mock("../notifications", () => ({
  destinoDe: (link: string) => (link?.startsWith("app:study:") ? { screen: "studyDetail", id: link.split(":")[2] } : { screen: "notifications" }),
}));

const m = api as any;
configure({ asyncUtilTimeout: 5000 });

const PERFIL = {
  record_number: "EXP-001023", age: 58, phone: "33 0000 0000", emergency_contact_name: null,
  emergency_contact_relationship: null, emergency_contact_phone: null, allergies: ["Penicilina"],
};

describe("Perfil editable", () => {
  beforeEach(() => { jest.resetAllMocks(); m.profile.mockResolvedValue(PERFIL); });

  it("actualiza teléfono, contacto de emergencia y alergias", async () => {
    m.updateProfile.mockImplementation(async (b: any) => ({ ...PERFIL, ...b }));
    await render(<ProfileScreen user={{ full_name: "María López", email: "m@x.mx" }} onLogout={jest.fn()} />);
    await fireEvent.press(await screen.findByTestId("perfil-editar"));

    await fireEvent.changeText(screen.getByTestId("perfil-phone"), "33 1234 5678");
    await fireEvent.changeText(screen.getByTestId("perfil-emergency_contact_name"), "Luis López");
    await fireEvent.changeText(screen.getByTestId("perfil-emergency_contact_relationship"), "Hermano");
    await fireEvent.changeText(screen.getByTestId("perfil-emergency_contact_phone"), "33 8765 4321");
    await fireEvent.press(screen.getByLabelText("Quitar alergia Penicilina"));
    await fireEvent.changeText(screen.getByTestId("perfil-alergia-nueva"), "Sulfas");
    await fireEvent.press(screen.getByTestId("perfil-alergia-agregar"));
    // Escrita pero sin pulsar «Agregar»: también se guarda.
    await fireEvent.changeText(screen.getByTestId("perfil-alergia-nueva"), "Mariscos");
    await fireEvent.press(screen.getByTestId("perfil-guardar"));

    await waitFor(() => expect(m.updateProfile).toHaveBeenCalledWith({
      phone: "33 1234 5678", emergency_contact_name: "Luis López", emergency_contact_relationship: "Hermano",
      emergency_contact_phone: "33 8765 4321", allergies: ["Sulfas", "Mariscos"],
    }));
    expect(await screen.findByTestId("perfil-guardado")).toBeTruthy();
    expect(screen.getByText("Sulfas, Mariscos")).toBeTruthy();
  });

  it("muestra el error del servidor junto al campo", async () => {
    const err: any = new Error("Datos inválidos."); err.errors = { phone: ["Teléfono inválido."] };
    m.updateProfile.mockRejectedValue(err);
    await render(<ProfileScreen user={{ full_name: "María López", email: "m@x.mx" }} onLogout={jest.fn()} />);
    await fireEvent.press(await screen.findByTestId("perfil-editar"));
    await fireEvent.changeText(screen.getByTestId("perfil-phone"), "llámame");
    await fireEvent.press(screen.getByTestId("perfil-guardar"));
    expect(await screen.findByText("Teléfono inválido.")).toBeTruthy();
    expect(screen.getByTestId("perfil-guardar")).toBeTruthy(); // sigue editando
  });
});

describe("Avisos", () => {
  beforeEach(() => jest.resetAllMocks());

  it("lista los avisos, marca como leído el que se abre y lleva a su pantalla", async () => {
    m.notifications.mockResolvedValue({ unread: 1, data: [
      { id: "n1", type: "study_validated", title: "Tu médico revisó tu ECG", body: "Ya puedes ver el resultado.",
        link: "app:study:s1", created_at: "2026-09-18T10:00:00Z", read_at: null },
    ] });
    m.readNotification.mockResolvedValue({});
    const go = jest.fn();
    await render(<NotificationsScreen go={go} />);
    await fireEvent.press(await screen.findByText("Tu médico revisó tu ECG"));
    await waitFor(() => expect(go).toHaveBeenCalledWith({ screen: "studyDetail", id: "s1" }));
    expect(m.readNotification).toHaveBeenCalledWith("n1");
  });

  it("anuncio con foto y enlace: el enlace abre el navegador", async () => {
    m.announcement.mockResolvedValue({ id: "x", kind: "promocion", title: "Chequeo cardiológico",
      summary: "20 % de descuento.", body: "Agenda desde la app.\n\nVálido en octubre.",
      images: ["/api/announcements/x/images/0?t=a"], links: [{ label: "Más información", url: "https://example.com" }] });
    const abrir = jest.spyOn(Linking, "openURL").mockResolvedValue(true);
    await render(<AnnouncementScreen id="x" onBack={jest.fn()} />);
    expect(await screen.findByText("Chequeo cardiológico")).toBeTruthy();
    expect(screen.getByText("Válido en octubre.")).toBeTruthy();
    expect(screen.getByTestId("anuncio-imagen-0").props.source).toEqual({ uri: "https://api.test/api/announcements/x/images/0?t=a" });
    await fireEvent.press(screen.getByLabelText("Más información"));
    expect(abrir).toHaveBeenCalledWith("https://example.com");
  });
});

describe("Teclado en Mensajes", () => {
  const realOS = Platform.OS;
  afterEach(() => { Object.defineProperty(Platform, "OS", { value: realOS, configurable: true }); jest.restoreAllMocks(); });

  it("sube la pantalla exactamente lo que el teclado la tapa, y la regresa al cerrarlo", async () => {
    Object.defineProperty(Platform, "OS", { value: "android", configurable: true });
    const oyentes: Record<string, (e?: any) => void> = {};
    jest.spyOn(Keyboard, "addListener").mockImplementation(((evento: string, fn: any) => {
      oyentes[evento] = fn;
      return { remove: jest.fn() };
    }) as any);
    // La pantalla de mensajes termina en y=780 (encima de la barra de pestañas).
    jest.spyOn(View.prototype as any, "measureInWindow").mockImplementation(function (cb: any) { cb(0, 40, 400, 740); });
    m.messages.mockResolvedValue({ unread: 0, data: [] });

    await render(<MessagesScreen />);
    const pantalla = await screen.findByTestId("mensajes-pantalla");
    expect(pantalla.props.style.paddingBottom).toBe(0);

    // El teclado empieza en y=500: tapa 280 px de la pantalla.
    await act(async () => oyentes.keyboardDidShow({ endCoordinates: { screenY: 500, height: 330 } }));
    expect(screen.getByTestId("mensajes-pantalla").props.style.paddingBottom).toBe(280);

    await act(async () => oyentes.keyboardDidHide());
    expect(screen.getByTestId("mensajes-pantalla").props.style.paddingBottom).toBe(0);
  });
});
