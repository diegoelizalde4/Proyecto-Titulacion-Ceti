// Ronda del 2026-09-17: notificaciones, categorías al corregir, medicamento «Otro»,
// médico que receta, panel analítico, galería y zoom del estudio, y administración.
import { fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { Providers } from "../test/providers";
import { vi, beforeEach, describe, it, expect } from "vitest";

vi.mock("../api", () => ({
  api: {
    notifications: vi.fn(), readNotification: vi.fn(), readAllNotifications: vi.fn(),
    deleteNotification: vi.fn(), clearNotifications: vi.fn(), reanalyzeStudy: vi.fn(),
    categories: vi.fn(), createCategory: vi.fn(), study: vi.fn(), validate: vi.fn(),
    prescriptions: vi.fn(), medications: vi.fn(), createPrescription: vi.fn(), signPrescription: vi.fn(),
    dashboardStats: vi.fn(), appointments: vi.fn(),
    admin: { doctors: vi.fn(), createDoctor: vi.fn(), patients: vi.fn(), addDoctor: vi.fn(), removeDoctor: vi.fn(), audit: vi.fn() },
  },
}));

import { api } from "../api";
import { Notifications } from "../components/Layout";
import { Study } from "./Study";
import { Prescriptions } from "./record/Prescriptions";
import { Dashboard } from "./Dashboard";
import { Admin } from "./Admin";

const m = api as any;

beforeEach(() => {
  vi.clearAllMocks();
  m.categories.mockResolvedValue([
    { key: "MI", label: "Infarto de miocardio (MI)", builtin: true },
    { key: "Normal", label: "Normal", builtin: true },
    { key: "bloqueo-av", label: "Bloqueo AV", builtin: false },
  ]);
});

describe("Notificaciones", () => {
  it("muestra el contador, abre la lista y al abrir una la quita de la campana", async () => {
    m.notifications.mockResolvedValue({ unread: 1, data: [
      { id: "n1", type: "study_uploaded", title: "Nuevo estudio de ECG", body: "María subió un electrocardiograma.",
        link: "/estudios/s9", created_at: "2026-09-17T10:00:00Z", read_at: null },
    ] });
    m.deleteNotification.mockResolvedValue(undefined);
    render(
      <MemoryRouter initialEntries={["/"]}>
        <Routes>
          <Route path="/" element={<Notifications />} />
          <Route path="/estudios/:id" element={<p>Página del estudio</p>} />
        </Routes>
      </MemoryRouter>,
    );
    const bell = await screen.findByRole("button", { name: /1 sin leer/ });
    await userEvent.click(bell);
    await userEvent.click(screen.getByRole("button", { name: /^Nuevo estudio de ECG/ }));
    expect(m.deleteNotification).toHaveBeenCalledWith("n1");
    expect(await screen.findByText("Página del estudio")).toBeInTheDocument();
  });

  it("«Limpiar todas» vacía la campana y la × quita una sin abrirla", async () => {
    const lista = [
      { id: "n1", type: "message", title: "Mensaje de un paciente", body: "…", link: "/pacientes/p1",
        created_at: "2026-09-17T10:00:00Z", read_at: null },
      { id: "n2", type: "study_uploaded", title: "Nuevo estudio de ECG", body: "…", link: "/estudios/s9",
        created_at: "2026-09-17T09:00:00Z", read_at: null },
    ];
    m.notifications.mockResolvedValue({ unread: 2, data: lista });
    m.deleteNotification.mockResolvedValue(undefined);
    m.clearNotifications.mockResolvedValue(undefined);
    render(<MemoryRouter><Notifications /></MemoryRouter>);
    await userEvent.click(await screen.findByRole("button", { name: /2 sin leer/ }));

    m.notifications.mockResolvedValue({ unread: 1, data: [lista[1]] });
    await userEvent.click(screen.getByRole("button", { name: "Quitar: Mensaje de un paciente" }));
    expect(m.deleteNotification).toHaveBeenCalledWith("n1");
    expect(screen.queryByText("Mensaje de un paciente")).not.toBeInTheDocument();
    expect(screen.getByText("Nuevo estudio de ECG")).toBeInTheDocument();

    m.notifications.mockResolvedValue({ unread: 0, data: [] });
    await userEvent.click(screen.getByRole("button", { name: "Limpiar todas" }));
    expect(m.clearNotifications).toHaveBeenCalled();
    expect(await screen.findByText("Sin notificaciones.")).toBeInTheDocument();
  });
});

const STUDY = {
  id: "s1", patient_id: "p1", image_url: "/ecg.jpg", status: "prediagnosticado", created_at: "2026-09-17T10:00:00Z",
  prediction: {
    model_version: "1.1.0", predicted_class: "MI", confidence: { MI: 0.9, HB: 0.05, PMI: 0.03, Normal: 0.02 },
    anomalies: [{ lead: "V2", label: "Desnivel ST", z: 3.4, value: 0.3, normal_mean: 0.1, normal_std: 0.05,
      direction: "alta", bbox: [10, 10, 100, 50] }],
    visuals: { overlay: "/api/studies/s1/visuals/overlay?t=a", calibration: "/api/studies/s1/visuals/calibration?t=b",
      waveforms: "/api/studies/s1/visuals/waveforms?t=c" },
  },
};

function renderStudy() {
  return render(
    <MemoryRouter initialEntries={["/estudios/s1"]}>
      <Routes><Route path="/estudios/:id" element={<Study />} /></Routes>
    </MemoryRouter>,
    { wrapper: Providers },
  );
}

describe("Estudio", () => {
  it("la señal se explica con las imágenes de ESTE estudio, no con ejemplos", async () => {
    m.study.mockResolvedValue(STUDY);
    renderStudy();
    expect(await screen.findByRole("heading", { name: "¿Cómo se obtuvo la señal de este estudio?" })).toBeInTheDocument();
    expect(screen.getByAltText("2. Hoja y derivaciones")).toHaveAttribute("src", STUDY.prediction.visuals.overlay);
    expect(screen.getByAltText("3. Calibración física")).toHaveAttribute("src", STUDY.prediction.visuals.calibration);
    expect(screen.queryByText(/ejemplo de referencia/)).not.toBeInTheDocument();
  });

  it("la galería cambia a la señal extraída", async () => {
    m.study.mockResolvedValue(STUDY);
    renderStudy();
    await userEvent.click(await screen.findByRole("tab", { name: /Señal extraída/ }));
    expect(screen.getByRole("heading", { name: "Señal extraída" })).toBeInTheDocument();
  });

  it("pulsar un recuadro abre el zoom de esa zona; Esc lo cierra", async () => {
    m.study.mockResolvedValue(STUDY);
    renderStudy();
    const img = await screen.findByAltText("ECG");
    Object.defineProperty(img, "naturalWidth", { value: 1000 });
    Object.defineProperty(img, "naturalHeight", { value: 500 });
    fireEvent.load(img);
    await userEvent.click(await screen.findByRole("button", { name: "Ampliar V2: Desnivel ST" }));
    const zoom = screen.getByRole("dialog", { name: /Zona ampliada: derivación V2/ });
    expect(zoom.textContent).toMatch(/valor 0\.3 mV \(alta\)/);
    await userEvent.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("un estudio sin imágenes propias lo avisa y usa referencias", async () => {
    m.study.mockResolvedValue({ ...STUDY, prediction: { ...STUDY.prediction, visuals: {} } });
    renderStudy();
    expect(await screen.findByText(/muestran un ejemplo de referencia/)).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: /Señal extraída/ })).toBeDisabled();
  });

  it("agrega una categoría nueva y corrige el estudio con ella", async () => {
    m.study.mockResolvedValue(STUDY);
    m.createCategory.mockResolvedValue({ key: "fibrilacion-auricular", label: "Fibrilación auricular", builtin: false });
    m.validate.mockResolvedValue({});
    renderStudy();
    const select = await screen.findByRole("combobox", { name: "Clase corregida" });
    await screen.findByRole("option", { name: "Bloqueo AV" });
    await userEvent.selectOptions(select, "__nueva");
    await userEvent.type(screen.getByLabelText("Nombre de la nueva categoría"), "Fibrilación auricular");
    await userEvent.click(screen.getByRole("button", { name: "Agregar" }));
    expect(m.createCategory).toHaveBeenCalledWith("Fibrilación auricular");
    expect(select).toHaveValue("fibrilacion-auricular");
    await userEvent.click(screen.getByRole("button", { name: "Corregir a esta clase" }));
    // Con una categoría agregada se abre la ventana para marcar dónde se vio.
    expect(m.validate).not.toHaveBeenCalled();
    const ventana = screen.getByRole("dialog", { name: /En qué derivación viste el hallazgo/ });
    const confirmar = within(ventana).getByRole("button", { name: /^Corregir con/ });
    expect(confirmar).toBeDisabled();
    await userEvent.click(within(ventana).getByRole("button", { name: "V2" }));
    await userEvent.click(within(ventana).getByRole("button", { name: "V3" }));
    await userEvent.click(within(ventana).getByRole("button", { name: "Corregir con V2, V3" }));
    expect(m.validate).toHaveBeenCalledWith("s1",
      { action: "correct", corrected_class: "fibrilacion-auricular", leads: ["V2", "V3"] });
  });

  it("una clase del modelo se corrige sin abrir la ventana", async () => {
    m.study.mockResolvedValue(STUDY);
    m.validate.mockResolvedValue({});
    renderStudy();
    const select = await screen.findByRole("combobox", { name: "Clase corregida" });
    await screen.findByRole("option", { name: "Normal" });
    await userEvent.selectOptions(select, "Normal");
    await userEvent.click(screen.getByRole("button", { name: "Corregir a esta clase" }));
    expect(m.validate).toHaveBeenCalledWith("s1", { action: "correct", corrected_class: "Normal" });
  });
});

describe("Recetas", () => {
  const PATIENT = { id: "p1", full_name: "María López", studies: [] };

  it("muestra quién recetó y el nombre de un medicamento «Otro»", async () => {
    m.medications.mockResolvedValue([{ key: "0501", name: "Losartán", presentation: "Tableta 50 mg" },
      { key: "OTRO", name: "Otro medicamento", presentation: "Fuera del cuadro básico" }]);
    m.prescriptions.mockResolvedValue([{ id: "r1", status: "signed", signed_at: "2026-09-17T11:00:00Z",
      created_at: "2026-09-17T10:00:00Z", doctor_name: "Dra. Laura Méndez",
      items: [{ medication_key: "OTRO", medication_name: "Ivabradina 5 mg", dose: "1", frequency: "c/12 h", route: "Oral", duration: "30 días" }] }]);
    render(<Prescriptions patient={PATIENT} studyId={null} />);
    expect(await screen.findByText("Recetó: Dra. Laura Méndez")).toBeInTheDocument();
    expect(screen.getByText(/Ivabradina 5 mg \(fuera del cuadro básico\)/)).toBeInTheDocument();
  });

  it("con «Otro» pide el nombre antes de guardar y lo envía", async () => {
    m.medications.mockResolvedValue([{ key: "OTRO", name: "Otro medicamento", presentation: "—" }]);
    m.prescriptions.mockResolvedValue([]);
    m.createPrescription.mockResolvedValue({ id: "r2" });
    render(<Prescriptions patient={PATIENT} studyId={null} />);
    await userEvent.click(await screen.findByRole("button", { name: "Nueva receta" }));
    await userEvent.selectOptions(screen.getByLabelText("Medicamento"), "OTRO");
    await userEvent.type(screen.getByPlaceholderText("Dosis"), "1 tableta");
    await userEvent.type(screen.getByPlaceholderText("Frecuencia"), "c/12 h");
    await userEvent.type(screen.getByPlaceholderText("Duración"), "30 días");
    const guardar = screen.getByRole("button", { name: "Guardar y firmar" });
    expect(guardar).toBeDisabled();
    await userEvent.type(screen.getByLabelText("Nombre del medicamento"), "Ivabradina 5 mg");
    await userEvent.click(guardar);
    expect(m.createPrescription).toHaveBeenCalledWith(expect.objectContaining({
      items: [expect.objectContaining({ medication_key: "OTRO", medication_name: "Ivabradina 5 mg" })],
    }));
  });
});

describe("Panel analítico", () => {
  it("muestra indicadores, diagnósticos por mes con tabla y la cola de riesgo", async () => {
    m.appointments.mockResolvedValue([]);
    m.dashboardStats.mockResolvedValue({
      totals: { patients: 3, studies: 5, pending_validation: 2, validated: 3, studies_last_30_days: 4 },
      by_month: [{ month: "2026-08", label: "ago 26", MI: 1, HB: 0, PMI: 0, Normal: 1, Otra: 0, total: 2 },
        { month: "2026-09", label: "sep 26", MI: 2, HB: 0, PMI: 0, Normal: 0, Otra: 1, total: 3 }],
      distribution: {}, concordance: { authorize: 2, correct: 1, deny: 0, agreement_rate: 2 / 3,
        top_corrections: [{ pair: "Normal → Bloqueo AV", count: 1 }] },
      validation_hours: { median: 3, p90: 20 },
      confidence_histogram: [{ label: "≥ 90 %", count: 4 }], anomaly_leads: [{ lead: "V2", count: 3 }],
      risk_queue: [{ patient_id: "p1", full_name: "María López", record_number: "EXP-1", last_result: "MI",
        pending_studies: 1, oldest_pending_at: "2026-09-17T10:00:00Z", study_id: "s1" }],
    });
    render(<MemoryRouter><Dashboard /></MemoryRouter>);
    const tile = (await screen.findByText("Concordancia IA–médico")).closest(".tile") as HTMLElement;
    expect(within(tile).getByText("67 %")).toBeInTheDocument();
    expect(screen.getByText("Normal → Bloqueo AV")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /María López/ })).toHaveAttribute("href", "/estudios/s1");
    await userEvent.click(screen.getByRole("button", { name: "Ver tabla" }));
    const fila = screen.getByRole("row", { name: /sep 26/ });
    expect(within(fila).getAllByRole("cell").map((c) => c.textContent)).toEqual(["sep 26", "2", "0", "0", "0", "1", "3"]);
    await userEvent.click(screen.getByRole("button", { name: "12 meses" }));
    expect(m.dashboardStats).toHaveBeenLastCalledWith(12);
  });
});

describe("Administración", () => {
  it("da de alta un médico y muestra los errores del servidor por campo", async () => {
    m.admin.doctors.mockResolvedValue([{ id: "d1", full_name: "Dr. Diego Elizalde", email: "diego@x.mx", specialty: "Cardiología",
      license_number: null, active: true, has_authenticator: true, principal_patients: 3, shared_patients: 0 }]);
    const err: any = new Error("Datos inválidos.");
    err.errors = { password: ["Debe incluir números."] };
    m.admin.createDoctor.mockRejectedValueOnce(err).mockResolvedValueOnce({ id: "d2" });
    render(<MemoryRouter><Admin /></MemoryRouter>, { wrapper: Providers });
    await userEvent.click(await screen.findByRole("button", { name: "Nuevo médico" }));
    const dialog = screen.getByRole("dialog", { name: "Nuevo médico" });
    await userEvent.type(within(dialog).getByLabelText(/Nombre completo/), "Dra. Laura Méndez");
    await userEvent.type(within(dialog).getByLabelText(/Correo/), "laura@x.mx");
    await userEvent.type(within(dialog).getByLabelText(/^Contraseña de acceso/), "sinnumeros");
    await userEvent.type(within(dialog).getByLabelText(/^Contraseña de firma/), "Firma2026xyz");
    await userEvent.type(within(dialog).getByLabelText(/^Confirmar contraseña de firma/), "Firma2026xyz");

    // Sin confirmar (o mal confirmada) no se envía nada al servidor.
    await userEvent.type(within(dialog).getByLabelText(/^Confirmar contraseña de acceso/), "sinnumero");
    await userEvent.click(within(dialog).getByRole("button", { name: "Guardar" }));
    expect(await within(dialog).findByText(/no coincide con la contraseña de acceso/)).toBeInTheDocument();
    expect(m.admin.createDoctor).not.toHaveBeenCalled();

    // El ojito deja revisar lo que se escribió.
    const campo = within(dialog).getByLabelText(/^Confirmar contraseña de acceso/) as HTMLInputElement;
    expect(campo.type).toBe("password");
    const ojitos = within(dialog).getAllByRole("button", { name: "Mostrar contraseña" });
    expect(ojitos).toHaveLength(4);
    await userEvent.click(ojitos[1]);
    expect(campo.type).toBe("text");
    expect(campo.value).toBe("sinnumero");
    await userEvent.type(campo, "s");

    await userEvent.click(within(dialog).getByRole("button", { name: "Guardar" }));
    expect(await within(dialog).findByText("Debe incluir números.")).toBeInTheDocument();
    // Al servidor no viajan las confirmaciones.
    expect(m.admin.createDoctor.mock.calls[0][0]).not.toHaveProperty("password_confirm");
    await userEvent.click(within(dialog).getByRole("button", { name: "Guardar" }));
    expect(await screen.findByText(/Alta registrada: Dra. Laura Méndez/)).toBeInTheDocument();
  });

  it("comparte un paciente con otro médico y quita el acceso", async () => {
    m.admin.doctors.mockResolvedValue([
      { id: "d1", full_name: "Dr. Diego", active: true, principal_patients: 1, shared_patients: 0 },
      { id: "d2", full_name: "Dra. Laura", active: true, principal_patients: 0, shared_patients: 0 },
    ]);
    m.admin.patients.mockResolvedValue([{ id: "p1", full_name: "María López", record_number: "EXP-1",
      doctors: [{ doctor_id: "d1", full_name: "Dr. Diego", is_principal: true }] }]);
    m.admin.addDoctor.mockResolvedValue([{ doctor_id: "d1", full_name: "Dr. Diego", is_principal: true },
      { doctor_id: "d2", full_name: "Dra. Laura", is_principal: false }]);
    m.admin.removeDoctor.mockResolvedValue([{ doctor_id: "d1", full_name: "Dr. Diego", is_principal: true }]);
    render(<MemoryRouter><Admin /></MemoryRouter>, { wrapper: Providers });
    await userEvent.click(await screen.findByRole("tab", { name: "Pacientes y acceso" }));
    await userEvent.selectOptions(await screen.findByLabelText("Compartir María López con"), "d2");
    expect(m.admin.addDoctor).toHaveBeenCalledWith("p1", "d2");
    await userEvent.click(await screen.findByRole("button", { name: "Quitar acceso a Dra. Laura" }));
    expect(m.admin.removeDoctor).toHaveBeenCalledWith("p1", "d2");
    expect(screen.queryByRole("button", { name: "Quitar acceso a Dr. Diego" })).not.toBeInTheDocument();
  });
});
