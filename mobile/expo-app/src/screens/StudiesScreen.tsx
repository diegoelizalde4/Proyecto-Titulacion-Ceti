import { useEffect, useState } from "react";
import { View, Text, FlatList, TouchableOpacity, ActivityIndicator } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { EstadoEstudio } from "../components/EstadoEstudio";

export function StudiesScreen({ navigate }: { navigate: (s: string, p?: any) => void }) {
  const [studies, setStudies] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { api.studies().then(setStudies).catch(() => {}).finally(() => setLoading(false)); }, []);

  return (
    <View style={{ flex: 1, backgroundColor: colors.bg, padding: 20 }}>
      <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy, marginBottom: 14 }}>Mis estudios</Text>
      {loading ? <ActivityIndicator color={colors.blue} /> :
        studies.length === 0 ? (
          <Text style={{ color: colors.text2 }}>No tienes estudios todavía.</Text>
        ) : (
          <FlatList data={studies} keyExtractor={(s) => s.id}
            renderItem={({ item }) => (
              <TouchableOpacity onPress={() => navigate("studyDetail", { id: item.id })}
                style={{ backgroundColor: "#fff", borderRadius: 14, padding: 16, marginBottom: 10, borderWidth: 1, borderColor: colors.border }}>
                <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
                  <Text style={{ fontWeight: "700", color: colors.navy }}>
                    ECG · {new Date(item.created_at).toLocaleDateString()}</Text>
                  {/* En qué va el estudio; el diagnóstico sólo cuando el médico lo valida. */}
                  <EstadoEstudio study={item} />
                </View>
              </TouchableOpacity>
            )} />
        )}
    </View>
  );
}
