import { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, View, Text, TouchableOpacity } from "react-native";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider, useSafeAreaInsets } from "react-native-safe-area-context";
import { colors } from "./src/theme";
import { api, setToken } from "./src/api";
import { clearSession, restoreSession } from "./src/session";
import { Icon } from "./src/components/Icon";
import { LogoMark } from "./src/components/Brand";
import { LoginScreen } from "./src/screens/LoginScreen";
import { HomeScreen } from "./src/screens/HomeScreen";
import { StudiesScreen } from "./src/screens/StudiesScreen";
import { StudyDetailScreen } from "./src/screens/StudyDetailScreen";
import { PrescriptionsScreen } from "./src/screens/PrescriptionsScreen";
import { PrescriptionDetailScreen } from "./src/screens/PrescriptionDetailScreen";
import { AppointmentsScreen } from "./src/screens/AppointmentsScreen";
import { MessagesScreen } from "./src/screens/MessagesScreen";
import { ProfileScreen } from "./src/screens/ProfileScreen";
import { NotificationsScreen } from "./src/screens/NotificationsScreen";
import { AnnouncementScreen } from "./src/screens/AnnouncementScreen";
import { alTocarAviso, apagarAvisos, prepararAvisos, revisarAvisos, type Destino } from "./src/notifications";

const TABS = [
  { key: "home", label: "Inicio", icon: "home" },
  { key: "studies", label: "Estudios", icon: "heart" },
  { key: "appointments", label: "Citas", icon: "calendar" },
  { key: "prescriptions", label: "Recetas", icon: "pill" },
  { key: "messages", label: "Mensajes", icon: "chat" },
  { key: "profile", label: "Perfil", icon: "user" },
];

export default function App() {
  return (
    <SafeAreaProvider>
      <Main />
    </SafeAreaProvider>
  );
}

function Main() {
  const insets = useSafeAreaInsets();
  const [user, setUser] = useState<any>(null);
  const [screen, setScreen] = useState("home");
  const [params, setParams] = useState<any>({});
  // Mientras se comprueba si hay sesión recordada no se muestra el login: si no,
  // la pantalla de contraseña aparecería un instante en cada apertura.
  const [comprobando, setComprobando] = useState(true);

  useEffect(() => {
    restoreSession()
      .then((u) => { if (u) setUser(u); })
      .catch(() => {})
      .finally(() => setComprobando(false));
  }, []);

  // Mensajes sin leer: el punto rojo de la pestaña. Se consulta cada minuto, no
  // en cada render, porque es sólo un aviso y no vale gastar batería en ello.
  const [sinLeer, setSinLeer] = useState(0);
  useEffect(() => {
    if (!user) return;
    const mirar = () => api.messages().then((r) => setSinLeer(r.unread)).catch(() => {});
    mirar();
    const t = setInterval(mirar, 60_000);
    return () => clearInterval(t);
  }, [user, screen]);

  function navigate(s: string, p: any = {}) { setScreen(s); setParams(p); }
  function logout() {
    void apagarAvisos(); void clearSession(); setToken(null); setUser(null); setScreen("home");
  }

  // Avisos: con sesión se piden los permisos (la primera vez) y se revisa cada
  // minuto; lo nuevo sale como notificación del teléfono. Con la app cerrada lo
  // hace la tarea en segundo plano (src/notifications.ts).
  const [avisos, setAvisos] = useState(0);
  const revisar = useCallback(() => { revisarAvisos().then(setAvisos).catch(() => {}); }, []);
  useEffect(() => {
    if (!user) return;
    void prepararAvisos();
    revisar();
    const t = setInterval(revisar, 60_000);
    return () => clearInterval(t);
  }, [user, revisar]);

  // Tocar un aviso (en la lista o en la notificación del teléfono) lleva a lo que avisa.
  const ir = useCallback(async (d: Destino) => {
    if (d.screen === "prescriptionDetail") {
      const rx = (await api.prescriptions().catch(() => [])).find((r: any) => r.id === d.id);
      if (rx) navigate("prescriptionDetail", { prescription: rx }); else navigate("prescriptions");
    } else if ("id" in d) navigate(d.screen, { id: d.id });
    else navigate(d.screen);
    revisar();
  }, [revisar]);
  useEffect(() => (user ? alTocarAviso((d) => { void ir(d); }) : undefined), [user, ir]);

  if (comprobando) return <Splash />;
  if (!user) return (<><StatusBar style="light" /><LoginScreen onLogin={(u) => { setUser(u); setScreen("home"); }} /></>);

  return (
    <View style={{ flex: 1, backgroundColor: colors.bg, paddingTop: insets.top }}>
      <StatusBar style="dark" />
      <View style={{ flex: 1 }}>
        {screen === "home" && <HomeScreen user={user} navigate={navigate} avisos={avisos} />}
        {screen === "studies" && <StudiesScreen navigate={navigate} />}
        {screen === "studyDetail" && <StudyDetailScreen id={params.id} navigate={navigate} />}
        {screen === "appointments" && <AppointmentsScreen />}
        {screen === "prescriptions" && <PrescriptionsScreen navigate={navigate} />}
        {screen === "prescriptionDetail" && <PrescriptionDetailScreen prescription={params.prescription} navigate={navigate} />}
        {screen === "messages" && <MessagesScreen anchor={params.anchor} />}
        {screen === "profile" && <ProfileScreen user={user} onLogout={logout} />}
        {screen === "notifications" && <NotificationsScreen go={(d) => { void ir(d); }} onChange={revisar} />}
        {screen === "announcement" && <AnnouncementScreen id={params.id} onBack={() => navigate("notifications")} />}
      </View>

      {/* Barra inferior: ícono + texto, zona táctil de al menos 56 px y respeta la barra de gestos. */}
      <View style={{
        flexDirection: "row", backgroundColor: "#fff", borderTopWidth: 1, borderTopColor: colors.border,
        paddingTop: 6, paddingBottom: Math.max(insets.bottom, 8),
        elevation: 12, shadowColor: "#14233A", shadowOpacity: 0.08, shadowRadius: 8, shadowOffset: { width: 0, height: -2 },
      }}>
        {TABS.map((t) => {
          const active = screen === t.key || (t.key === "studies" && screen === "studyDetail")
            || (t.key === "prescriptions" && screen === "prescriptionDetail");
          return (
            <TouchableOpacity key={t.key} testID={`tab-${t.key}`} onPress={() => navigate(t.key)}
              accessibilityRole="tab" accessibilityLabel={t.label} accessibilityState={{ selected: active }}
              style={{ flex: 1, alignItems: "center", justifyContent: "center", minHeight: 60 }}>
              <View style={{
                backgroundColor: active ? colors.blueSoft : "transparent",
                borderRadius: 16, paddingHorizontal: 12, paddingVertical: 5, marginBottom: 3,
              }}>
                <Icon name={t.icon} size={26} color={active ? colors.blue : colors.muted} />
                {t.key === "messages" && sinLeer > 0 && !active && (
                  <View testID="mensajes-sin-leer" style={{
                    position: "absolute", top: 2, right: 8, minWidth: 10, height: 10,
                    borderRadius: 5, backgroundColor: colors.red,
                  }} />
                )}
              </View>
              <Text numberOfLines={1} style={{ color: active ? colors.blue : colors.text2, fontWeight: active ? "700" : "600", fontSize: 12 }}>
                {t.label}
              </Text>
            </TouchableOpacity>
          );
        })}
      </View>
    </View>
  );
}

/** Pantalla de arranque: el mismo fondo del login, sin parpadeo de formulario. */
function Splash() {
  return (
    <View testID="splash" style={{ flex: 1, backgroundColor: colors.navy, alignItems: "center", justifyContent: "center", gap: 16 }}>
      <StatusBar style="light" />
      <LogoMark size={64} />
      <ActivityIndicator color="#fff" />
    </View>
  );
}
