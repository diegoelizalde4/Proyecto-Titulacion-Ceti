import { useState } from "react";
import { View, Text, TextInput, TouchableOpacity, ActivityIndicator } from "react-native";
import { colors } from "../theme";
import { api, setToken } from "../api";

export function LoginScreen({ onLogin }: { onLogin: (user: any) => void }) {
  const [email, setEmail] = useState("paciente@cardiodetect.local");
  const [password, setPassword] = useState("Paciente2026!");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit() {
    setError(""); setBusy(true);
    try {
      const res = await api.login(email.trim(), password);
      setToken(res.access_token);
      onLogin(res.user);
    } catch (e: any) {
      setError(e.status === 401 ? "Correo o contraseña incorrectos." : "No se pudo iniciar sesión.");
    } finally { setBusy(false); }
  }

  return (
    <View style={{ flex: 1, backgroundColor: colors.navy, padding: 24, justifyContent: "center" }}>
      <Text style={{ color: "#fff", fontSize: 30, fontWeight: "800" }}>❤ CardioDetect</Text>
      <Text style={{ color: colors.muted, marginTop: 6, marginBottom: 28 }}>
        Tu ECG, analizado y revisado por tu médico.</Text>

      <View style={{ backgroundColor: "#fff", borderRadius: 16, padding: 20 }}>
        <Text style={{ fontSize: 20, fontWeight: "800", color: colors.navy, marginBottom: 14 }}>Inicia sesión</Text>
        {error ? (
          <View style={{ backgroundColor: colors.redSoft, borderRadius: 10, padding: 10, marginBottom: 12 }}>
            <Text style={{ color: colors.red }}>{error}</Text>
          </View>
        ) : null}
        <Text style={styles.label}>Correo</Text>
        <TextInput testID="email" value={email} onChangeText={setEmail} autoCapitalize="none"
          keyboardType="email-address" style={styles.input} placeholder="tucorreo@ejemplo.mx" />
        <Text style={styles.label}>Contraseña</Text>
        <TextInput testID="password" value={password} onChangeText={setPassword} secureTextEntry
          style={styles.input} placeholder="••••••••" />
        <TouchableOpacity onPress={submit} disabled={busy}
          style={{ backgroundColor: colors.blue, borderRadius: 10, padding: 14, alignItems: "center", marginTop: 8, opacity: busy ? 0.6 : 1 }}>
          {busy ? <ActivityIndicator color="#fff" /> :
            <Text style={{ color: "#fff", fontWeight: "700" }}>Ingresar</Text>}
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = {
  label: { fontSize: 13, fontWeight: "600" as const, color: colors.text2, marginBottom: 6 },
  input: {
    borderWidth: 1, borderColor: colors.border, borderRadius: 10, padding: 12,
    marginBottom: 14, fontSize: 15, backgroundColor: "#fff",
  },
};
