import { useState } from "react";
import { View, Text, TouchableOpacity, SafeAreaView } from "react-native";
import { StatusBar } from "expo-status-bar";
import { colors } from "./src/theme";
import { setToken } from "./src/api";
import { LoginScreen } from "./src/screens/LoginScreen";
import { HomeScreen } from "./src/screens/HomeScreen";
import { StudiesScreen } from "./src/screens/StudiesScreen";
import { StudyDetailScreen } from "./src/screens/StudyDetailScreen";
import { PrescriptionsScreen } from "./src/screens/PrescriptionsScreen";

const TABS = [
  { key: "home", label: "Inicio" },
  { key: "studies", label: "Estudios" },
  { key: "prescriptions", label: "Recetas" },
  { key: "profile", label: "Perfil" },
];

export default function App() {
  const [user, setUser] = useState<any>(null);
  const [screen, setScreen] = useState("home");
  const [params, setParams] = useState<any>({});

  function navigate(s: string, p: any = {}) { setScreen(s); setParams(p); }
  function logout() { setToken(null); setUser(null); setScreen("home"); }

  if (!user) return (<><StatusBar style="light" /><LoginScreen onLogin={(u) => { setUser(u); setScreen("home"); }} /></>);

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: colors.bg }}>
      <StatusBar style="dark" />
      <View style={{ flex: 1 }}>
        {screen === "home" && <HomeScreen user={user} navigate={navigate} />}
        {screen === "studies" && <StudiesScreen navigate={navigate} />}
        {screen === "studyDetail" && <StudyDetailScreen id={params.id} navigate={navigate} />}
        {screen === "prescriptions" && <PrescriptionsScreen />}
        {screen === "profile" && <Profile user={user} onLogout={logout} />}
      </View>

      {/* Barra de tabs inferior */}
      <View style={{ flexDirection: "row", backgroundColor: "#fff", borderTopWidth: 1, borderTopColor: colors.border, paddingVertical: 8 }}>
        {TABS.map((t) => {
          const active = screen === t.key || (t.key === "studies" && screen === "studyDetail");
          return (
            <TouchableOpacity key={t.key} testID={`tab-${t.key}`} onPress={() => navigate(t.key)}
              style={{ flex: 1, alignItems: "center", paddingVertical: 4 }}>
              <Text style={{ color: active ? colors.blue : colors.muted, fontWeight: active ? "700" : "500", fontSize: 12 }}>{t.label}</Text>
            </TouchableOpacity>
          );
        })}
      </View>
    </SafeAreaView>
  );
}

function Profile({ user, onLogout }: { user: any; onLogout: () => void }) {
  return (
    <View style={{ flex: 1, backgroundColor: colors.bg, padding: 20 }}>
      <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy, marginBottom: 16 }}>Perfil</Text>
      <View style={{ backgroundColor: "#fff", borderRadius: 14, padding: 16, borderWidth: 1, borderColor: colors.border, marginBottom: 16 }}>
        <Text style={{ fontSize: 18, fontWeight: "700", color: colors.navy }}>{user.full_name}</Text>
        <Text style={{ color: colors.text2 }}>{user.email}</Text>
        <Text style={{ color: colors.muted, marginTop: 4, fontSize: 12 }}>Rol: {user.role}</Text>
      </View>
      <TouchableOpacity testID="logout" onPress={onLogout}
        style={{ backgroundColor: colors.redSoft, borderRadius: 10, padding: 14, alignItems: "center" }}>
        <Text style={{ color: colors.red, fontWeight: "700" }}>Cerrar sesión</Text>
      </TouchableOpacity>
    </View>
  );
}
