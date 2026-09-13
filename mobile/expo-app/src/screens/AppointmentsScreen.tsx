import { useEffect, useState } from "react";
import { View, Text, TouchableOpacity, ScrollView, ActivityIndicator, TextInput, Alert } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { Icon } from "../components/Icon";
import { Mascot } from "../components/Brand";

const SHORT = ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"];

const dayLabel = (date: string) =>
  new Date(`${date}T12:00:00`).toLocaleDateString("es-MX", { weekday: "long", day: "numeric", month: "long" });
const monthShort = (date: string) =>
  new Date(`${date}T12:00:00`).toLocaleDateString("es-MX", { month: "short" }).replace(".", "");
const dateTime = (iso: string) =>
  new Date(iso).toLocaleString("es-MX", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

export function AppointmentsScreen() {
  const [mine, setMine] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [booking, setBooking] = useState(false);
  const [days, setDays] = useState<any[]>([]);
  const [date, setDate] = useState<string | null>(null);
  const [slots, setSlots] = useState<any[]>([]);
  const [doctor, setDoctor] = useState<string | null>(null);
  const [slotsLoading, setSlotsLoading] = useState(false);
  const [chosen, setChosen] = useState<any>(null);
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [confirmed, setConfirmed] = useState<any>(null);

  const loadMine = () => api.appointments().then(setMine).catch(() => {}).finally(() => setLoading(false));
  useEffect(() => { loadMine(); }, []);

  async function selectDay(d: string) {
    setDate(d); setChosen(null); setError(""); setSlotsLoading(true);
    try {
      const r = await api.appointmentSlots(d);
      setSlots(r.slots); setDoctor(r.doctor_name);
    } catch (e: any) {
      setSlots([]); setError(e.message ?? "No se pudieron cargar los horarios.");
    } finally { setSlotsLoading(false); }
  }

  async function startBooking() {
    setBooking(true); setConfirmed(null); setError("");
    try {
      const r = await api.appointmentDays(14);
      setDays(r.days);
      const first = r.days.find((d: any) => d.available > 0);
      if (first) selectDay(first.date);
    } catch (e: any) {
      setError(e.message ?? "No se pudo consultar la agenda.");
    }
  }

  async function confirm() {
    if (!chosen) return;
    setBusy(true); setError("");
    try {
      const res = await api.requestAppointment({ starts_at: chosen.starts_at, reason: reason.trim() || undefined });
      setConfirmed(res);
      setBooking(false); setChosen(null); setReason("");
      loadMine();
    } catch (e: any) {
      setError(e.message ?? "No se pudo agendar la cita.");
      if (e.status === 409 && date) selectDay(date); // alguien más lo tomó: se refrescan los huecos
    } finally { setBusy(false); }
  }

  function cancel(a: any) {
    Alert.alert("Cancelar cita", `¿Cancelar tu cita del ${dateTime(a.starts_at)}?`, [
      { text: "No", style: "cancel" },
      { text: "Sí, cancelar", style: "destructive", onPress: async () => {
        await api.cancelAppointment(a.id).catch(() => {});
        loadMine();
      } },
    ]);
  }

  const now = Date.now();
  const upcoming = mine.filter((a) => a.status === "confirmada" && new Date(a.ends_at).getTime() > now);
  const history = mine.filter((a) => !upcoming.includes(a)).reverse();

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20, paddingBottom: 32 }}
      keyboardShouldPersistTaps="handled">
      <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy, marginBottom: 14 }}>Mis citas</Text>

      {confirmed && (
        <View style={{ backgroundColor: colors.greenSoft, borderRadius: 14, padding: 16, marginBottom: 14, flexDirection: "row", alignItems: "center", gap: 12 }}>
          <Mascot size={64} />
          <View style={{ flex: 1 }}>
            <Text style={{ color: colors.green, fontWeight: "800", fontSize: 16 }}>¡Cita confirmada!</Text>
            <Text style={{ color: colors.green }}>{dateTime(confirmed.starts_at)}</Text>
            {confirmed.doctor_name ? <Text style={{ color: colors.green }}>con {confirmed.doctor_name}</Text> : null}
          </View>
        </View>
      )}

      {!booking ? (
        <TouchableOpacity testID="request-appointment" onPress={startBooking}
          style={{ backgroundColor: colors.blue, borderRadius: 14, padding: 16, flexDirection: "row", justifyContent: "center", alignItems: "center", gap: 10, marginBottom: 18 }}>
          <Icon name="calendar" color="#fff" />
          <Text style={{ color: "#fff", fontWeight: "700", fontSize: 16 }}>Solicitar cita</Text>
        </TouchableOpacity>
      ) : (
        <View style={card}>
          <Text style={{ fontWeight: "800", color: colors.navy, fontSize: 17 }}>Elige día y hora</Text>
          <Text style={{ color: colors.text2, fontSize: 13, marginBottom: 12 }}>
            Sólo aparecen los horarios libres de tu médico. Tu cita queda confirmada al momento.
          </Text>

          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }}>
            {days.map((d) => {
              const selected = d.date === date;
              const disabled = d.available === 0;
              return (
                <TouchableOpacity key={d.date} disabled={disabled} onPress={() => selectDay(d.date)}
                  style={{ width: 64, paddingVertical: 10, marginRight: 8, borderRadius: 12, alignItems: "center",
                    backgroundColor: selected ? colors.blue : disabled ? "#EEF2F8" : "#fff",
                    borderWidth: 1, borderColor: selected ? colors.blue : colors.border, opacity: disabled ? 0.55 : 1 }}>
                  <Text style={{ color: selected ? "#fff" : colors.text2, fontSize: 12 }}>{SHORT[d.weekday]}</Text>
                  <Text style={{ color: selected ? "#fff" : colors.navy, fontSize: 20, fontWeight: "800" }}>{Number(d.date.slice(8))}</Text>
                  <Text style={{ color: selected ? "#fff" : colors.text2, fontSize: 11 }}>{monthShort(d.date)}</Text>
                </TouchableOpacity>
              );
            })}
          </ScrollView>

          {date && <Text style={{ color: colors.navy, fontWeight: "700", marginBottom: 8, textTransform: "capitalize" }}>{dayLabel(date)}</Text>}
          {slotsLoading ? <ActivityIndicator color={colors.blue} /> : date && slots.length === 0 ? (
            <Text style={{ color: colors.text2 }}>No quedan horarios libres este día.</Text>
          ) : (
            <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
              {slots.map((s) => {
                const selected = chosen?.starts_at === s.starts_at;
                return (
                  <TouchableOpacity key={s.starts_at} onPress={() => setChosen(s)}
                    style={{ paddingVertical: 12, paddingHorizontal: 16, borderRadius: 10, minWidth: 80, alignItems: "center",
                      backgroundColor: selected ? colors.blue : colors.blueSoft }}>
                    <Text style={{ color: selected ? "#fff" : colors.blue, fontWeight: "700", fontSize: 15 }}>{s.label}</Text>
                  </TouchableOpacity>
                );
              })}
            </View>
          )}

          <Text style={{ fontSize: 13, fontWeight: "600", color: colors.text2, marginTop: 14, marginBottom: 6 }}>Motivo (opcional)</Text>
          <TextInput value={reason} onChangeText={setReason} maxLength={300} placeholder="Revisión de resultados, control…"
            style={{ borderWidth: 1, borderColor: colors.border, borderRadius: 10, padding: 12, fontSize: 15, color: colors.navy }} />

          {error ? <Text style={{ color: colors.red, marginTop: 10 }}>{error}</Text> : null}

          {chosen && (
            <Text style={{ color: colors.navy, marginTop: 12 }}>
              {dayLabel(date!)} a las <Text style={{ fontWeight: "800" }}>{chosen.label}</Text>
              {doctor ? ` con ${doctor}` : ""}
            </Text>
          )}
          <View style={{ flexDirection: "row", gap: 10, marginTop: 14 }}>
            <TouchableOpacity onPress={() => { setBooking(false); setError(""); }}
              style={{ flex: 1, borderRadius: 12, padding: 14, alignItems: "center", backgroundColor: "#EEF2F8" }}>
              <Text style={{ color: colors.navy, fontWeight: "700" }}>Cancelar</Text>
            </TouchableOpacity>
            <TouchableOpacity testID="confirm-appointment" onPress={confirm} disabled={!chosen || busy}
              style={{ flex: 1.4, borderRadius: 12, padding: 14, alignItems: "center", backgroundColor: colors.blue, opacity: !chosen || busy ? 0.5 : 1 }}>
              {busy ? <ActivityIndicator color="#fff" /> : <Text style={{ color: "#fff", fontWeight: "700" }}>Confirmar cita</Text>}
            </TouchableOpacity>
          </View>
        </View>
      )}

      <Text style={{ fontWeight: "700", color: colors.navy, marginTop: 6, marginBottom: 8 }}>Próximas</Text>
      {loading ? <ActivityIndicator color={colors.blue} /> : upcoming.length === 0 ? (
        <Text style={{ color: colors.text2 }}>No tienes citas próximas.</Text>
      ) : upcoming.map((a) => (
        <View key={a.id} style={[card, { flexDirection: "row", alignItems: "center", gap: 12 }]}>
          <Icon name="calendar" color={colors.blue} />
          <View style={{ flex: 1 }}>
            <Text style={{ color: colors.navy, fontWeight: "700", textTransform: "capitalize" }}>{dateTime(a.starts_at)}</Text>
            {a.doctor_name ? <Text style={{ color: colors.text2 }}>{a.doctor_name}</Text> : null}
            {a.reason ? <Text style={{ color: colors.text2, fontSize: 13 }}>{a.reason}</Text> : null}
          </View>
          <TouchableOpacity onPress={() => cancel(a)} style={{ padding: 8 }}>
            <Text style={{ color: colors.red, fontWeight: "700" }}>Cancelar</Text>
          </TouchableOpacity>
        </View>
      ))}

      {history.length > 0 && (
        <>
          <Text style={{ fontWeight: "700", color: colors.navy, marginTop: 16, marginBottom: 8 }}>Historial</Text>
          {history.map((a) => (
            <View key={a.id} style={[card, { opacity: 0.7 }]}>
              <Text style={{ color: colors.navy, textTransform: "capitalize" }}>{dateTime(a.starts_at)}</Text>
              <Text style={{ color: a.status === "cancelada" ? colors.red : colors.text2, fontSize: 13 }}>
                {a.status === "cancelada" ? "Cancelada" : "Realizada"}
              </Text>
            </View>
          ))}
        </>
      )}
    </ScrollView>
  );
}

const card = {
  backgroundColor: "#fff", borderRadius: 14, padding: 16, marginBottom: 10,
  borderWidth: 1, borderColor: colors.border,
};
