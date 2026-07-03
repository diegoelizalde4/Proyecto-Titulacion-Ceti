import { View, Text } from "react-native";
import { CLASS_LABEL, CLASS_COLOR } from "../theme";

export function ClassBadge({ cls }: { cls: string }) {
  const c = CLASS_COLOR[cls] ?? { bg: "#EEF2F8", fg: "#6A7A93" };
  return (
    <View style={{ backgroundColor: c.bg, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 3, alignSelf: "flex-start" }}>
      <Text style={{ color: c.fg, fontWeight: "700", fontSize: 12 }}>{CLASS_LABEL[cls] ?? cls}</Text>
    </View>
  );
}
