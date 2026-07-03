import { useEffect, useState } from "react";
import { View, Text, FlatList, ActivityIndicator } from "react-native";
import { colors } from "../theme";
import { api } from "../api";

export function PrescriptionsScreen() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { api.prescriptions().then(setItems).catch(() => {}).finally(() => setLoading(false)); }, []);

  return (
    <View style={{ flex: 1, backgroundColor: colors.bg, padding: 20 }}>
      <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy, marginBottom: 14 }}>Mis recetas</Text>
      {loading ? <ActivityIndicator color={colors.blue} /> :
        items.length === 0 ? (
          <Text style={{ color: colors.text2 }}>No tienes recetas emitidas todavía.</Text>
        ) : (
          <FlatList data={items} keyExtractor={(r) => r.id}
            renderItem={({ item }) => (
              <View style={{ backgroundColor: "#fff", borderRadius: 14, padding: 16, marginBottom: 10, borderWidth: 1, borderColor: colors.border }}>
                <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
                  <Text style={{ fontWeight: "700", color: colors.navy }}>
                    Receta · {new Date(item.created_at).toLocaleDateString()}</Text>
                  <Text style={{ color: item.status === "signed" ? colors.green : colors.amber, fontWeight: "700", fontSize: 12 }}>
                    {item.status === "signed" ? "Firmada" : "Borrador"}</Text>
                </View>
                {item.items?.map((it: any, i: number) => (
                  <Text key={i} style={{ color: colors.text2, fontSize: 13, marginTop: 4 }}>
                    • {it.dose} · {it.frequency} · {it.duration}</Text>
                ))}
                {item.diet_recommendations ? (
                  <Text style={{ color: colors.text2, fontSize: 13, marginTop: 6 }}>🥗 {item.diet_recommendations}</Text>
                ) : null}
              </View>
            )} />
        )}
    </View>
  );
}
