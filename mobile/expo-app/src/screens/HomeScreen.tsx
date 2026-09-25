import { useEffect, useState } from "react";
import { View, Text, TouchableOpacity, ScrollView, ActivityIndicator, Alert } from "react-native";
import { colors } from "../theme";
import { api } from "../api";
import { pickAndUploadEcg, type FuenteImagen } from "../upload";
import { EstadoEstudio } from "../components/EstadoEstudio";
import { AlertaGraveModal } from "../components/AlertaGrave";
import { Icon } from "../components/Icon";
import { Mascot } from "../components/Brand";

/** Cómo tomar una foto que la IA pueda leer. */
export const CONSEJO_FOTO = "Toma otra foto de la hoja completa, de frente, con buena luz y sin reflejos. " +
  "Se tienen que ver la cuadrícula y todas las filas del trazo.";

export function HomeScreen({ user, navigate, avisos = 0 }:
  { user: any; navigate: (s: string, p?: any) => void; avisos?: number }) {
  const [studies, setStudies] = useState<any[]>([]);
  // Mantenimientos programados que aún no terminan (anuncios del administrador).
  const [mantenimiento, setMantenimiento] = useState<any[]>([]);
  useEffect(() => { api.currentAnnouncements().then(setMantenimiento).catch(() => {}); }, []);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  // Estudio recién subido que podría ser grave: se muestra la alerta a pantalla completa.
  const [alerta, setAlerta] = useState<any>(null);

  function load() { api.studies().then(setStudies).catch(() => {}).finally(() => setLoading(false)); }
  useEffect(load, []);

  async function upload(fuente: FuenteImagen) {
    setUploading(true);
    try {
      const study = await pickAndUploadEcg(fuente);
      if (study) {
        load();
        // La IA no leyó la foto (no es un ECG, está cortada, borrosa...): se dice
        // por qué en el momento, para que tome otra mientras tiene la hoja a mano.
        if (study.ia_error) {
          Alert.alert("No pudimos leer tu foto", `${study.ia_error.message}\n\n${CONSEJO_FOTO}`);
        }
        // Podría ser grave: primero las precauciones, a pantalla completa.
        if (study.alert) { setAlerta(study); return; }
        navigate("studyDetail", { id: study.id });
      }
    } catch (e: any) {
      Alert.alert("Error", e.message ?? "No se pudo subir el ECG.");
    } finally { setUploading(false); }
  }

  /** Al cerrar la alerta: el aviso del teléfono de ese estudio ya no hace falta. */
  async function cerrarAlerta(ir: "studyDetail" | "messages") {
    const s = alerta;
    setAlerta(null);
    try {
      const { data } = await api.notifications();
      for (const n of data)
        if (n.type === "study_alert" && n.link === `app:study:${s.id}` && !n.read_at) await api.readNotification(n.id);
    } catch { /* el aviso se puede leer después en «Avisos» */ }
    if (ir === "messages") {
      const fecha = new Date(s.created_at).toLocaleDateString("es-MX", { day: "numeric", month: "long" });
      navigate("messages", { anchor: { kind: "study", id: s.id, label: `ECG del ${fecha}` } });
    } else navigate("studyDetail", { id: s.id });
  }

  const last = studies[0];
  const firstName = (user?.full_name ?? "").split(" ")[0];

  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bg }} contentContainerStyle={{ padding: 20 }}>
      <View style={{ flexDirection: "row", alignItems: "flex-start", marginBottom: 20 }}>
        <View style={{ flex: 1 }}>
          <Text style={{ color: colors.text2 }}>Hola,</Text>
          <Text style={{ fontSize: 24, fontWeight: "800", color: colors.navy }}>{user?.full_name ?? firstName}</Text>
        </View>
        <TouchableOpacity testID="abrir-avisos" onPress={() => navigate("notifications")} accessibilityRole="button"
          accessibilityLabel={avisos > 0 ? `Avisos: ${avisos} sin leer` : "Avisos"}
          style={{ width: 48, height: 48, borderRadius: 24, backgroundColor: "#fff", borderWidth: 1, borderColor: colors.border,
            alignItems: "center", justifyContent: "center" }}>
          <Icon name="bell" size={24} color={colors.navy} />
          {avisos > 0 && (
            <View testID="avisos-sin-leer" style={{ position: "absolute", top: 4, right: 4, minWidth: 18, height: 18,
              borderRadius: 9, backgroundColor: colors.red, alignItems: "center", justifyContent: "center", paddingHorizontal: 4 }}>
              <Text style={{ color: "#fff", fontSize: 11, fontWeight: "800" }}>{avisos > 9 ? "9+" : avisos}</Text>
            </View>
          )}
        </TouchableOpacity>
      </View>

      {mantenimiento.map((a) => (
        <TouchableOpacity key={a.id} testID="franja-mantenimiento" accessibilityRole="button"
          onPress={() => navigate("announcement", { id: a.id })}
          style={{ backgroundColor: colors.amberSoft, borderRadius: 12, padding: 14, marginBottom: 14,
            flexDirection: "row", gap: 10, alignItems: "flex-start" }}>
          <Icon name="shield" size={20} color="#B7791F" />
          <View style={{ flex: 1 }}>
            <Text style={{ color: "#7A4E0C", fontWeight: "800" }}>{a.title}</Text>
            <Text style={{ color: "#7A4E0C", marginTop: 2 }}>{a.summary}</Text>
          </View>
        </TouchableOpacity>
      ))}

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
            <EstadoEstudio study={last} />
          </View>
        </TouchableOpacity>
      )}

      <AlertaGraveModal visible={!!alerta} message={alerta?.alert?.message}
        onEntendido={() => { void cerrarAlerta("studyDetail"); }}
        onEscribir={() => { void cerrarAlerta("messages"); }} />
    </ScrollView>
  );
}

const card = {
  backgroundColor: "#fff", borderRadius: 14, padding: 16,
  borderWidth: 1, borderColor: colors.border,
};
