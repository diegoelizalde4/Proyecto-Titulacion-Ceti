import { useEffect, useRef, useState, type ChangeEvent, type FormEvent } from "react";
import { api, ApiError } from "../api";
import { initials } from "../format";

function toForm(p: any) {
  return {
    full_name: p.full_name ?? "",
    email: p.email ?? "",
    phone: p.phone ?? "",
    emergency_phone: p.emergency_phone ?? "",
    specialty: p.specialty ?? "",
    license_number: p.license_number ?? "",
    clinic_address: p.clinic_address ?? "",
  };
}
type ProfileForm = ReturnType<typeof toForm>;

export function Profile() {
  const [profile, setProfile] = useState<any>(null);
  const [form, setForm] = useState<ProfileForm | null>(null);
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [notice, setNotice] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [photoBusy, setPhotoBusy] = useState(false);
  const photoRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    api.doctorProfile().then((p) => { setProfile(p); setForm(toForm(p)); })
      .catch(() => setNotice({ ok: false, text: "No se pudo cargar tu perfil." }));
  }, []);

  if (!profile || !form) return notice ? <div className="alert alert-error">{notice.text}</div> : <p className="muted">Cargando…</p>;

  const bind = (key: keyof ProfileForm) => ({
    value: form[key],
    onChange: (e: ChangeEvent<HTMLInputElement>) => setForm({ ...form, [key]: e.target.value }),
  });

  function applied(p: any, text: string) {
    setProfile(p); setForm(toForm(p));
    setNotice({ ok: true, text });
    window.dispatchEvent(new Event("profile-updated"));
  }

  async function save(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setErrors({}); setNotice(null);
    try {
      applied(await api.updateDoctorProfile(form), "Perfil actualizado.");
    } catch (err) {
      const apiError = err as ApiError;
      setErrors(apiError.errors ?? {});
      setNotice({ ok: false, text: apiError.message || "No se pudo guardar el perfil." });
    } finally { setBusy(false); }
  }

  async function uploadPhoto(file: File) {
    setPhotoBusy(true); setNotice(null);
    try {
      applied(await api.uploadDoctorPhoto(file), "Foto de perfil actualizada.");
    } catch (err: any) {
      setNotice({ ok: false, text: err.message ?? "No se pudo subir la foto." });
    } finally { setPhotoBusy(false); }
  }

  const err = (key: string) => errors[key]?.[0] && <div className="field-error">{errors[key][0]}</div>;

  return (
    <div>
      <h1>Mi perfil</h1>
      <div style={{ display: "grid", gridTemplateColumns: "minmax(220px, 1fr) minmax(0, 2.2fr)", gap: 16, alignItems: "start" }}>
        <div className="card" style={{ textAlign: "center" }}>
          {profile.photo_url
            ? <img src={profile.photo_url} alt="Foto de perfil" className="avatar" style={{ width: 128, height: 128 }} />
            : <span className="avatar" style={{ width: 128, height: 128, fontSize: 40 }}>{initials(profile.full_name)}</span>}
          <h3 style={{ marginBottom: 2 }}>{profile.full_name}</h3>
          <div className="muted small">{profile.specialty || "Especialidad sin definir"}</div>
          {profile.license_number && <div className="muted small">Cédula {profile.license_number}</div>}
          <button className="btn btn-ghost" style={{ marginTop: 14 }} disabled={photoBusy}
            onClick={() => photoRef.current?.click()}>{photoBusy ? "Subiendo…" : "Cambiar foto"}</button>
          <input ref={photoRef} type="file" hidden accept="image/jpeg,image/png,image/webp"
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (file) uploadPhoto(file);
            }} />
          <div className="muted" style={{ fontSize: 12, marginTop: 6 }}>JPG, PNG o WebP de hasta 5 MB.</div>
        </div>

        <form className="card" onSubmit={save} noValidate>
          <h3 style={{ marginTop: 0 }}>Información</h3>
          {notice && <div className={`alert ${notice.ok ? "alert-success" : "alert-error"}`} style={{ marginBottom: 12 }}>{notice.text}</div>}
          <div className="form-grid">
            <div>
              <label className="label">Nombre completo</label>
              <input className="input" {...bind("full_name")} />{err("full_name")}
            </div>
            <div>
              <label className="label">Correo</label>
              <input className="input" type="email" {...bind("email")} />
              {err("email") || <div className="muted" style={{ fontSize: 12, marginTop: 4 }}>Es el correo con el que inicias sesión.</div>}
            </div>
            <div>
              <label className="label">Teléfono</label>
              <input className="input" type="tel" placeholder="33 1234 5678" {...bind("phone")} />{err("phone")}
            </div>
            <div>
              <label className="label">Número de emergencia</label>
              <input className="input" type="tel" {...bind("emergency_phone")} />{err("emergency_phone")}
            </div>
            <div>
              <label className="label">Especialidad</label>
              <input className="input" placeholder="Cardiología" {...bind("specialty")} />{err("specialty")}
            </div>
            <div>
              <label className="label">Cédula profesional</label>
              <input className="input" inputMode="numeric" maxLength={8} {...bind("license_number")} />{err("license_number")}
            </div>
            <div style={{ gridColumn: "1 / -1" }}>
              <label className="label">Dirección del consultorio</label>
              <input className="input" {...bind("clinic_address")} />{err("clinic_address")}
            </div>
          </div>
          <button className="btn btn-primary" style={{ marginTop: 16 }} disabled={busy}>
            {busy ? "Guardando…" : "Guardar cambios"}
          </button>
        </form>
      </div>
    </div>
  );
}
