// Design tokens del prototipo móvil (paleta de mobile/diseno-figma/*.svg).
export const colors = {
  navy: "#14233A",
  blue: "#2F6BED",
  blueSoft: "#EAF1FE",
  green: "#16A34A",
  greenSoft: "#E7F7EE",
  red: "#E5484D",
  redSoft: "#FDECEC",
  amber: "#F59E0B",
  amberSoft: "#FFF6E6",
  bg: "#F3F6FB",
  white: "#FFFFFF",
  text: "#14233A",
  text2: "#6A7A93",
  muted: "#9AA8BC",
  border: "#E4EAF3",
};

export const CLASS_LABEL: Record<string, string> = {
  MI: "Infarto (MI)", HB: "Latido anormal", PMI: "Historial de infarto", Normal: "Normal",
};
export const CLASS_COLOR: Record<string, { bg: string; fg: string }> = {
  MI: { bg: colors.redSoft, fg: colors.red },
  HB: { bg: colors.amberSoft, fg: "#B7791F" },
  PMI: { bg: colors.blueSoft, fg: colors.blue },
  Normal: { bg: colors.greenSoft, fg: colors.green },
};
