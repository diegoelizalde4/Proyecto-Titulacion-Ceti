// Primer acceso de un paciente que dio de alta su médico: código de activación,
// contraseña nueva y autenticador. Al terminar, el teléfono queda de confianza.
import { useState } from "react";
import { View, Text, TextInput } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { deviceName } from "../deviceTrust";
import { AuthenticatorSetup, CodeInput, ErrorBox, LinkButton, PrimaryButton, authStyles as styles } from "./SecondFactor";

type Step = "code" | "password" | "authenticator";
const STEP_NUMBER: Record<Step, number> = { code: 1, password: 2, authenticator: 3 };

interface Started { activation_token: string; secret: string; otpauth_url: string; full_name: string }

/** Mismas reglas que el servidor, para avisar antes de enviar. */
function passwordProblem(password: string, confirm: string): string {
  if (password.length < 8) return "La contraseña debe tener al menos 8 caracteres.";
  if (!/[A-Za-z]/.test(password) || !/\d/.test(password)) return "Combina letras y números.";
  if (password !== confirm) return "Las contraseñas no coinciden.";
  return "";
}

export function ActivateAccount({ initialEmail, onDone, onCancel }:
  { initialEmail: string; onDone: (session: any, email: string) => Promise<void>; onCancel: () => void }) {
  const [step, setStep] = useState<Step>("code");
  const [email, setEmail] = useState(initialEmail);
  const [activationCode, setActivationCode] = useState("");
  const [started, setStarted] = useState<Started | null>(null);
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const go = (next: Step) => { setError(""); setStep(next); };

  async function checkActivationCode() {
    setError(""); setBusy(true);
    try {
      setStarted(await api.activationStart(email.trim(), activationCode));
      setStep("password");
    } catch (e: any) {
      setError(e.status ? e.message : "No se pudo verificar el código. Revisa tu conexión.");
    } finally { setBusy(false); }
  }

  function checkPassword() {
    const problem = passwordProblem(password, confirm);
    if (problem) { setError(problem); return; }
    setCode("");
    go("authenticator");
  }

  async function finish() {
    if (!started) return;
    setError(""); setBusy(true);
    try {
      const session = await api.activationComplete({
        activation_token: started.activation_token, password, code, device_name: deviceName(),
      });
      await onDone(session, email.trim());
    } catch (e: any) {
      setCode("");
      const passwordError = e.errors?.password?.[0];
      if (passwordError) { setStep("password"); setError(passwordError); }
      else if (e.status === 401 && /expir/i.test(e.message)) { setStep("code"); setError(e.message); }
      else setError(e.status ? e.message : "No se pudo activar tu cuenta. Revisa tu conexión.");
    } finally { setBusy(false); }
  }

  const firstName = (started?.full_name ?? "").split(" ")[0];

  return (
    <View>
      <Text style={{ color: colors.blue, fontWeight: "700", fontSize: 12, marginBottom: 4 }}>
        PASO {STEP_NUMBER[step]} DE 3</Text>

      {step === "code" && (
        <>
          <Text style={styles.title}>Activa tu cuenta</Text>
          <Text style={styles.text}>
            Al registrarte, tu médico te dio un código de activación. Escríbelo junto con tu correo.</Text>
          <ErrorBox text={error} />
          <Text style={styles.label}>Correo</Text>
          <TextInput testID="activate-email" value={email} onChangeText={setEmail} autoCapitalize="none"
            autoComplete="email" keyboardType="email-address" style={styles.input} placeholder="tucorreo@ejemplo.mx" />
          <Text style={styles.label}>Código de activación</Text>
          <TextInput testID="activation-code" value={activationCode} autoCapitalize="characters" autoCorrect={false}
            onChangeText={(t) => setActivationCode(t.toUpperCase())} maxLength={9} placeholder="ABCD-EFGH"
            style={{ ...styles.input, fontSize: 20, letterSpacing: 3, textAlign: "center", fontWeight: "700" }}
            returnKeyType="next" onSubmitEditing={checkActivationCode} />
          <PrimaryButton testID="activation-next" label="Continuar" busy={busy} onPress={checkActivationCode}
            disabled={!email.trim() || activationCode.replace(/[^A-Z0-9]/g, "").length < 8} />
        </>
      )}

      {step === "password" && (
        <>
          <Text style={styles.title}>{firstName ? `Hola, ${firstName}` : "Crea tu contraseña"}</Text>
          <Text style={styles.text}>
            Crea la contraseña con la que entrarás a CardioDetect. Usa al menos 8 caracteres, con letras y números.</Text>
          <ErrorBox text={error} />
          <Text style={styles.label}>Contraseña nueva</Text>
          <TextInput testID="new-password" value={password} onChangeText={setPassword} secureTextEntry
            autoComplete="password-new" style={styles.input} placeholder="••••••••" />
          <Text style={styles.label}>Repite la contraseña</Text>
          <TextInput testID="confirm-password" value={confirm} onChangeText={setConfirm} secureTextEntry
            autoComplete="password-new" style={styles.input} placeholder="••••••••"
            returnKeyType="next" onSubmitEditing={checkPassword} />
          <PrimaryButton testID="password-next" label="Continuar" onPress={checkPassword} disabled={!password || !confirm} />
          <LinkButton label="Atrás" onPress={() => go("code")} />
        </>
      )}

      {step === "authenticator" && started && (
        <>
          <Text style={styles.title}>Protege tu cuenta</Text>
          <Text style={styles.text}>
            Tus datos de salud se protegen con un segundo paso. Sólo te pediremos el código cuando entres desde un
            teléfono nuevo.</Text>
          <AuthenticatorSetup secret={started.secret} otpauthUrl={started.otpauth_url} />
          <ErrorBox text={error} />
          <CodeInput value={code} onChange={setCode} onSubmit={finish} />
          <PrimaryButton testID="activation-finish" label="Activar mi cuenta" busy={busy}
            disabled={code.length !== 6} onPress={finish} />
          <LinkButton label="Atrás" onPress={() => go("password")} />
        </>
      )}

      <LinkButton testID="activation-cancel" label="Ya tengo cuenta: iniciar sesión" onPress={onCancel} />
    </View>
  );
}
