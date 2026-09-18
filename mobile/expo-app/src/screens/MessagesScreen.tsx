// Conversación del paciente con su equipo médico.
//
// Un solo hilo: escriben el paciente y los médicos que llevan su expediente.
// Desde el detalle de un estudio o de una receta se llega aquí con la referencia
// ya puesta, que es como la gente pregunta: señalando algo concreto.
//
// Se relee cada 20 s mientras la pantalla está abierta. Sin conexión permanente:
// para un mensaje cada varias horas no compensa, y el teléfono gasta menos.
import { useCallback, useEffect, useRef, useState } from "react";
import {
  View, Text, TextInput, FlatList, ActivityIndicator, TouchableOpacity,
} from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { Icon } from "../components/Icon";
import { useKeyboardOverlap } from "../useKeyboardOverlap";

const RECARGA_MS = 20_000;
const hora = (iso: string) =>
  new Date(iso).toLocaleString("es-MX", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

interface Props {
  /** Referencia con la que se abrió la pantalla (desde un estudio o una receta). */
  anchor?: { kind: "study" | "prescription"; id: string; label: string };
}

export function MessagesScreen({ anchor }: Props) {
  const [thread, setThread] = useState<any[]>([]);
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [referencia, setReferencia] = useState(anchor);
  const lista = useRef<FlatList<any>>(null);
  // El teclado no debe tapar lo que se escribe: la pantalla se sube lo que el
  // teclado la cubre (ver useKeyboardOverlap: en Android 16 la ventana no se encoge).
  const raiz = useRef<View>(null);
  const tapado = useKeyboardOverlap(raiz);
  useEffect(() => {
    if (tapado > 0) lista.current?.scrollToEnd({ animated: true });
  }, [tapado]);

  const cargar = useCallback(async () => {
    try {
      const res = await api.messages();
      setThread(res.data);
      setError("");
      // Abrir la conversación cuenta como leerla.
      if (res.unread > 0) await api.readMessages();
    } catch {
      setError("No se pudo cargar la conversación.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    cargar();
    const t = setInterval(cargar, RECARGA_MS);
    return () => clearInterval(t);
  }, [cargar]);

  async function enviar() {
    const body = text.trim();
    if (!body || sending) return;
    setSending(true);
    try {
      await api.sendMessage({
        body,
        ...(referencia?.kind === "study" ? { study_id: referencia.id } : {}),
        ...(referencia?.kind === "prescription" ? { prescription_id: referencia.id } : {}),
      });
      setText(""); setReferencia(undefined);
      await cargar();
      lista.current?.scrollToEnd({ animated: true });
    } catch (e: any) {
      setError(e?.message ?? "No se pudo enviar el mensaje.");
    } finally {
      setSending(false);
    }
  }

  return (
    <View ref={raiz} testID="mensajes-pantalla" style={{ flex: 1, backgroundColor: colors.bg, paddingBottom: tapado }}>
      <View style={{ padding: 20, paddingBottom: 8 }}>
        <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy }}>Mensajes</Text>
        <Text style={{ color: colors.text2, fontSize: 13, marginTop: 4 }}>
          Escríbele a tu médico dudas sobre tus estudios o tu tratamiento. No es un servicio de
          urgencias: si tienes dolor en el pecho o te falta el aire, llama al 911.
        </Text>
      </View>

      {error ? (
        <Text testID="mensajes-error" style={{ color: colors.red, paddingHorizontal: 20, paddingBottom: 6 }}>{error}</Text>
      ) : null}

      {loading ? <ActivityIndicator color={colors.blue} /> : (
        <FlatList ref={lista} data={thread} keyExtractor={(m) => m.id}
          contentContainerStyle={{ padding: 20, paddingTop: 4, flexGrow: 1 }}
          onContentSizeChange={() => lista.current?.scrollToEnd({ animated: false })}
          ListEmptyComponent={
            <Text style={{ color: colors.text2 }}>
              Todavía no hay mensajes. Escribe tu duda y tu médico la verá en su panel.
            </Text>}
          renderItem={({ item }) => {
            const mio = item.sender_role === "patient";
            return (
              <View style={{ alignItems: mio ? "flex-end" : "flex-start", marginBottom: 10 }}>
                <View style={{
                  maxWidth: "85%", padding: 12, borderRadius: 14,
                  backgroundColor: mio ? colors.blueSoft : "#fff",
                  borderWidth: mio ? 0 : 1, borderColor: colors.border,
                }}>
                  {item.anchor ? (
                    <Text style={{ color: colors.blue, fontWeight: "700", fontSize: 12, marginBottom: 4 }}>
                      📎 {item.anchor.label}</Text>
                  ) : null}
                  <Text style={{ color: colors.text, fontSize: 15, lineHeight: 21 }}>{item.body}</Text>
                  <Text style={{ color: colors.text2, fontSize: 11, marginTop: 6 }}>
                    {mio ? "Tú" : item.sender_name} · {hora(item.created_at)}</Text>
                </View>
              </View>
            );
          }} />
      )}

      <View style={{ borderTopWidth: 1, borderTopColor: colors.border, backgroundColor: "#fff", padding: 12 }}>
        {referencia ? (
          <View style={{ flexDirection: "row", alignItems: "center", gap: 8, marginBottom: 8 }}>
            <Text style={{ color: colors.blue, fontWeight: "700", fontSize: 12, flex: 1 }}>
              📎 Sobre: {referencia.label}</Text>
            <TouchableOpacity testID="quitar-referencia" accessibilityRole="button"
              accessibilityLabel="Quitar la referencia" onPress={() => setReferencia(undefined)}>
              <Text style={{ color: colors.text2, fontWeight: "800" }}>✕</Text>
            </TouchableOpacity>
          </View>
        ) : null}
        <View style={{ flexDirection: "row", alignItems: "flex-end", gap: 8 }}>
          <TextInput testID="mensaje" value={text} onChangeText={setText} multiline maxLength={2000}
            placeholder="Escribe tu mensaje…" accessibilityLabel="Mensaje"
            style={{
              flex: 1, minHeight: 44, maxHeight: 120, borderWidth: 1, borderColor: colors.border,
              borderRadius: 12, paddingHorizontal: 12, paddingVertical: 10, color: colors.text, fontSize: 15,
            }} />
          <TouchableOpacity testID="enviar" accessibilityRole="button" accessibilityLabel="Enviar mensaje"
            disabled={!text.trim() || sending} onPress={enviar}
            style={{
              backgroundColor: !text.trim() || sending ? colors.muted : colors.blue,
              borderRadius: 12, paddingHorizontal: 16, height: 44, alignItems: "center", justifyContent: "center",
            }}>
            <Icon name="chevronRight" size={22} color="#fff" />
          </TouchableOpacity>
        </View>
      </View>
    </View>
  );
}
