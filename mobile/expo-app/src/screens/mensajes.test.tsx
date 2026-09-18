// Conversación del paciente con su equipo médico.
//
// Lo que importa: que al abrirla se marque como leída (si no, el punto rojo se
// queda para siempre), que se distinga quién escribió cada mensaje, que la
// referencia al estudio viaje con el mensaje y que el aviso de "no es urgencias"
// esté a la vista.
import { configure, fireEvent, render, screen, waitFor } from "@testing-library/react-native";
import { MessagesScreen } from "./MessagesScreen";
import { StudyDetailScreen } from "./StudyDetailScreen";
import { PrescriptionDetailScreen } from "./PrescriptionDetailScreen";
import { api } from "../api";

jest.mock("../api", () => ({
  api: { messages: jest.fn(), sendMessage: jest.fn(), readMessages: jest.fn(), study: jest.fn() },
}));

const mockApi = api as jest.Mocked<typeof api>;
configure({ asyncUtilTimeout: 5000 });

const HILO = [
  { id: "m1", sender_role: "patient", sender_name: "María López", body: "¿Qué significa mi resultado?",
    created_at: "2026-09-18T10:00:00Z", read_at: null, anchor: { kind: "study", id: "s1", label: "ECG del 14 de septiembre" } },
  { id: "m2", sender_role: "doctor", sender_name: "Dr. Diego Elizalde", body: "Lo vemos en tu cita del jueves.",
    created_at: "2026-09-18T11:00:00Z", read_at: null, anchor: null },
];

describe("Pantalla de mensajes", () => {
  beforeEach(() => {
    jest.resetAllMocks();
    mockApi.readMessages.mockResolvedValue({ read: 1 });
  });

  it("muestra el hilo con el autor y la referencia al estudio", async () => {
    mockApi.messages.mockResolvedValue({ unread: 1, data: HILO });
    await render(<MessagesScreen />);

    expect(await screen.findByText("¿Qué significa mi resultado?")).toBeTruthy();
    expect(screen.getByText("Lo vemos en tu cita del jueves.")).toBeTruthy();
    expect(screen.getByText(/📎 ECG del 14 de septiembre/)).toBeTruthy();
    // Los propios se firman como "Tú"; los del médico, con su nombre.
    expect(screen.getByText(/^Tú · /)).toBeTruthy();
    expect(screen.getByText(/^Dr\. Diego Elizalde · /)).toBeTruthy();
  });

  it("avisa que no es un canal de urgencias", async () => {
    mockApi.messages.mockResolvedValue({ unread: 0, data: [] });
    await render(<MessagesScreen />);
    expect(await screen.findByText(/no es un servicio de\s+urgencias/i)).toBeTruthy();
  });

  it("abrir la conversación la marca como leída; sin mensajes nuevos no llama al servidor", async () => {
    mockApi.messages.mockResolvedValue({ unread: 2, data: HILO });
    await render(<MessagesScreen />);
    await waitFor(() => expect(mockApi.readMessages).toHaveBeenCalled());

    jest.clearAllMocks();
    mockApi.messages.mockResolvedValue({ unread: 0, data: HILO });
    await render(<MessagesScreen />);
    await screen.findAllByText("Lo vemos en tu cita del jueves.");
    expect(mockApi.readMessages).not.toHaveBeenCalled();
  });

  it("sin mensajes invita a escribir el primero", async () => {
    mockApi.messages.mockResolvedValue({ unread: 0, data: [] });
    await render(<MessagesScreen />);
    expect(await screen.findByText(/Todavía no hay mensajes/)).toBeTruthy();
  });

  it("envía el mensaje con la referencia con la que se abrió y luego la quita", async () => {
    mockApi.messages.mockResolvedValue({ unread: 0, data: [] });
    mockApi.sendMessage.mockResolvedValue({ id: "m3" });
    const anchor = { kind: "study" as const, id: "s1", label: "ECG del 14 de septiembre" };
    await render(<MessagesScreen anchor={anchor} />);

    await screen.findByText(/📎 Sobre: ECG del 14 de septiembre/);
    await fireEvent.changeText(screen.getByTestId("mensaje"), "  ¿Puedo hacer ejercicio?  ");
    await fireEvent.press(screen.getByTestId("enviar"));

    await waitFor(() => expect(mockApi.sendMessage).toHaveBeenCalledWith({
      body: "¿Puedo hacer ejercicio?", study_id: "s1",
    }));
    // Enviado el mensaje, la referencia deja de aplicarse al siguiente.
    await waitFor(() => expect(screen.queryByText(/📎 Sobre:/)).toBeNull());
  });

  it("no envía un mensaje vacío", async () => {
    mockApi.messages.mockResolvedValue({ unread: 0, data: [] });
    await render(<MessagesScreen />);
    await fireEvent.changeText(await screen.findByTestId("mensaje"), "   ");
    await fireEvent.press(screen.getByTestId("enviar"));
    expect(mockApi.sendMessage).not.toHaveBeenCalled();
  });

  it("si el envío falla lo dice y no borra lo escrito", async () => {
    mockApi.messages.mockResolvedValue({ unread: 0, data: [] });
    mockApi.sendMessage.mockRejectedValue(Object.assign(new Error("Sin conexión"), { status: 0 }));
    await render(<MessagesScreen />);
    await fireEvent.changeText(await screen.findByTestId("mensaje"), "hola");
    await fireEvent.press(screen.getByTestId("enviar"));

    expect(await screen.findByTestId("mensajes-error")).toBeTruthy();
    expect(screen.getByTestId("mensaje").props.value).toBe("hola");
  });
});

describe("Preguntar desde el estudio y desde la receta", () => {
  beforeEach(() => jest.resetAllMocks());

  it("el estudio lleva a mensajes con el ECG como referencia", async () => {
    mockApi.study.mockResolvedValue({ id: "s1", created_at: "2026-09-14T15:00:00Z", status: "validado" });
    const navigate = jest.fn();
    await render(<StudyDetailScreen id="s1" navigate={navigate} />);

    await fireEvent.press(await screen.findByTestId("preguntar-estudio"));
    expect(navigate).toHaveBeenCalledWith("messages", {
      anchor: { kind: "study", id: "s1", label: expect.stringMatching(/^ECG del /) },
    });
  });

  it("la receta lleva a mensajes con la receta como referencia", async () => {
    const navigate = jest.fn();
    const rx = { id: "r1", created_at: "2026-09-10T15:00:00Z", status: "signed", items: [] };
    await render(<PrescriptionDetailScreen prescription={rx} navigate={navigate} />);

    await fireEvent.press(screen.getByTestId("preguntar-receta"));
    expect(navigate).toHaveBeenCalledWith("messages", {
      anchor: { kind: "prescription", id: "r1", label: expect.stringMatching(/^Receta del /) },
    });
  });
});
