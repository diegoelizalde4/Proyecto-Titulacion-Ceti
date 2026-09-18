// Cuánto tapa el teclado a una vista.
//
// Desde Android 15/16 las apps se dibujan de borde a borde y el sistema ya no
// encoge la ventana cuando sale el teclado (adjustResize dejó de tener efecto):
// el teclado se pinta encima y el campo donde se escribe queda debajo. Con
// KeyboardAvoidingView en Android no basta, porque calcula con la ventana
// entera y no sabe que abajo está la barra de pestañas.
//
// Aquí se mide de verdad: dónde termina la vista en la pantalla y dónde empieza
// el teclado. La diferencia es lo que hay que subirla. Si en algún teléfono la
// ventana sí se encoge, la vista ya no queda debajo del teclado y la medida da 0:
// no se sube dos veces.
import { useEffect, useState, type RefObject } from "react";
import { Keyboard, Platform, type View } from "react-native";

export function useKeyboardOverlap(ref: RefObject<View | null>): number {
  const [overlap, setOverlap] = useState(0);

  useEffect(() => {
    if (Platform.OS === "web") return;
    const showEvent = Platform.OS === "ios" ? "keyboardWillShow" : "keyboardDidShow";
    const hideEvent = Platform.OS === "ios" ? "keyboardWillHide" : "keyboardDidHide";
    const show = Keyboard.addListener(showEvent, (e) => {
      const keyboardTop = e.endCoordinates.screenY;
      const node = ref.current;
      if (!node) return;
      node.measureInWindow((_x, y, _w, h) => setOverlap(Math.max(0, Math.round(y + h - keyboardTop))));
    });
    const hide = Keyboard.addListener(hideEvent, () => setOverlap(0));
    return () => { show.remove(); hide.remove(); };
  }, [ref]);

  return overlap;
}
