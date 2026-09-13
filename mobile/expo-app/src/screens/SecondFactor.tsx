// Piezas de la verificación en dos pasos, compartidas por el inicio de sesión y
// la activación de la cuenta.
import { View, Text, TextInput, TouchableOpacity, ActivityIndicator, Linking, Alert, Platform } from "react-native";
import { colors } from "../theme";

const AUTHENTICATOR_STORE = "market://details?id=com.google.android.apps.authenticator2";
const MONO = Platform.select({ ios: "Menlo", default: "monospace" });

/** "JBSWY3DPEHPK3PXP" -> "JBSW Y3DP EHPK 3PXP": más fácil de copiar a mano. */
const groupSecret = (s: string) => s.replace(/(.{4})/g, "$1 ").trim();

export const authStyles = {
  title: { fontSize: 20, fontWeight: "800" as const, color: colors.navy, marginBottom: 10 },
  text: { color: colors.text2, fontSize: 14, lineHeight: 20, marginBottom: 14 },
  label: { fontSize: 13, fontWeight: "600" as const, color: colors.text2, marginBottom: 6 },
  input: {
    borderWidth: 1, borderColor: colors.border, borderRadius: 10, padding: 14,
    marginBottom: 14, fontSize: 16, backgroundColor: "#fff", color: colors.navy,
  },
};

export function ErrorBox({ text }: { text: string }) {
  if (!text) return null;
  return (
    <View style={{ backgroundColor: colors.redSoft, borderRadius: 10, padding: 10, marginBottom: 12 }}>
      <Text style={{ color: colors.red }}>{text}</Text>
    </View>
  );
}

export function PrimaryButton({ label, onPress, busy, disabled, testID }:
  { label: string; onPress: () => void; busy?: boolean; disabled?: boolean; testID?: string }) {
  const off = busy || disabled;
  return (
    <TouchableOpacity testID={testID} onPress={onPress} disabled={off} accessibilityRole="button"
      style={{ backgroundColor: colors.blue, borderRadius: 12, padding: 16, alignItems: "center", marginTop: 4, opacity: off ? 0.6 : 1 }}>
      {busy ? <ActivityIndicator color="#fff" /> :
        <Text style={{ color: "#fff", fontWeight: "700", fontSize: 16 }}>{label}</Text>}
    </TouchableOpacity>
  );
}

export function LinkButton({ label, onPress, testID }: { label: string; onPress: () => void; testID?: string }) {
  return (
    <TouchableOpacity testID={testID} onPress={onPress} accessibilityRole="button"
      style={{ paddingVertical: 14, alignItems: "center" }}>
      <Text style={{ color: colors.blue, fontWeight: "700", textAlign: "center" }}>{label}</Text>
    </TouchableOpacity>
  );
}

function Step({ n, text }: { n: number; text: string }) {
  return (
    <View style={{ flexDirection: "row", gap: 10, marginBottom: 10, alignItems: "flex-start" }}>
      <View style={{ width: 24, height: 24, borderRadius: 12, backgroundColor: colors.blueSoft, alignItems: "center", justifyContent: "center" }}>
        <Text style={{ color: colors.blue, fontWeight: "800", fontSize: 13 }}>{n}</Text>
      </View>
      <Text style={{ flex: 1, color: colors.navy, fontSize: 14, lineHeight: 20 }}>{text}</Text>
    </View>
  );
}

/**
 * Alta del secreto en la app autenticadora. En el teléfono no se puede escanear
 * un QR que está en la misma pantalla, así que se abre el enlace otpauth://
 * directamente en Google Authenticator; la clave queda visible como respaldo.
 */
export function AuthenticatorSetup({ secret, otpauthUrl }: { secret: string; otpauthUrl: string }) {
  async function openAuthenticator() {
    try {
      await Linking.openURL(otpauthUrl);
    } catch {
      Alert.alert(
        "Instala un autenticador",
        "No encontramos una app autenticadora en este teléfono. Instala Google Authenticator y vuelve a esta pantalla.",
        [
          { text: "Cancelar", style: "cancel" },
          { text: "Abrir Play Store", onPress: () => { Linking.openURL(AUTHENTICATOR_STORE).catch(() => {}); } },
        ],
      );
    }
  }

  return (
    <View>
      <Step n={1} text="Instala Google Authenticator (o Microsoft Authenticator) desde Play Store." />
      <Step n={2} text="Toca el botón para agregar tu cuenta de CardioDetect a esa app." />
      <TouchableOpacity testID="open-authenticator" onPress={openAuthenticator} accessibilityRole="button"
        style={{ borderWidth: 1.5, borderColor: colors.blue, borderRadius: 12, padding: 14, alignItems: "center", marginBottom: 10 }}>
        <Text style={{ color: colors.blue, fontWeight: "800", fontSize: 15 }}>Agregar a mi autenticador</Text>
      </TouchableOpacity>
      <Text style={{ color: colors.text2, fontSize: 12, marginBottom: 6 }}>
        Si no se abre, en la app elige «Ingresar clave de configuración» y escribe esta clave (mantenla presionada para copiarla):
      </Text>
      <Text selectable testID="totp-secret" style={{
        fontFamily: MONO, fontSize: 16, fontWeight: "700", color: colors.navy, backgroundColor: colors.bg,
        borderRadius: 8, padding: 10, textAlign: "center", letterSpacing: 1, marginBottom: 14,
      }}>{groupSecret(secret)}</Text>
      <Step n={3} text="Vuelve aquí y escribe el código de 6 dígitos que muestra la app." />
    </View>
  );
}

export function CodeInput({ value, onChange, onSubmit }: { value: string; onChange: (v: string) => void; onSubmit: () => void }) {
  return (
    <TextInput testID="mfa-code" value={value} placeholder="000000"
      onChangeText={(t) => onChange(t.replace(/\D/g, "").slice(0, 6))}
      keyboardType="number-pad" autoComplete="one-time-code" textContentType="oneTimeCode" maxLength={6}
      returnKeyType="done" onSubmitEditing={onSubmit} accessibilityLabel="Código de 6 dígitos"
      style={{ ...authStyles.input, fontSize: 26, letterSpacing: 8, textAlign: "center", fontWeight: "700" }} />
  );
}
