// Detalle de un estudio para el paciente.
//
// Desde el 24 de septiembre la app no muestra el prediagnóstico de la IA (clase,
// porcentajes, hallazgos): sin la revisión del médico no es un resultado, y un
// porcentaje sin contexto asusta o tranquiliza sin fundamento. El servidor ya no
// lo manda. El paciente ve en qué va su estudio, el diagnóstico cuando su médico
// lo valida y, si el estudio podría ser grave, qué precauciones tomar.
import { useEffect, useState } from "react";
import { View, Text, ScrollView, TouchableOpacity, ActivityIndicator } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { ClassBadge } from "../components/ClassBadge";
import { TarjetaAlerta } from "../components/AlertaGrave";
import { estadoDe } from "../components/EstadoEstudio";
import { CONSEJO_FOTO } from "./HomeScreen";

const fechaCorta = (iso: string) =>
  new Date(iso).toLocaleDateString("es-MX", { day: "numeric", month: "long" });

export function StudyDetailScreen({ id, navigate }: { id: string; navigate: (s: string, p?: any) => void }) {
  const [study, setStudy] = useState<any>(null);
  useEffect(() => { api.study(id).then(setStudy).catch(() => {}); }, [id]);

  if (!study) return <View style={{ flex: 1, backgroundColor: colors.bg, padding: 20 }}><ActivityIndicator color={colors.blue} /></View>;
  const estado = estadoDe(study);
  const preguntar = () => navigate("messages", {
    anchor: { kind: "study", id: study.id, label: `ECG del ${fechaCorta(study.created_at)}` },
  });

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20 }}>
      <TouchableOpacity onPress={() => navigate("studies")}><Text style={{ color: colors.blue, marginBottom: 8 }}>← Mis estudios</Text></TouchableOpacity>
      <Text style={{ fontSize: 22, fontWeight: "800", color: colors.navy }}>Tu electrocardiograma</Text>
      <Text style={{ color: colors.text2, marginBottom: 14 }}>{new Date(study.created_at).toLocaleString()}</Text>

      {estado === "alerta" && <TarjetaAlerta message={study.alert.message} onEscribir={preguntar} />}

      {estado === "validado" && (
        <View testID="resultado-medico" style={{ ...card, borderColor: colors.greenSoft }}>
          <Text style={{ color: colors.green, fontWeight: "800", marginBottom: 8 }}>Revisado por tu médico ✓</Text>
          <Text style={{ color: colors.text2, fontSize: 13, marginBottom: 6 }}>Diagnóstico</Text>
          <ClassBadge cls={study.validation.final_class} />
          <Text style={{ color: colors.muted, fontSize: 12, marginTop: 10 }}>
            Si tienes dudas sobre tu resultado, pregúntale a tu médico.</Text>
        </View>
      )}

      {estado === "en_revision" && (
        <View testID="en-revision" style={card}>
          <Text style={{ color: colors.navy, fontWeight: "800", marginBottom: 6 }}>Tu médico está revisando tu estudio</Text>
          <Text style={{ color: colors.text2 }}>
            Te avisaremos cuando tenga el resultado. Mientras tanto, si te sientes mal, no esperes: busca atención.</Text>
        </View>
      )}

      {estado === "foto_no_leida" && (
        <View testID="foto-no-leida" style={{ backgroundColor: colors.amberSoft, borderRadius: 12, padding: 14 }}>
          <Text style={{ color: colors.navy, fontWeight: "700", marginBottom: 4 }}>No pudimos leer esta foto</Text>
          {study.ia_error?.message ? <Text style={{ color: colors.navy, marginBottom: 8 }}>{study.ia_error.message}</Text> : null}
          <Text style={{ color: colors.text2, fontSize: 13 }}>{CONSEJO_FOTO}</Text>
          <TouchableOpacity accessibilityRole="button" onPress={() => navigate("home")}
            style={{ backgroundColor: colors.blue, borderRadius: 10, padding: 12, marginTop: 12 }}>
            <Text style={{ color: "#fff", fontWeight: "700", textAlign: "center" }}>Tomar otra foto</Text>
          </TouchableOpacity>
        </View>
      )}

      {/* Lo que el paciente hace después de leer un resultado: preguntar. */}
      {estado !== "alerta" && (
        <TouchableOpacity testID="preguntar-estudio" accessibilityRole="button"
          accessibilityLabel="Preguntar a mi médico sobre este estudio" onPress={preguntar}
          style={{ backgroundColor: colors.blueSoft, borderRadius: 12, padding: 14, marginTop: 16 }}>
          <Text style={{ color: colors.blue, fontWeight: "700", textAlign: "center" }}>
            Preguntar a mi médico sobre este estudio</Text>
        </TouchableOpacity>
      )}
    </ScrollView>
  );
}

const card = { backgroundColor: "#fff", borderRadius: 14, padding: 16, borderWidth: 1, borderColor: colors.border };
