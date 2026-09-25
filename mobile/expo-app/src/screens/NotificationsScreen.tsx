// Avisos del paciente: lo mismo que llega como notificación del teléfono, en
// una lista, por si la notificación se descartó sin leer.
import { useCallback, useEffect, useState } from "react";
import { View, Text, TouchableOpacity, FlatList, ActivityIndicator } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { Icon } from "../components/Icon";
import { destinoDe, type Destino } from "../notifications";

const ICON: Record<string, string> = {
  study_validated: "heart", study_alert: "alert", prescription_signed: "pill", appointment_created: "calendar",
  appointment_cancelled: "calendar", message: "chat", doctor_changed: "user", announcement: "megaphone",
};

const cuando = (iso: string) =>
  new Date(iso).toLocaleString("es-MX", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

export function NotificationsScreen({ go, onChange }: { go: (d: Destino) => void; onChange?: () => void }) {
  const [data, setData] = useState<{ unread: number; data: any[] } | null>(null);
  const [error, setError] = useState("");

  const cargar = useCallback(() => api.notifications().then((r) => { setData(r); setError(""); })
    .catch(() => setError("No se pudieron cargar tus avisos.")), []);
  useEffect(() => { cargar(); }, [cargar]);

  async function abrir(n: any) {
    if (!n.read_at) { await api.readNotification(n.id).catch(() => {}); onChange?.(); }
    go(destinoDe(n.link, n.type));
  }

  async function leerTodos() {
    await api.readAllNotifications().catch(() => {});
    await cargar(); onChange?.();
  }

  return (
    <View style={{ flex: 1, backgroundColor: colors.bg }}>
      <View style={{ padding: 20, paddingBottom: 8, flexDirection: "row", alignItems: "center", justifyContent: "space-between" }}>
        <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy }}>Avisos</Text>
        {data && data.unread > 0 && (
          <TouchableOpacity testID="avisos-leer-todos" accessibilityRole="button" onPress={leerTodos}>
            <Text style={{ color: colors.blue, fontWeight: "600" }}>Marcar todos como leídos</Text>
          </TouchableOpacity>
        )}
      </View>
      {error ? <Text style={{ color: colors.red, paddingHorizontal: 20 }}>{error}</Text> : null}
      {!data && !error ? <ActivityIndicator color={colors.blue} /> : (
        <FlatList data={data?.data ?? []} keyExtractor={(n) => n.id}
          contentContainerStyle={{ padding: 20, paddingTop: 4 }}
          ListEmptyComponent={<Text style={{ color: colors.text2 }}>No tienes avisos todavía.</Text>}
          renderItem={({ item: n }) => (
            <TouchableOpacity testID={`aviso-${n.id}`} accessibilityRole="button" onPress={() => abrir(n)}
              accessibilityLabel={`${n.read_at ? "" : "Sin leer. "}${n.title}. ${n.body}`}
              style={{ flexDirection: "row", gap: 12, backgroundColor: n.read_at ? "#fff" : colors.blueSoft,
                borderRadius: 14, padding: 14, marginBottom: 10, borderWidth: 1, borderColor: colors.border }}>
              <View style={{ backgroundColor: "#fff", borderRadius: 10, padding: 8, alignSelf: "flex-start" }}>
                <Icon name={ICON[n.type] ?? "bell"} size={20} color={colors.blue} />
              </View>
              <View style={{ flex: 1 }}>
                <Text style={{ color: colors.navy, fontWeight: n.read_at ? "600" : "800", fontSize: 15 }}>{n.title}</Text>
                <Text style={{ color: colors.text, marginTop: 2, lineHeight: 20 }}>{n.body}</Text>
                <Text style={{ color: colors.text2, fontSize: 12, marginTop: 6 }}>{cuando(n.created_at)}</Text>
              </View>
              {!n.read_at && <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: colors.red, marginTop: 6 }} />}
            </TouchableOpacity>
          )} />
      )}
    </View>
  );
}
