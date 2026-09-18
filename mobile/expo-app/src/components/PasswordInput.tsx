import { forwardRef, useState } from "react";
import { View, TextInput, TouchableOpacity, type TextInputProps } from "react-native";
import { colors } from "../theme";
import { authStyles } from "../screens/SecondFactor";
import { Icon } from "./Icon";

/** Campo de contraseña con un ojo para mostrar u ocultar lo que se escribe. */
export const PasswordInput = forwardRef<TextInput, TextInputProps>(function PasswordInput(props, ref) {
  const [visible, setVisible] = useState(false);
  return (
    <View style={{ justifyContent: "center", marginBottom: authStyles.input.marginBottom }}>
      <TextInput ref={ref} {...props} secureTextEntry={!visible} autoCapitalize="none" autoCorrect={false}
        style={[authStyles.input, { marginBottom: 0, paddingRight: 52 }, props.style]} />
      <TouchableOpacity testID={props.testID ? `${props.testID}-toggle` : undefined}
        onPress={() => setVisible(!visible)} accessibilityRole="button"
        accessibilityLabel={visible ? "Ocultar contraseña" : "Mostrar contraseña"}
        hitSlop={8} style={{ position: "absolute", right: 4, width: 44, height: 44, alignItems: "center", justifyContent: "center" }}>
        <Icon name={visible ? "eyeOff" : "eye"} size={22} color={colors.text2} />
      </TouchableOpacity>
    </View>
  );
});
