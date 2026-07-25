import FormField from "../FormField";

export default function FacilityImpactSection({ fields, onFieldChange, justFilled, siteBlockOptions, npmOptions }) {
  return (
    <section className="section">
      <h2 className="section-eyebrow">2. Facility &amp; Material Impact</h2>

      <div className="field-row">
        <FormField
          label="Originating Site Block"
          type="select"
          value={fields.originatingSiteBlock}
          onChange={(v) => onFieldChange("originatingSiteBlock", v)}
          placeholder="Awaiting AI classification..."
          options={siteBlockOptions}
          justFilled={justFilled}
        />
        <FormField
          label="Impacted Non-Product Materials (NPM)"
          type="select"
          value={fields.impactedNpm}
          onChange={(v) => onFieldChange("impactedNpm", v)}
          placeholder="e.g., Primary packaging..."
          options={npmOptions}
          justFilled={justFilled}
        />
      </div>
    </section>
  );
}
