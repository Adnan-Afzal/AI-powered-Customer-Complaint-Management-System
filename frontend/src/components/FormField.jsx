/**
 * A single labeled field in the complaint form. Supports plain text inputs,
 * dropdowns, and multi-line textareas through the `type` prop.
 *
 * When a field is populated by the AI extraction step, `justFilled` is set
 * to true for that render pass so the field flashes briefly (see the
 * .field-just-filled animation in styles.css) - this is what gives the
 * "the AI just wrote this in" feel from the reference UI.
 */
export default function FormField({
  label,
  type = "text",
  value,
  onChange,
  placeholder = "Awaiting AI extraction...",
  options = [],
  justFilled = false,
  hint,
}) {
  const displayValue = value ?? "";

  return (
    <div className="field">
      <label>{label}</label>
      <div key={justFilled ? `${value}-hl` : undefined} className={justFilled ? "field-just-filled" : ""}>
        {type === "select" && (
          <select value={displayValue} onChange={(e) => onChange(e.target.value)}>
            <option value="" disabled>
              {placeholder}
            </option>
            {options.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        )}

        {type === "textarea" && (
          <textarea
            value={displayValue}
            placeholder={placeholder}
            onChange={(e) => onChange(e.target.value)}
          />
        )}

        {type === "text" && (
          <input
            type="text"
            value={displayValue}
            placeholder={placeholder}
            onChange={(e) => onChange(e.target.value)}
          />
        )}
      </div>
      {hint && <div className="field-hint">{hint}</div>}
    </div>
  );
}
