// En qué va un estudio, en palabras del paciente. Nunca la clase de la IA: el
// diagnóstico sólo aparece cuando el médico lo valida.
import { View, Text } from "react-native";
import { colors } from "../theme";
import { ClassBadge } from "./ClassBadge";

export function estadoDe(s: any): "validado" | "alerta" | "foto_no_leida" | "en_revision" {
  if (s?.status === "validado" && s?.validation) return "validado";
  if (s?.alert) return "alerta";
  if (s?.ia_error || s?.status === "no_procesado") return "foto_no_leida";
  return "en_revision";
}

const CHIP = {
  alerta: { label: "Requiere atención", bg: colors.redSoft, fg: colors.red },
  foto_no_leida: { label: "Foto sin leer", bg: colors.amberSoft, fg: "#B7791F" },
  en_revision: { label: "En revisión", bg: colors.blueSoft, fg: colors.blue },
};

export function EstadoEstudio({ study }: { study: any }) {
  const e = estadoDe(study);
  if (e === "validado") return <ClassBadge cls={study.validation.final_class} />;
  const c = CHIP[e];
  return (
    <View testID={`estado-${e}`} style={{ backgroundColor: c.bg, borderRadius: 999, paddingHorizontal: 10,
      paddingVertical: 3, alignSelf: "flex-start" }}>
      <Text style={{ color: c.fg, fontWeight: "700", fontSize: 12 }}>{c.label}</Text>
    </View>
  );
}
