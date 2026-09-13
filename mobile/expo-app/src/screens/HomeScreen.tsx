import { useEffect, useState } from "react";
import { View, Text, TouchableOpacity, ScrollView, ActivityIndicator, Alert } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { pickAndUploadEcg, type FuenteImagen } from "../upload";
import { ClassBadge } from "../components/ClassBadge";
import { Icon } from "../components/Icon";
import { Mascot } from "../components/Brand";

export function HomeScreen({ user, navigate }: { user: any; navigate: (s: string, p?: any) => void }) {
  const [studies, setStudies] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  function load() { api.studies().then(setStudies).catch(() => {}).finally(() => setLoading(false)); }
  useEffect(load, []);

  async function upload(fuente: FuenteImagen) {
    setUploading(true);
    try {
      const study = await pickAndUploadEcg(fuente);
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
        <View style={{ flexDirection: "row", alignItems: "center" }}>
          <View style={{ flex: 1 }}>
            <Text style={{ color: "#fff", fontSize: 18, fontWeight: "800" }}>Analiza tu ECG</Text>
            <Text style={{ color: colors.muted, marginTop: 4, marginBottom: 4 }}>
              Apunta la cámara a tu electrocardiograma impreso.</Text>
          </View>
          <Mascot size={64} />
        </View>
        <Text style={{ color: colors.muted, fontSize: 12, marginBottom: 14 }}>
          La cámara detecta la hoja y recorta sólo el trazado. Ponlo sobre una superficie plana, con
          buena luz y sin reflejos, y revisa que se vean las 12 derivaciones.</Text>

        {uploading ? (
          <View style={{ backgroundColor: colors.blue, borderRadius: 12, padding: 16, alignItems: "center", opacity: 0.6 }}>
            <ActivityIndicator color="#fff" />
            <Text style={{ color: "#fff", marginTop: 6 }}>Analizando tu ECG…</Text>
          </View>
        ) : (
          <>
            <TouchableOpacity testID="upload-scan" onPress={() => upload("escaner")}
              style={{ backgroundColor: colors.blue, borderRadius: 12, padding: 16, alignItems: "center",
                flexDirection: "row", justifyContent: "center", gap: 10 }}>
              <Icon name="scan" color="#fff" size={26} />
              <Text style={{ color: "#fff", fontWeight: "800", fontSize: 16 }}>Escanear ECG</Text>
            </TouchableOpacity>
            <View style={{ flexDirection: "row", gap: 10, marginTop: 10 }}>
              <TouchableOpacity testID="upload-camera" onPress={() => upload("camara")}
                style={{ flex: 1, backgroundColor: "rgba(255,255,255,0.14)", borderRadius: 10, padding: 12,
                  alignItems: "center", flexDirection: "row", justifyContent: "center", gap: 8 }}>
                <Icon name="camera" color="#fff" size={20} />
                <Text style={{ color: "#fff", fontWeight: "700" }}>Foto manual</Text>
              </TouchableOpacity>
              <TouchableOpacity testID="upload-btn" onPress={() => upload("galeria")}
                style={{ flex: 1, backgroundColor: "rgba(255,255,255,0.14)", borderRadius: 10, padding: 12,
                  alignItems: "center", flexDirection: "row", justifyContent: "center", gap: 8 }}>
                <Icon name="image" color="#fff" size={20} />
                <Text style={{ color: "#fff", fontWeight: "700" }}>Galería</Text>
              </TouchableOpacity>
            </View>
          </>
        )}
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
