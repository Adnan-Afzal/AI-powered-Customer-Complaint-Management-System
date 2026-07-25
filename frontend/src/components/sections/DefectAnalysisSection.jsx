import FormField from "../FormField";
import { RiskBadge } from "../StatusBadge";

export default function DefectAnalysisSection({ fields, onFieldChange, justFilled }) {
  return (
    <section className="section">
      <h2 className="section-eyebrow">3. Defect Analysis</h2>

      <FormField
        label="Structured Defect Summary"
        type="textarea"
        value={fields.defectSummary}
        onChange={(v) => onFieldChange("defectSummary", v)}
        placeholder="AI will synthesize the complaint into a formal QMS description..."
        justFilled={justFilled}
      />

      <div className="field">
        <label>Preliminary AI Risk Assessment</label>
        <div className="risk-pill-row">
          <RiskBadge level={fields.riskLevel} />
          {!fields.riskLevel && <span className="field-hint">Awaiting AI risk assessment...</span>}
        </div>
        {fields.riskRationale && <div className="field-hint">{fields.riskRationale}</div>}
      </div>
    </section>
  );
}
