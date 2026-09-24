import { useEffect, useState } from "react";
import { View, Text, ScrollView, TouchableOpacity, ActivityIndicator } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";
import { CONSEJO_FOTO } from "./HomeScreen";

const CLASSES = ["MI", "HB", "PMI", "Normal"];

const fechaCorta = (iso: string) =>
  new Date(iso).toLocaleDateString("es-MX", { day: "numeric", month: "long" });


export function StudyDetailScreen({ id, navigate }: { id: string; navigate: (s: string, p?: any) => void }) {
  const [study, setStudy] = useState<any>(null);
  useEffect(() => { api.study(id).then(setStudy).catch(() => {}); }, [id]);

  if (!study) return <View style={{ flex: 1, backgroundColor: colors.bg, padding: 20 }}><ActivityIndicator color={colors.blue} /></View>;
  const pred = study.prediction;

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20 }}>
      <TouchableOpacity onPress={() => navigate("studies")}><Text style={{ color: colors.blue, marginBottom: 8 }}>← Mis estudios</Text></TouchableOpacity>
      <Text style={{ fontSize: 22, fontWeight: "800", color: colors.navy }}>Resultado del ECG</Text>
      <Text style={{ color: colors.text2, marginBottom: 12 }}>{new Date(study.created_at).toLocaleString()}</Text>

      {/* Lo que el paciente hace después de leer un resultado: preguntar. */}
      <TouchableOpacity testID="preguntar-estudio" accessibilityRole="button"
        accessibilityLabel="Preguntar a mi médico sobre este estudio"
        onPress={() => navigate("messages", {
          anchor: { kind: "study", id: study.id, label: `ECG del ${fechaCorta(study.created_at)}` },
        })}
        style={{ backgroundColor: colors.blueSoft, borderRadius: 12, padding: 14, marginBottom: 16 }}>
        <Text style={{ color: colors.blue, fontWeight: "700", textAlign: "center" }}>
          Preguntar a mi médico sobre este estudio</Text>
      </TouchableOpacity>

      {study.status === "validado" && (
        <View style={{ backgroundColor: colors.greenSoft, borderRadius: 12, padding: 12, marginBottom: 14 }}>
          <Text style={{ color: colors.green, fontWeight: "700" }}>Validado por tu médico ✓</Text>
          <Text style={{ color: colors.green }}>Diagnóstico final: {study.validation?.final_class}</Text>
        </View>
      )}

      {pred ? (
        <View style={card}>
          <Text style={{ color: colors.text2, fontSize: 13, marginBottom: 6 }}>Prediagnóstico asistido por IA</Text>
          <View style={{ marginBottom: 12 }}><ClassBadge cls={pred.predicted_class} /></View>
          {CLASSES.map((c) => {
            const v = Math.round((pred.confidence?.[c] ?? 0) * 100);
            return (
              <View key={c} style={{ marginBottom: 8 }}>
                <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
                  <Text style={{ fontSize: 13 }}>{c}</Text><Text style={{ color: colors.text2, fontSize: 13 }}>{v}%</Text>
                </View>
                <View style={{ height: 8, backgroundColor: "#EEF2F8", borderRadius: 6 }}>
                  <View style={{ width: `${v}%`, height: 8, borderRadius: 6, backgroundColor: c === pred.predicted_class ? colors.blue : "#C7D2E5" }} />
                </View>
              </View>
            );
          })}
          {pred.anomalies?.length > 0 && (
            <View style={{ marginTop: 10 }}>
              <Text style={{ fontWeight: "700", color: colors.navy, marginBottom: 4 }}>Hallazgos</Text>
              {pred.anomalies.map((a: any, i: number) => (
                <Text key={i} style={{ color: colors.text2, fontSize: 13 }}>• {a.lead} · {a.label}</Text>
              ))}
            </View>
          )}
          <Text style={{ color: colors.muted, fontSize: 12, marginTop: 10 }}>
            Este resultado es orientativo y debe ser confirmado por tu médico.</Text>
        </View>
      ) : study.ia_error ? (
        <View testID="foto-no-leida" style={{ backgroundColor: colors.amberSoft, borderRadius: 12, padding: 14 }}>
          <Text style={{ color: colors.navy, fontWeight: "700", marginBottom: 4 }}>No pudimos leer esta foto</Text>
          <Text style={{ color: colors.navy, marginBottom: 8 }}>{study.ia_error.message}</Text>
          <Text style={{ color: colors.text2, fontSize: 13 }}>{CONSEJO_FOTO}</Text>
          <TouchableOpacity accessibilityRole="button" onPress={() => navigate("home")}
            style={{ backgroundColor: colors.blue, borderRadius: 10, padding: 12, marginTop: 12 }}>
            <Text style={{ color: "#fff", fontWeight: "700", textAlign: "center" }}>Tomar otra foto</Text>
          </TouchableOpacity>
        </View>
      ) : (
        <Text style={{ color: colors.text2 }}>Tu estudio está en proceso ({study.status}).</Text>
      )}
    </ScrollView>
  );
}

const card = { backgroundColor: "#fff", borderRadius: 14, padding: 16, borderWidth: 1, borderColor: colors.border };
