import { useRef, useState } from "react";
import { View, Text, TextInput, KeyboardAvoidingView, ScrollView, Platform } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { colors } from "../theme";
import { api, setToken } from "../api";
import { LogoMark, Mascot } from "../components/Brand";
import { deviceName, getDeviceToken, saveDeviceToken } from "../deviceTrust";
import { saveSession } from "../session";
import { AuthenticatorSetup, CodeInput, ErrorBox, LinkButton, PrimaryButton, authStyles as styles } from "./SecondFactor";
import { ActivateAccount } from "./ActivateScreen";
import { PasswordInput } from "../components/PasswordInput";

type Mode =
  | { kind: "login" }
  | { kind: "code"; mfaToken: string }
  | { kind: "setup"; mfaToken: string; secret: string; otpauthUrl: string }
  | { kind: "activate" };

export function LoginScreen({ onLogin }: { onLogin: (user: any) => void }) {
  const insets = useSafeAreaInsets();
  const [mode, setMode] = useState<Mode>({ kind: "login" });
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const passwordRef = useRef<TextInput>(null);

  /** Sesión iniciada: guarda el token del teléfono (si llegó), la recuerda y entra. */
  async function enter(session: any, accountEmail = email.trim()) {
    if (session.device_token) await saveDeviceToken(accountEmail, session.device_token);
    setToken(session.access_token);
    await saveSession(session);
    onLogin(session.user);
  }

  function backToLogin() {
    setMode({ kind: "login" }); setCode(""); setError("");
  }

  async function submit() {
    setError(""); setBusy(true);
    try {
      const deviceToken = await getDeviceToken(email);
      const res = await api.login(email.trim(), password, deviceToken ?? undefined);
      if (res.access_token) return await enter(res);
      setCode("");
      if (res.mfa_required) setMode({ kind: "code", mfaToken: res.mfa_token });
      else setMode({ kind: "setup", mfaToken: res.mfa_token, secret: res.secret, otpauthUrl: res.otpauth_url });
    } catch (e: any) {
      setError(e.status === 401
        ? "Correo o contraseña incorrectos. Si tu médico acaba de registrarte, toca «Activar mi cuenta»."
        : "No se pudo iniciar sesión. Revisa tu conexión.");
    } finally { setBusy(false); }
  }

  async function verify() {
    if (mode.kind !== "code" && mode.kind !== "setup") return;
    setError(""); setBusy(true);
    try {
      await enter(await api.verifyMfa(mode.mfaToken, code, deviceName()));
    } catch (e: any) {
      setCode("");
      setError(e.status ? e.message : "No se pudo verificar el código. Revisa tu conexión.");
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
          {mode.kind === "login" && (
            <>
              <Text style={{ ...styles.title, marginBottom: 14 }}>Inicia sesión</Text>
              <ErrorBox text={error} />
              <Text style={styles.label}>Correo</Text>
              <TextInput testID="email" value={email} onChangeText={setEmail} autoCapitalize="none" autoComplete="email"
                keyboardType="email-address" returnKeyType="next" style={styles.input} placeholder="tucorreo@ejemplo.mx"
                onSubmitEditing={() => passwordRef.current?.focus()} />
              <Text style={styles.label}>Contraseña</Text>
              <PasswordInput ref={passwordRef} testID="password" value={password} onChangeText={setPassword}
                autoComplete="password" returnKeyType="go" onSubmitEditing={submit} placeholder="••••••••" />
              <PrimaryButton testID="login-submit" label="Ingresar" busy={busy} disabled={!email || !password} onPress={submit} />
              <LinkButton testID="go-activate" label="¿Tu médico te registró? Activar mi cuenta"
                onPress={() => { setError(""); setMode({ kind: "activate" }); }} />
            </>
          )}

          {(mode.kind === "code" || mode.kind === "setup") && (
            <>
              <Text style={styles.title}>
                {mode.kind === "setup" ? "Protege tu cuenta" : "Verificación en dos pasos"}</Text>
              {mode.kind === "setup" ? (
                <>
                  <Text style={styles.text}>
                    Es la primera vez que entras desde este teléfono. Configura una app autenticadora; después sólo
                    te pediremos el código cuando entres desde otro teléfono.</Text>
                  <AuthenticatorSetup secret={mode.secret} otpauthUrl={mode.otpauthUrl} />
                </>
              ) : (
                <Text style={styles.text}>
                  Estás entrando desde un teléfono nuevo. Abre tu app autenticadora (Google Authenticator) y escribe
                  el código de 6 dígitos de CardioDetect.</Text>
              )}
              <ErrorBox text={error} />
              <CodeInput value={code} onChange={setCode} onSubmit={verify} />
              <PrimaryButton testID="mfa-submit" label="Verificar" busy={busy} disabled={code.length !== 6} onPress={verify} />
              <LinkButton label="Volver" onPress={backToLogin} />
            </>
          )}

          {mode.kind === "activate" && (
            <ActivateAccount initialEmail={email} onDone={enter} onCancel={backToLogin} />
          )}
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}
