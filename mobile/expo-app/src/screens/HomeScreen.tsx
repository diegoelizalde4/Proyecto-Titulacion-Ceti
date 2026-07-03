import { useEffect, useState } from "react";
import { View, Text, TouchableOpacity, ScrollView, ActivityIndicator, Alert } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { pickAndUploadEcg } from "../upload";
import { ClassBadge } from "../components/ClassBadge";

export function HomeScreen({ user, navigate }: { user: any; navigate: (s: string, p?: any) => void }) {
  const [studies, setStudies] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  function load() { api.studies().then(setStudies).catch(() => {}).finally(() => setLoading(false)); }
  useEffect(load, []);

  async function upload() {
    setUploading(true);
    try {
      const study = await pickAndUploadEcg();
      if (study) { load(); navigate("studyDetail", { id: study.id }); }
    } catch (e: any) {
      Alert.alert("Error", e.message ?? "No se pudo subir el ECG.");
    } finally { setUploading(false); }
  }

  const last = studies[0];
  const firstName = (user?.full_name ?? "").split(" ")[0];

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20 }}>
      <Text style={{ color: colors.text2 }}>Hola,</Text>
      <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy, marginBottom: 20 }}>
        {user?.full_name ?? firstName}</Text>

      {/* CTA subir ECG */}
      <View style={{ backgroundColor: colors.navy, borderRadius: 16, padding: 20, marginBottom: 18 }}>
        <Text style={{ color: "#fff", fontSize: 18, fontWeight: "800" }}>Analiza tu ECG</Text>
        <Text style={{ color: colors.muted, marginTop: 4, marginBottom: 14 }}>
          Toma o sube una foto de tu electrocardiograma.</Text>
        <TouchableOpacity testID="upload-btn" onPress={upload} disabled={uploading}
          style={{ backgroundColor: colors.blue, borderRadius: 10, padding: 13, alignItems: "center", opacity: uploading ? 0.6 : 1 }}>
          {uploading ? <ActivityIndicator color="#fff" /> :
            <Text style={{ color: "#fff", fontWeight: "700" }}>Subir ECG</Text>}
        </TouchableOpacity>
      </View>

      {/* Último estudio */}
      <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
        <Text style={{ fontWeight: "700", color: colors.navy }}>Tu último estudio</Text>
        <TouchableOpacity onPress={() => navigate("studies")}><Text style={{ color: colors.blue }}>Ver todos</Text></TouchableOpacity>
      </View>
      {loading ? <ActivityIndicator color={colors.blue} /> : !last ? (
        <Text style={{ color: colors.text2 }}>Aún no tienes estudios. Sube tu primer ECG.</Text>
      ) : (
        <TouchableOpacity onPress={() => navigate("studyDetail", { id: last.id })}
          style={card}>
          <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
            <Text style={{ color: colors.text2 }}>ECG · {new Date(last.created_at).toLocaleDateString()}</Text>
            {last.prediction ? <ClassBadge cls={last.prediction.predicted_class} /> :
              <Text style={{ color: colors.amber }}>{last.status}</Text>}
          </View>
        </TouchableOpacity>
      )}
    </ScrollView>
  );
}

const card = {
  backgroundColor: "#fff", borderRadius: 14, padding: 16,
  borderWidth: 1, borderColor: colors.border,
};
