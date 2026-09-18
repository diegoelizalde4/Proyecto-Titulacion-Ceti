import { useState } from "react";
import { View, Text, ScrollView, TouchableOpacity, Alert } from "react-native";
import { colors } from "../theme";
import { Icon } from "../components/Icon";
import { alarmLabel, openMedicationAlarm } from "../alarm";

export function PrescriptionDetailScreen({ prescription: rx, navigate }:
  { prescription: any; navigate: (s: string, p?: any) => void }) {
  const [opening, setOpening] = useState<number | null>(null);

  async function alarm(item: any, i: number) {
    setOpening(i);
    const result = await openMedicationAlarm(alarmLabel(item));
    setOpening(null);
    if (result === "unsupported") {
      Alert.alert("No se pudo abrir el reloj",
        `Crea la alarma a mano en la app Reloj con la etiqueta «${alarmLabel(item)}» (${item.frequency}).`);
    }
  }

  if (!rx) return null;
  const signed = rx.status === "signed";

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20, paddingBottom: 32 }}>
      <TouchableOpacity testID="back-prescriptions" onPress={() => navigate("prescriptions")} accessibilityRole="button">
        <Text style={{ color: colors.blue, marginBottom: 8 }}>← Mis recetas</Text>
      </TouchableOpacity>
      <Text style={{ fontSize: 22, fontWeight: "800", color: colors.navy }}>Receta médica</Text>
      <Text style={{ color: colors.text2 }}>{new Date(rx.created_at).toLocaleString()}</Text>

      <TouchableOpacity testID="preguntar-receta" accessibilityRole="button"
        accessibilityLabel="Preguntar a mi médico sobre esta receta"
        onPress={() => navigate("messages", {
          anchor: {
            kind: "prescription", id: rx.id,
            label: `Receta del ${new Date(rx.created_at).toLocaleDateString("es-MX", { day: "numeric", month: "long" })}`,
          },
        })}
        style={{ backgroundColor: colors.blueSoft, borderRadius: 12, padding: 14, marginTop: 14 }}>
        <Text style={{ color: colors.blue, fontWeight: "700", textAlign: "center" }}>
          Preguntar a mi médico sobre esta receta</Text>
      </TouchableOpacity>

      <View style={[card, { marginTop: 14, flexDirection: "row", justifyContent: "space-between", alignItems: "center" }]}>
        <View style={{ flex: 1 }}>
          <Text style={{ color: colors.text2, fontSize: 12 }}>Recetó</Text>
          <Text style={{ color: colors.navy, fontSize: 16, fontWeight: "700" }}>{rx.doctor_name || "Tu médico"}</Text>
          {rx.signed_at ? <Text style={{ color: colors.text2, fontSize: 12 }}>Firmada el {new Date(rx.signed_at).toLocaleDateString()}</Text> : null}
        </View>
        <View style={{ backgroundColor: signed ? colors.greenSoft : colors.amberSoft, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4 }}>
          <Text style={{ color: signed ? colors.green : colors.amber, fontWeight: "700", fontSize: 12 }}>{signed ? "Firmada" : "Borrador"}</Text>
        </View>
      </View>
      {!signed && (
        <Text style={{ color: colors.amber, fontSize: 13, marginTop: 8 }}>
          Tu médico todavía no firma esta receta. Espera a que la firme antes de surtirla.</Text>
      )}

      <Text style={{ fontSize: 16, fontWeight: "800", color: colors.navy, marginTop: 18, marginBottom: 8 }}>Medicamentos</Text>
      {rx.items?.map((it: any, i: number) => (
        <View key={i} style={[card, { marginBottom: 10 }]}>
          <View style={{ flexDirection: "row", gap: 10, alignItems: "flex-start" }}>
            <View style={{ backgroundColor: colors.blueSoft, borderRadius: 10, padding: 8 }}>
              <Icon name="pill" size={20} color={colors.blue} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ fontSize: 16, fontWeight: "700", color: colors.navy }}>{it.medication_name ?? it.medication_key}</Text>
              {it.presentation ? <Text style={{ color: colors.text2, fontSize: 13 }}>{it.presentation}</Text> : null}
            </View>
          </View>
          <Row label="Dosis" value={it.dose} />
          <Row label="Frecuencia" value={it.frequency} />
          <Row label="Vía" value={it.route} />
          <Row label="Duración" value={it.duration} />
          <TouchableOpacity testID={`alarm-${i}`} onPress={() => alarm(it, i)} disabled={opening !== null}
            accessibilityRole="button" accessibilityLabel={`Configurar alarma para medicamento: ${it.medication_name ?? it.medication_key}`}
            style={{ marginTop: 12, backgroundColor: colors.blue, borderRadius: 12, paddingVertical: 14, flexDirection: "row",
              alignItems: "center", justifyContent: "center", gap: 8, opacity: opening === i ? 0.6 : 1, minHeight: 48 }}>
            <Icon name="alarm" size={20} color="#fff" />
            <Text style={{ color: "#fff", fontWeight: "700", fontSize: 15 }}>Configurar alarma para medicamento</Text>
          </TouchableOpacity>
        </View>
      ))}

      {rx.general_instructions ? (
        <View style={[card, { marginTop: 4 }]}>
          <Text style={{ color: colors.text2, fontSize: 12 }}>Indicaciones</Text>
          <Text style={{ color: colors.navy, fontSize: 15 }}>{rx.general_instructions}</Text>
        </View>
      ) : null}
      {rx.diet_recommendations ? (
        <View style={[card, { marginTop: 10 }]}>
          <Text style={{ color: colors.text2, fontSize: 12 }}>Recomendaciones de dieta</Text>
          <Text style={{ color: colors.navy, fontSize: 15 }}>{rx.diet_recommendations}</Text>
        </View>
      ) : null}
    </ScrollView>
  );
}

function Row({ label, value }: { label: string; value?: string }) {
  return (
    <View style={{ flexDirection: "row", justifyContent: "space-between", paddingVertical: 6, borderTopWidth: 1,
      borderTopColor: colors.border, marginTop: 6 }}>
      <Text style={{ color: colors.text2 }}>{label}</Text>
      <Text style={{ color: colors.navy, fontWeight: "600", flexShrink: 1, textAlign: "right", marginLeft: 12 }}>{value || "—"}</Text>
    </View>
  );
}

const card = { backgroundColor: "#fff", borderRadius: 14, padding: 16, borderWidth: 1, borderColor: colors.border };
