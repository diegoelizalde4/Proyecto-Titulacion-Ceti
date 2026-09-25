// Alerta al paciente cuando su estudio podría ser grave.
//
// El paciente ya no ve el prediagnóstico de la IA (clase, porcentajes,
// hallazgos): sin la revisión de su médico no es un resultado. Pero si el
// estudio es de riesgo alto, el servidor manda `alert` y la app le dice que
// podría ser grave, que su médico ya fue avisado y qué precauciones tomar. Sin
// diagnóstico: la decisión clínica es del médico.
import { Linking, Modal, ScrollView, Text, TouchableOpacity, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { colors } from "../theme";
import { Icon } from "./Icon";

export const TITULO_ALERTA = "Tu electrocardiograma podría mostrar algo grave";
const MENSAJE_POR_OMISION = "La revisión automática de tu electrocardiograma encontró algo que podría ser grave. " +
  "Tu médico ya recibió un aviso urgente. Esto todavía no es un diagnóstico.";

export const SINTOMAS = [
  "Dolor, presión u opresión en el pecho",
  "Falta de aire",
  "Sudor frío, náusea o mareo",
  "Desmayo o palpitaciones muy fuertes",
];

export const PRECAUCIONES = [
  "No manejes tú: pide que alguien te lleve.",
  "Mientras tanto, siéntate o recuéstate y evita esfuerzos.",
  "Ten tu teléfono a la mano: tu médico puede buscarte.",
];

const llamar911 = () => { void Linking.openURL("tel:911").catch(() => {}); };

function Precauciones({ onEscribir }: { onEscribir?: () => void }) {
  return (
    <>
      <Text style={{ color: colors.navy, fontWeight: "800", marginTop: 14, marginBottom: 6 }}>
        Llama al 911 o ve a urgencias de inmediato si tienes:</Text>
      {SINTOMAS.map((s) => (
        <Text key={s} style={{ color: colors.navy, fontSize: 15, marginBottom: 3 }}>•  {s}</Text>
      ))}
      <View style={{ marginTop: 10 }}>
        {PRECAUCIONES.map((p) => (
          <Text key={p} style={{ color: colors.text2, fontSize: 14, marginBottom: 3 }}>{p}</Text>
        ))}
      </View>
      <TouchableOpacity testID="llamar-911" accessibilityRole="button" accessibilityLabel="Llamar al 911"
        onPress={llamar911}
        style={{ backgroundColor: colors.red, borderRadius: 12, padding: 15, marginTop: 16,
          flexDirection: "row", justifyContent: "center", alignItems: "center", gap: 10 }}>
        <Icon name="phone" color="#fff" size={22} />
        <Text style={{ color: "#fff", fontWeight: "800", fontSize: 17 }}>Llamar al 911</Text>
      </TouchableOpacity>
      {onEscribir && (
        <TouchableOpacity testID="escribir-medico" accessibilityRole="button" onPress={onEscribir}
          style={{ borderWidth: 1, borderColor: colors.red, borderRadius: 12, padding: 13, marginTop: 10 }}>
          <Text style={{ color: colors.red, fontWeight: "700", textAlign: "center", fontSize: 15 }}>
            Escribir a mi médico</Text>
        </TouchableOpacity>
      )}
    </>
  );
}

/** Tarjeta en el detalle del estudio, mientras el médico no lo valida. */
export function TarjetaAlerta({ message, onEscribir }: { message?: string; onEscribir?: () => void }) {
  return (
    <View testID="alerta-grave" accessibilityRole="alert"
      style={{ backgroundColor: colors.redSoft, borderRadius: 14, padding: 16, marginBottom: 16,
        borderLeftWidth: 5, borderLeftColor: colors.red }}>
      <View style={{ flexDirection: "row", alignItems: "center", gap: 10, marginBottom: 6 }}>
        <Icon name="alert" color={colors.red} size={26} />
        <Text style={{ flex: 1, color: colors.red, fontWeight: "800", fontSize: 17 }}>{TITULO_ALERTA}</Text>
      </View>
      <Text style={{ color: colors.navy, fontSize: 15 }}>{message ?? MENSAJE_POR_OMISION}</Text>
      <Precauciones onEscribir={onEscribir} />
    </View>
  );
}

/** Pantalla completa justo después de subir la foto. */
export function AlertaGraveModal({ visible, message, onEntendido, onEscribir }:
  { visible: boolean; message?: string; onEntendido: () => void; onEscribir?: () => void }) {
  const insets = useSafeAreaInsets();
  return (
    <Modal visible={visible} animationType="fade" statusBarTranslucent onRequestClose={onEntendido}>
      <ScrollView testID="alerta-grave-modal" style={{ flex: 1, backgroundColor: "#fff" }}
        contentContainerStyle={{ paddingTop: insets.top + 24, paddingBottom: insets.bottom + 24, paddingHorizontal: 22 }}>
        <View accessibilityRole="alert" style={{ alignItems: "center", marginBottom: 12 }}>
          <View style={{ width: 76, height: 76, borderRadius: 38, backgroundColor: colors.redSoft,
            alignItems: "center", justifyContent: "center", marginBottom: 14 }}>
            <Icon name="alert" color={colors.red} size={40} />
          </View>
          <Text style={{ color: colors.red, fontWeight: "800", fontSize: 23, textAlign: "center" }}>{TITULO_ALERTA}</Text>
        </View>
        <Text style={{ color: colors.navy, fontSize: 16, textAlign: "center" }}>{message ?? MENSAJE_POR_OMISION}</Text>
        <Precauciones onEscribir={onEscribir} />
        <TouchableOpacity testID="alerta-entendido" accessibilityRole="button" onPress={onEntendido}
          style={{ padding: 14, marginTop: 8 }}>
          <Text style={{ color: colors.text2, fontWeight: "700", textAlign: "center", fontSize: 15 }}>Entendido</Text>
        </TouchableOpacity>
      </ScrollView>
    </Modal>
  );
}
