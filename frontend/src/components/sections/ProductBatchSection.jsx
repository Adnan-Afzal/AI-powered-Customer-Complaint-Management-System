import FormField from "../FormField";

export default function ProductBatchSection({ fields, onFieldChange, justFilled }) {
  return (
    <section className="section">
      <h2 className="section-eyebrow">1. Product &amp; Batch Identification</h2>

      <div className="field-row">
        <FormField
          label="Product Name (API/FDF)"
          value={fields.productName}
          onChange={(v) => onFieldChange("productName", v)}
          justFilled={justFilled}
        />
        <FormField
          label="Batch / Lot Number"
          value={fields.batchLotNumber}
          onChange={(v) => onFieldChange("batchLotNumber", v)}
          justFilled={justFilled}
        />
      </div>

      <div className="field-row">
        <FormField
          label="Manufacturing Date"
          value={fields.manufacturingDate}
          onChange={(v) => onFieldChange("manufacturingDate", v)}
          placeholder="e.g., March 2026"
          justFilled={justFilled}
        />
        <FormField
          label="Expiry Date"
          value={fields.expiryDate}
          onChange={(v) => onFieldChange("expiryDate", v)}
          placeholder="e.g., February 2028"
          justFilled={justFilled}
        />
      </div>

      <FormField
        label="Complainant / Reported By"
        value={fields.complainantName}
        onChange={(v) => onFieldChange("complainantName", v)}
        placeholder="e.g., Apollo Pharmacy"
        justFilled={justFilled}
      />
    </section>
  );
}
