import { useEffect, useState } from "react";
import { View, Text, TouchableOpacity, ScrollView } from "react-native";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider, useSafeAreaInsets } from "react-native-safe-area-context";
import { colors } from "./src/theme";
import { api, setToken } from "./src/api";
import { Icon } from "./src/components/Icon";
import { LoginScreen } from "./src/screens/LoginScreen";
import { HomeScreen } from "./src/screens/HomeScreen";
import { StudiesScreen } from "./src/screens/StudiesScreen";
import { StudyDetailScreen } from "./src/screens/StudyDetailScreen";
import { PrescriptionsScreen } from "./src/screens/PrescriptionsScreen";
import { AppointmentsScreen } from "./src/screens/AppointmentsScreen";

const TABS = [
  { key: "home", label: "Inicio", icon: "home" },
  { key: "studies", label: "Estudios", icon: "heart" },
  { key: "appointments", label: "Citas", icon: "calendar" },
  { key: "prescriptions", label: "Recetas", icon: "pill" },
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

  function navigate(s: string, p: any = {}) { setScreen(s); setParams(p); }
  function logout() { setToken(null); setUser(null); setScreen("home"); }

  if (!user) return (<><StatusBar style="light" /><LoginScreen onLogin={(u) => { setUser(u); setScreen("home"); }} /></>);

  return (
    <View style={{ flex: 1, backgroundColor: colors.bg, paddingTop: insets.top }}>
      <StatusBar style="dark" />
      <View style={{ flex: 1 }}>
        {screen === "home" && <HomeScreen user={user} navigate={navigate} />}
        {screen === "studies" && <StudiesScreen navigate={navigate} />}
        {screen === "studyDetail" && <StudyDetailScreen id={params.id} navigate={navigate} />}
        {screen === "appointments" && <AppointmentsScreen />}
        {screen === "prescriptions" && <PrescriptionsScreen />}
        {screen === "profile" && <Profile user={user} onLogout={logout} />}
      </View>

      {/* Barra inferior: ícono + texto, zona táctil de al menos 56 px y respeta la barra de gestos. */}
      <View style={{
        flexDirection: "row", backgroundColor: "#fff", borderTopWidth: 1, borderTopColor: colors.border,
        paddingTop: 6, paddingBottom: Math.max(insets.bottom, 8),
        elevation: 12, shadowColor: "#14233A", shadowOpacity: 0.08, shadowRadius: 8, shadowOffset: { width: 0, height: -2 },
      }}>
        {TABS.map((t) => {
          const active = screen === t.key || (t.key === "studies" && screen === "studyDetail");
          return (
            <TouchableOpacity key={t.key} testID={`tab-${t.key}`} onPress={() => navigate(t.key)}
              accessibilityRole="tab" accessibilityLabel={t.label} accessibilityState={{ selected: active }}
              style={{ flex: 1, alignItems: "center", justifyContent: "center", minHeight: 60 }}>
              <View style={{
                backgroundColor: active ? colors.blueSoft : "transparent",
                borderRadius: 16, paddingHorizontal: 18, paddingVertical: 5, marginBottom: 3,
              }}>
                <Icon name={t.icon} size={26} color={active ? colors.blue : colors.muted} />
              </View>
              <Text style={{ color: active ? colors.blue : colors.text2, fontWeight: active ? "700" : "600", fontSize: 13 }}>
                {t.label}
              </Text>
            </TouchableOpacity>
          );
        })}
      </View>
    </View>
  );
}

function Profile({ user, onLogout }: { user: any; onLogout: () => void }) {
  const [profile, setProfile] = useState<any>(null);
  useEffect(() => { api.profile().then(setProfile).catch(() => {}); }, []);

  const row = (label: string, value?: string | null) => (
    <View style={{ paddingVertical: 8, borderTopWidth: 1, borderTopColor: colors.border }}>
      <Text style={{ color: colors.text2, fontSize: 12 }}>{label}</Text>
      <Text style={{ color: colors.navy, fontSize: 15 }}>{value || "—"}</Text>
    </View>
  );

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20 }}>
      <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy, marginBottom: 16 }}>Perfil</Text>
      <View style={{ backgroundColor: "#fff", borderRadius: 14, padding: 16, borderWidth: 1, borderColor: colors.border, marginBottom: 16 }}>
        <Text style={{ fontSize: 18, fontWeight: "700", color: colors.navy }}>{user.full_name}</Text>
        <Text style={{ color: colors.text2, marginBottom: 8 }}>{user.email}</Text>
        {profile && (
          <>
            {row("Expediente", profile.record_number)}
            {row("Edad", profile.age != null ? `${profile.age} años` : null)}
            {row("Teléfono", profile.phone)}
            {row("Contacto de emergencia", profile.emergency_contact_name
              ? `${profile.emergency_contact_name}${profile.emergency_contact_phone ? ` · ${profile.emergency_contact_phone}` : ""}`
              : null)}
            {row("Alergias", profile.allergies?.join(", "))}
          </>
        )}
        <Text style={{ color: colors.muted, marginTop: 8, fontSize: 12 }}>
          Si algún dato no es correcto, pide a tu médico que lo actualice.
        </Text>
      </View>
      <TouchableOpacity testID="logout" onPress={onLogout}
        style={{ backgroundColor: colors.redSoft, borderRadius: 12, padding: 16, alignItems: "center" }}>
        <Text style={{ color: colors.red, fontWeight: "700", fontSize: 15 }}>Cerrar sesión</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}
