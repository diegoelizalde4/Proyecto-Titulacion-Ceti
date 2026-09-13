import { useRef, useState } from "react";
import {
  View, Text, TextInput, TouchableOpacity, ActivityIndicator, KeyboardAvoidingView, ScrollView, Platform,
} from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { colors } from "../theme";
import { api, setToken } from "../api";
import { LogoMark, Mascot } from "../components/Brand";

export function LoginScreen({ onLogin }: { onLogin: (user: any) => void }) {
  const insets = useSafeAreaInsets();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const passwordRef = useRef<TextInput>(null);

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

  // Con Android edge-to-edge la ventana ya no se encoge al abrir el teclado, así que
  // KeyboardAvoidingView añade el espacio y el ScrollView deja subir el formulario.
  return (
    <KeyboardAvoidingView behavior="padding" style={{ flex: 1, backgroundColor: colors.navy }}
      keyboardVerticalOffset={Platform.OS === "ios" ? 0 : insets.top}>
      <ScrollView keyboardShouldPersistTaps="handled"
        contentContainerStyle={{ flexGrow: 1, justifyContent: "center", padding: 24, paddingTop: insets.top + 24, paddingBottom: insets.bottom + 24 }}>
        <View style={{ flexDirection: "row", alignItems: "center", gap: 12 }}>
          <LogoMark size={48} />
          <Text style={{ color: "#fff", fontSize: 30, fontWeight: "800" }}>
            Cardio<Text style={{ color: colors.red }}>Detect</Text>
          </Text>
        </View>
        <View style={{ flexDirection: "row", alignItems: "center", marginTop: 8, marginBottom: 20 }}>
          <Text style={{ color: colors.muted, flex: 1, fontSize: 15 }}>
            Tu ECG, analizado y revisado por tu médico.
          </Text>
          <Mascot size={86} />
        </View>

        <View style={{ backgroundColor: "#fff", borderRadius: 16, padding: 20 }}>
          <Text style={{ fontSize: 20, fontWeight: "800", color: colors.navy, marginBottom: 14 }}>Inicia sesión</Text>
          {error ? (
            <View style={{ backgroundColor: colors.redSoft, borderRadius: 10, padding: 10, marginBottom: 12 }}>
              <Text style={{ color: colors.red }}>{error}</Text>
            </View>
          ) : null}
          <Text style={styles.label}>Correo</Text>
          <TextInput testID="email" value={email} onChangeText={setEmail} autoCapitalize="none" autoComplete="email"
            keyboardType="email-address" returnKeyType="next" style={styles.input} placeholder="tucorreo@ejemplo.mx"
            onSubmitEditing={() => passwordRef.current?.focus()} />
          <Text style={styles.label}>Contraseña</Text>
          <TextInput ref={passwordRef} testID="password" value={password} onChangeText={setPassword} secureTextEntry
            autoComplete="password" returnKeyType="go" onSubmitEditing={submit} style={styles.input} placeholder="••••••••" />
          <TouchableOpacity onPress={submit} disabled={busy || !email || !password}
            style={{ backgroundColor: colors.blue, borderRadius: 12, padding: 16, alignItems: "center", marginTop: 8,
              opacity: busy || !email || !password ? 0.6 : 1 }}>
            {busy ? <ActivityIndicator color="#fff" /> :
              <Text style={{ color: "#fff", fontWeight: "700", fontSize: 16 }}>Ingresar</Text>}
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = {
  label: { fontSize: 13, fontWeight: "600" as const, color: colors.text2, marginBottom: 6 },
  input: {
    borderWidth: 1, borderColor: colors.border, borderRadius: 10, padding: 14,
    marginBottom: 14, fontSize: 16, backgroundColor: "#fff", color: colors.navy,
  },
};
