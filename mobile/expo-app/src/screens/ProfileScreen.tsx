// Perfil del paciente.
//
// Puede corregir lo que sólo él sabe al día: su teléfono, a quién llamar en una
// emergencia y sus alergias. Nombre, fecha de nacimiento y antecedentes los
// mantiene su médico (vienen del expediente). Un cambio de alergias le llega al
// médico como aviso, porque cambia lo que se le puede recetar.
import { useEffect, useRef, useState } from "react";
import { View, Text, TextInput, TouchableOpacity, ScrollView, ActivityIndicator } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { useKeyboardOverlap } from "../useKeyboardOverlap";

interface Form {
  phone: string;
  emergency_contact_name: string;
  emergency_contact_relationship: string;
  emergency_contact_phone: string;
  allergies: string[];
}

const fromProfile = (p: any): Form => ({
  phone: p?.phone ?? "",
  emergency_contact_name: p?.emergency_contact_name ?? "",
  emergency_contact_relationship: p?.emergency_contact_relationship ?? "",
  emergency_contact_phone: p?.emergency_contact_phone ?? "",
  allergies: p?.allergies ?? [],
});

export function ProfileScreen({ user, onLogout }: { user: any; onLogout: () => void }) {
  const [profile, setProfile] = useState<any>(null);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState<Form>(fromProfile(null));
  const [nuevaAlergia, setNuevaAlergia] = useState("");
  const [errors, setErrors] = useState<Record<string, string[]>>({});
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [guardado, setGuardado] = useState(false);
  const raiz = useRef<View>(null);
  const tapado = useKeyboardOverlap(raiz);

  useEffect(() => { api.profile().then(setProfile).catch(() => {}); }, []);

  function editar() {
    setForm(fromProfile(profile)); setErrors({}); setError(""); setGuardado(false); setEditing(true);
  }

  function agregarAlergia() {
    const a = nuevaAlergia.trim();
    if (!a) return;
    if (!form.allergies.some((x) => x.toLowerCase() === a.toLowerCase()))
      setForm({ ...form, allergies: [...form.allergies, a] });
    setNuevaAlergia("");
  }

  async function guardar() {
    setSaving(true); setErrors({}); setError("");
    // Lo escrito en el campo de alergia sin pulsar «Agregar» también cuenta.
    const pendiente = nuevaAlergia.trim();
    const allergies = pendiente && !form.allergies.some((x) => x.toLowerCase() === pendiente.toLowerCase())
      ? [...form.allergies, pendiente] : form.allergies;
    try {
      const updated = await api.updateProfile({
        phone: form.phone.trim() || null,
        emergency_contact_name: form.emergency_contact_name.trim() || null,
        emergency_contact_relationship: form.emergency_contact_relationship.trim() || null,
        emergency_contact_phone: form.emergency_contact_phone.trim() || null,
        allergies,
      });
      setProfile(updated); setNuevaAlergia(""); setEditing(false); setGuardado(true);
    } catch (e: any) {
      setErrors(e?.errors ?? {});
      setError(e?.message ?? "No se pudieron guardar los cambios.");
    } finally { setSaving(false); }
  }

  const row = (label: string, value?: string | null) => (
    <View style={{ paddingVertical: 8, borderTopWidth: 1, borderTopColor: colors.border }}>
      <Text style={{ color: colors.text2, fontSize: 12 }}>{label}</Text>
      <Text style={{ color: colors.navy, fontSize: 15 }}>{value || "—"}</Text>
    </View>
  );

  const campo = (key: keyof Omit<Form, "allergies">, label: string, opts: { phone?: boolean; placeholder?: string } = {}) => (
    <View style={{ marginTop: 12 }}>
      <Text style={{ color: colors.text2, fontSize: 13, fontWeight: "600", marginBottom: 6 }}>{label}</Text>
      <TextInput testID={`perfil-${key}`} accessibilityLabel={label} value={form[key]}
        onChangeText={(v) => setForm({ ...form, [key]: v })}
        keyboardType={opts.phone ? "phone-pad" : "default"} placeholder={opts.placeholder}
        placeholderTextColor={colors.muted}
        style={[input, errors[key] ? { borderColor: colors.red } : null]} />
      {errors[key] ? <Text style={{ color: colors.red, fontSize: 12, marginTop: 4 }}>{errors[key][0]}</Text> : null}
    </View>
  );

  return (
    <View ref={raiz} style={{ flex: 1, backgroundColor: colors.bg, paddingBottom: tapado }}>
      <ScrollView contentContainerStyle={{ padding: 20 }} keyboardShouldPersistTaps="handled">
        <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy, marginBottom: 16 }}>Perfil</Text>
        {guardado && (
          <View testID="perfil-guardado" style={{ backgroundColor: colors.greenSoft, borderRadius: 10, padding: 12, marginBottom: 12 }}>
            <Text style={{ color: colors.green, fontWeight: "600" }}>Datos actualizados. Tu médico ya los ve en tu expediente.</Text>
          </View>
        )}

        <View style={card}>
          <Text style={{ fontSize: 18, fontWeight: "700", color: colors.navy }}>{user.full_name}</Text>
          <Text style={{ color: colors.text2, marginBottom: 8 }}>{user.email}</Text>
          {!profile ? <ActivityIndicator color={colors.blue} /> : !editing ? (
            <>
              {row("Expediente", profile.record_number)}
              {row("Edad", profile.age != null ? `${profile.age} años` : null)}
              {row("Teléfono", profile.phone)}
              {row("Contacto de emergencia", profile.emergency_contact_name
                ? `${profile.emergency_contact_name}${profile.emergency_contact_relationship ? ` (${profile.emergency_contact_relationship})` : ""}`
                  + `${profile.emergency_contact_phone ? ` · ${profile.emergency_contact_phone}` : ""}`
                : null)}
              {row("Alergias", profile.allergies?.length ? profile.allergies.join(", ") : "Ninguna registrada")}
              <TouchableOpacity testID="perfil-editar" accessibilityRole="button" onPress={editar}
                style={{ backgroundColor: colors.blueSoft, borderRadius: 12, padding: 14, alignItems: "center", marginTop: 12 }}>
                <Text style={{ color: colors.blue, fontWeight: "700", fontSize: 15 }}>Editar mis datos</Text>
              </TouchableOpacity>
              <Text style={{ color: colors.muted, marginTop: 10, fontSize: 12 }}>
                Tu nombre, fecha de nacimiento y antecedentes los actualiza tu médico.
              </Text>
            </>
          ) : (
            <View>
              {campo("phone", "Tu teléfono", { phone: true, placeholder: "33 1234 5678" })}
              <Text style={{ color: colors.navy, fontWeight: "800", marginTop: 18 }}>Contacto de emergencia</Text>
              {campo("emergency_contact_name", "Nombre")}
              {campo("emergency_contact_relationship", "Parentesco", { placeholder: "Hija, esposo, hermano…" })}
              {campo("emergency_contact_phone", "Teléfono del contacto", { phone: true })}

              <Text style={{ color: colors.navy, fontWeight: "800", marginTop: 18 }}>Alergias</Text>
              <Text style={{ color: colors.text2, fontSize: 12, marginTop: 2 }}>
                Medicamentos, alimentos u otras. Tu médico recibe un aviso si cambian.</Text>
              <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8, marginTop: 10 }}>
                {form.allergies.length === 0 && <Text style={{ color: colors.muted }}>Ninguna</Text>}
                {form.allergies.map((a) => (
                  <TouchableOpacity key={a} testID={`alergia-${a}`} accessibilityRole="button"
                    accessibilityLabel={`Quitar alergia ${a}`}
                    onPress={() => setForm({ ...form, allergies: form.allergies.filter((x) => x !== a) })}
                    style={{ flexDirection: "row", alignItems: "center", gap: 6, backgroundColor: colors.redSoft,
                      borderRadius: 999, paddingHorizontal: 12, paddingVertical: 8 }}>
                    <Text style={{ color: colors.red, fontWeight: "600" }}>{a}</Text>
                    <Text style={{ color: colors.red, fontWeight: "800" }}>✕</Text>
                  </TouchableOpacity>
                ))}
              </View>
              <View style={{ flexDirection: "row", gap: 8, marginTop: 10 }}>
                <TextInput testID="perfil-alergia-nueva" accessibilityLabel="Nueva alergia" value={nuevaAlergia}
                  onChangeText={setNuevaAlergia} onSubmitEditing={agregarAlergia} placeholder="Ej.: penicilina"
                  placeholderTextColor={colors.muted} returnKeyType="done" style={[input, { flex: 1 }]} />
                <TouchableOpacity testID="perfil-alergia-agregar" accessibilityRole="button" onPress={agregarAlergia}
                  style={{ backgroundColor: colors.blueSoft, borderRadius: 12, paddingHorizontal: 16, justifyContent: "center" }}>
                  <Text style={{ color: colors.blue, fontWeight: "700" }}>Agregar</Text>
                </TouchableOpacity>
              </View>
              {errors.allergies ? <Text style={{ color: colors.red, fontSize: 12, marginTop: 4 }}>{errors.allergies[0]}</Text> : null}

              {error ? <Text testID="perfil-error" style={{ color: colors.red, marginTop: 12 }}>{error}</Text> : null}
              <View style={{ flexDirection: "row", gap: 10, marginTop: 18 }}>
                <TouchableOpacity testID="perfil-cancelar" accessibilityRole="button" onPress={() => setEditing(false)}
                  style={{ flex: 1, borderRadius: 12, padding: 14, alignItems: "center", borderWidth: 1, borderColor: colors.border }}>
                  <Text style={{ color: colors.navy, fontWeight: "700" }}>Cancelar</Text>
                </TouchableOpacity>
                <TouchableOpacity testID="perfil-guardar" accessibilityRole="button" onPress={guardar} disabled={saving}
                  style={{ flex: 1, backgroundColor: colors.blue, borderRadius: 12, padding: 14, alignItems: "center", opacity: saving ? 0.6 : 1 }}>
                  <Text style={{ color: "#fff", fontWeight: "700" }}>{saving ? "Guardando…" : "Guardar"}</Text>
                </TouchableOpacity>
              </View>
            </View>
          )}
        </View>

        {!editing && (
          <TouchableOpacity testID="logout" onPress={onLogout}
            style={{ backgroundColor: colors.redSoft, borderRadius: 12, padding: 16, alignItems: "center" }}>
            <Text style={{ color: colors.red, fontWeight: "700", fontSize: 15 }}>Cerrar sesión</Text>
          </TouchableOpacity>
        )}
      </ScrollView>
    </View>
  );
}

const card = { backgroundColor: "#fff", borderRadius: 14, padding: 16, borderWidth: 1, borderColor: colors.border, marginBottom: 16 };
const input = {
  borderWidth: 1, borderColor: colors.border, borderRadius: 12, paddingHorizontal: 12, paddingVertical: 11,
  color: colors.text, fontSize: 15, backgroundColor: "#fff",
};
