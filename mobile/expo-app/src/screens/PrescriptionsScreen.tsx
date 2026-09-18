import { useEffect, useState } from "react";
import { View, Text, FlatList, ActivityIndicator, TouchableOpacity } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { Icon } from "../components/Icon";

const fecha = (iso: string) => new Date(iso).toLocaleDateString();

export function PrescriptionsScreen({ navigate }: { navigate?: (s: string, p?: any) => void }) {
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
              <TouchableOpacity testID={`rx-${item.id}`} accessibilityRole="button"
                accessibilityLabel={`Abrir receta del ${fecha(item.created_at)}`}
                onPress={() => navigate?.("prescriptionDetail", { prescription: item })}
                style={{ backgroundColor: "#fff", borderRadius: 14, padding: 16, marginBottom: 10, borderWidth: 1, borderColor: colors.border }}>
                <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
                  <Text style={{ fontWeight: "700", color: colors.navy }}>Receta · {fecha(item.created_at)}</Text>
                  <Text style={{ color: item.status === "signed" ? colors.green : colors.amber, fontWeight: "700", fontSize: 12 }}>
                    {item.status === "signed" ? "Firmada" : "Borrador"}</Text>
                </View>
                {item.doctor_name ? <Text style={{ color: colors.text2, fontSize: 12, marginTop: 2 }}>{item.doctor_name}</Text> : null}
                {item.items?.map((it: any, i: number) => (
                  <Text key={i} style={{ color: colors.text2, fontSize: 13, marginTop: 4 }}>
                    • {it.medication_name ?? it.medication_key} · {it.dose} · {it.frequency} · vía {String(it.route).toLowerCase()} · {it.duration}</Text>
                ))}
                {item.diet_recommendations ? (
                  <Text style={{ color: colors.text2, fontSize: 13, marginTop: 6 }}>🥗 {item.diet_recommendations}</Text>
                ) : null}
                <View style={{ flexDirection: "row", alignItems: "center", marginTop: 10, gap: 4 }}>
                  <Text style={{ color: colors.blue, fontWeight: "700", fontSize: 13 }}>Ver receta</Text>
                  <Icon name="chevronRight" size={16} color={colors.blue} />
                </View>
              </TouchableOpacity>
            )} />
        )}
    </View>
  );
}
