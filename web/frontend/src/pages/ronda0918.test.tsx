// Ronda del 2026-09-18 (2): confirmación propia al cancelar citas (no la del
// navegador), transferencia del paciente, anuncios del administrador y la
// cuadrícula que ubicó la IA.
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { vi, beforeEach, describe, it, expect } from "vitest";
import { Providers, TEST_DOCTOR } from "../test/providers";

vi.mock("../api", () => ({
  api: {
    appointments: vi.fn(), patients: vi.fn(), schedule: vi.fn(), saveSchedule: vi.fn(),
    createAppointment: vi.fn(), cancelAppointment: vi.fn(),
    patient: vi.fn(), notes: vi.fn(), files: vi.fn(), prescriptions: vi.fn(), medications: vi.fn(),
    doctorDirectory: vi.fn(), transferPatient: vi.fn(),
    study: vi.fn(), validate: vi.fn(), categories: vi.fn(),
    admin: { announcements: vi.fn(), createAnnouncement: vi.fn(), uploadAnnouncementImage: vi.fn() },
  },
}));

import { api } from "../api";
import { localDate } from "../format";
import { Calendar } from "./Calendar";
import { Record } from "./Record";
import { Study } from "./Study";
import { Announcements } from "./admin/Announcements";

const m = api as any;

beforeEach(() => {
  vi.clearAllMocks();
  m.categories.mockResolvedValue([]);
});

describe("Cancelar una cita", () => {
  beforeEach(() => {
    const today = localDate(new Date());
    m.appointments.mockResolvedValue([{ id: "a1", patient_name: "María López", starts_at: `${today}T16:00:00.000Z`,
      ends_at: `${today}T16:30:00.000Z`, status: "confirmada", created_by: "patient", reason: "Control" }]);
    m.patients.mockResolvedValue({ data: [] });
    m.schedule.mockResolvedValue({ doctor_id: "d1", slot_minutes: 30, blocks: [] });
  });

  it("pregunta con el diálogo de la plataforma, no con el del navegador, y confirma con un aviso", async () => {
    const nativo = vi.spyOn(window, "confirm");
    m.cancelAppointment.mockResolvedValue({ id: "a1", status: "cancelada" });
    render(<MemoryRouter><Calendar /></MemoryRouter>, { wrapper: Providers });

    await userEvent.click(await screen.findByRole("button", { name: /^Cancelar la cita de María López/ }));
    const dialogo = screen.getByRole("alertdialog", { name: "¿Cancelar la cita?" });
    expect(within(dialogo).getByText("María López")).toBeInTheDocument();
    expect(nativo).not.toHaveBeenCalled();

    // «No» no cancela nada.
    await userEvent.click(within(dialogo).getByRole("button", { name: "No, mantenerla" }));
    expect(m.cancelAppointment).not.toHaveBeenCalled();

    await userEvent.click(screen.getByRole("button", { name: /^Cancelar la cita de María López/ }));
    await userEvent.click(within(screen.getByRole("alertdialog")).getByRole("button", { name: "Cancelar cita" }));
    expect(m.cancelAppointment).toHaveBeenCalledWith("a1");
    expect(await screen.findByText(/Cita de María López cancelada/)).toBeInTheDocument();
  });

  it("si el servidor falla lo dice, en vez de callarlo", async () => {
    m.cancelAppointment.mockRejectedValue(new Error("Sin acceso a esta cita."));
    render(<MemoryRouter><Calendar /></MemoryRouter>, { wrapper: Providers });
    await userEvent.click(await screen.findByRole("button", { name: /^Cancelar la cita de María López/ }));
    await userEvent.click(within(screen.getByRole("alertdialog")).getByRole("button", { name: "Cancelar cita" }));
    expect(await screen.findByText("Sin acceso a esta cita.")).toBeInTheDocument();
  });
});

describe("Transferir al paciente", () => {
  const PATIENT = {
    id: "p1", full_name: "María López", record_number: "EXP-001023", age: 58, sex: "F", studies: [],
    allergies: [], background: [], family_history: [], current_medications: [],
    doctors: [{ doctor_id: TEST_DOCTOR.id, full_name: TEST_DOCTOR.full_name, is_principal: true }],
  };
  const renderRecord = () => render(
    <MemoryRouter initialEntries={["/pacientes/p1"]}>
      <Routes>
        <Route path="/pacientes/:id" element={<Record />} />
        <Route path="/pacientes" element={<p>Lista de pacientes</p>} />
      </Routes>
    </MemoryRouter>, { wrapper: Providers });

  beforeEach(() => {
    m.notes.mockResolvedValue([]); m.files.mockResolvedValue([]); m.prescriptions.mockResolvedValue([]);
    m.doctorDirectory.mockResolvedValue([{ id: "d2", full_name: "Dra. Ana Ruiz", specialty: "Cardiología" }]);
  });

  it("sólo el titular ve el botón", async () => {
    m.patient.mockResolvedValue({ ...PATIENT, doctors: [
      { doctor_id: "otro", full_name: "Dra. Ana Ruiz", is_principal: true },
      { doctor_id: TEST_DOCTOR.id, full_name: TEST_DOCTOR.full_name, is_principal: false }] });
    renderRecord();
    expect(await screen.findByText(/tienes acceso compartido/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Transferir paciente/ })).not.toBeInTheDocument();
  });

  it("elige médico, conserva acceso por defecto y avisa", async () => {
    m.patient.mockResolvedValue(PATIENT);
    m.transferPatient.mockResolvedValue({ still_has_access: true });
    renderRecord();
    await userEvent.click(await screen.findByRole("button", { name: /Transferir paciente/ }));
    const dialogo = screen.getByRole("dialog", { name: /Transferir a María López/ });
    expect(await within(dialogo).findByRole("option", { name: /Dra. Ana Ruiz · Cardiología/ })).toBeInTheDocument();
    await userEvent.type(within(dialogo).getByLabelText(/Motivo/), "Cambio de turno");
    await userEvent.click(within(dialogo).getByRole("button", { name: "Transferir" }));
    expect(m.transferPatient).toHaveBeenCalledWith("p1", { to_doctor_id: "d2", keep_access: true, reason: "Cambio de turno" });
    expect(await screen.findByText(/ahora está a cargo de Dra. Ana Ruiz/)).toBeInTheDocument();
  });

  it("sin conservar acceso, regresa a la lista de pacientes", async () => {
    m.patient.mockResolvedValue(PATIENT);
    m.transferPatient.mockResolvedValue({ still_has_access: false });
    renderRecord();
    await userEvent.click(await screen.findByRole("button", { name: /Transferir paciente/ }));
    await screen.findByRole("option", { name: /Dra. Ana Ruiz/ });
    await userEvent.click(screen.getByRole("checkbox", { name: /Conservar acceso/ }));
    expect(screen.getByText(/Dejarás de ver este expediente/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Transferir" }));
    expect(await screen.findByText("Lista de pacientes")).toBeInTheDocument();
  });
});

describe("Anuncios del administrador", () => {
  it("redacta un mensaje extendido con enlace, lo previsualiza y pide confirmación antes de publicar", async () => {
    m.admin.announcements.mockResolvedValue([]);
    m.admin.createAnnouncement.mockResolvedValue({ id: "x", recipients: 12 });
    render(<Announcements />, { wrapper: Providers });

    await userEvent.selectOptions(screen.getByLabelText("Tipo"), "promocion");
    await userEvent.type(screen.getByLabelText(/^Título/), "Chequeo cardiológico");
    await userEvent.type(screen.getByLabelText(/^Resumen/), "20 % de descuento este mes.");
    await userEvent.click(screen.getByRole("checkbox", { name: /Mensaje extendido/ }));
    await userEvent.type(screen.getByLabelText("Texto"), "Agenda desde la app.");
    await userEvent.click(screen.getByRole("button", { name: "+ Agregar enlace" }));
    await userEvent.type(screen.getByLabelText("Texto del enlace 1"), "Más información");
    await userEvent.type(screen.getByLabelText("Dirección del enlace 1"), "https://example.com/promo");

    // La vista previa ya muestra el botón del enlace.
    expect(screen.getByRole("link", { name: "Más información" })).toHaveAttribute("href", "https://example.com/promo");

    await userEvent.click(screen.getByRole("button", { name: "Publicar" }));
    expect(screen.getByRole("alertdialog", { name: "¿Publicar el anuncio?" })).toBeInTheDocument();
    expect(m.admin.createAnnouncement).not.toHaveBeenCalled();
    await userEvent.click(within(screen.getByRole("alertdialog")).getByRole("button", { name: "Publicar" }));

    expect(m.admin.createAnnouncement).toHaveBeenCalledWith(expect.objectContaining({
      kind: "promocion", audience: "todos", title: "Chequeo cardiológico", body: "Agenda desde la app.",
      links: [{ label: "Más información", url: "https://example.com/promo" }],
    }));
    expect(await screen.findByText(/12 personas lo recibieron/)).toBeInTheDocument();
  });
});

describe("Cuadrícula que ubicó la IA", () => {
  const STUDY = {
    id: "s1", patient_id: "p1", image_url: "/ecg.jpg", status: "prediagnosticado", created_at: "2026-09-18T10:00:00Z",
    prediction: { model_version: "1.1.0", predicted_class: "PMI", confidence: { PMI: 0.7, HB: 0.2, MI: 0.05, Normal: 0.05 },
      anomalies: [], quality: { is_ecg: true, grid: "marco" },
      visuals: { overlay: "/o.jpg", waveforms: "/w.jpg", grid: "/g.jpg" } },
  };
  const renderStudy = () => render(
    <MemoryRouter initialEntries={["/estudios/s1"]}>
      <Routes><Route path="/estudios/:id" element={<Study />} /></Routes>
    </MemoryRouter>, { wrapper: Providers });

  it("con una foto enderezada muestra la pestaña «Cuadrícula ubicada»", async () => {
    m.study.mockResolvedValue(STUDY);
    renderStudy();
    await userEvent.click(await screen.findByRole("tab", { name: /Cuadrícula ubicada/ }));
    expect(screen.getByRole("img", { name: "Cuadrícula ubicada" })).toHaveAttribute("src", "/g.jpg");
    expect(screen.queryByText(/no pudo ubicar la cuadrícula/)).not.toBeInTheDocument();
  });

  it("si no la ubicó, avisa al médico que revise las derivaciones", async () => {
    m.study.mockResolvedValue({ ...STUDY, prediction: { ...STUDY.prediction, quality: { is_ecg: true, grid: "estimada" },
      visuals: { overlay: "/o.jpg", waveforms: "/w.jpg" } } });
    renderStudy();
    expect(await screen.findByText(/no pudo ubicar la cuadrícula/)).toBeInTheDocument();
    expect(screen.queryByRole("tab", { name: /Cuadrícula ubicada/ })).not.toBeInTheDocument();
  });
});
