// Campo de contraseña con botón para ver lo que se escribe.
//
// Útil sobre todo cuando otra persona (el administrador) teclea una contraseña
// que luego entregará: poder revisarla evita dar de alta una con un error de dedo.
import { useState } from "react";
import { Icon } from "./Icon";

export function PasswordField({ id, value, onChange, required = false, autoComplete = "new-password",
  placeholder, invalid = false, autoFocus = false }: {
  id: string; value: string; onChange: (v: string) => void; required?: boolean; autoComplete?: string;
  placeholder?: string; invalid?: boolean; autoFocus?: boolean;
}) {
  const [visible, setVisible] = useState(false);
  return (
    <div className="password-field">
      <input id={id} className="input" type={visible ? "text" : "password"} value={value} required={required}
        autoComplete={autoComplete} placeholder={placeholder} aria-invalid={invalid || undefined} autoFocus={autoFocus}
        spellCheck={false} autoCapitalize="off" onChange={(e) => onChange(e.target.value)} />
      <button type="button" className="password-toggle" onClick={() => setVisible(!visible)}
        aria-label={visible ? "Ocultar contraseña" : "Mostrar contraseña"} aria-pressed={visible} aria-controls={id}>
        <Icon name={visible ? "eyeOff" : "eye"} size={18} />
      </button>
    </div>
  );
}
