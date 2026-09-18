// Anuncio del administrador (mantenimiento, aviso o promoción) con su mensaje
// extendido: texto, fotos y enlaces. El texto es texto plano; los enlaces se
// abren en el navegador del teléfono.
import { useEffect, useState } from "react";
import { View, Text, ScrollView, Image, TouchableOpacity, ActivityIndicator, Linking, useWindowDimensions } from "react-native";
import { colors } from "../theme";
import { absoluteUrl, api } from "../api";

const KIND: Record<string, string> = { mantenimiento: "Mantenimiento", aviso: "Aviso", promocion: "Promoción" };
const fecha = (iso: string) =>
  new Date(iso).toLocaleString("es-MX", { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit" });

export function AnnouncementScreen({ id, onBack }: { id: string; onBack: () => void }) {
  const [a, setA] = useState<any>(null);
  const [error, setError] = useState("");
  const { width } = useWindowDimensions();

  useEffect(() => {
    api.announcement(id).then(setA).catch(() => setError("No se pudo abrir el anuncio."));
  }, [id]);

  const parrafos: string[] = (a?.body ?? "").split(/\n\s*\n/).map((p: string) => p.trim()).filter(Boolean);

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20, paddingBottom: 32 }}>
      <TouchableOpacity testID="anuncio-volver" accessibilityRole="button" onPress={onBack}>
        <Text style={{ color: colors.blue, marginBottom: 8 }}>← Avisos</Text>
      </TouchableOpacity>
      {error ? <Text style={{ color: colors.red }}>{error}</Text> : null}
      {!a && !error ? <ActivityIndicator color={colors.blue} /> : null}
      {a && (
        <View>
          <Text style={{ color: a.kind === "mantenimiento" ? "#B7791F" : colors.blue, fontWeight: "800", fontSize: 12,
            letterSpacing: 0.5 }}>{(KIND[a.kind] ?? a.kind).toUpperCase()}</Text>
          <Text style={{ fontSize: 22, fontWeight: "800", color: colors.navy, marginTop: 4 }}>{a.title}</Text>
          <Text style={{ fontSize: 16, color: colors.navy, marginTop: 6, fontWeight: "600" }}>{a.summary}</Text>
          {a.kind === "mantenimiento" && (a.starts_at || a.ends_at) ? (
            <View style={{ backgroundColor: colors.amberSoft, borderRadius: 10, padding: 10, marginTop: 12 }}>
              <Text style={{ color: "#8A5A10" }}>
                {a.starts_at ? `Desde ${fecha(a.starts_at)}` : ""}{a.starts_at && a.ends_at ? "\n" : ""}
                {a.ends_at ? `Hasta ${fecha(a.ends_at)}` : ""}</Text>
            </View>
          ) : null}
          {a.images.map((src: string, i: number) => (
            <Image key={i} testID={`anuncio-imagen-${i}`} source={{ uri: absoluteUrl(src) }} accessibilityIgnoresInvertColors
              style={{ width: width - 40, height: (width - 40) * 0.62, borderRadius: 12, marginTop: 14, backgroundColor: "#E9EEF5" }}
              resizeMode="cover" />
          ))}
          {parrafos.map((p, i) => (
            <Text key={i} style={{ color: colors.text, fontSize: 15, lineHeight: 22, marginTop: 12 }}>{p}</Text>
          ))}
          {a.links.map((l: any, i: number) => (
            <TouchableOpacity key={i} testID={`anuncio-enlace-${i}`} accessibilityRole="link" accessibilityLabel={l.label}
              onPress={() => Linking.openURL(l.url).catch(() => {})}
              style={{ backgroundColor: i === 0 ? colors.blue : "#fff", borderRadius: 12, padding: 14, alignItems: "center",
                marginTop: i === 0 ? 18 : 10, borderWidth: i === 0 ? 0 : 1, borderColor: colors.border }}>
              <Text style={{ color: i === 0 ? "#fff" : colors.blue, fontWeight: "700", fontSize: 15 }}>{l.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
      )}
    </ScrollView>
  );
}
