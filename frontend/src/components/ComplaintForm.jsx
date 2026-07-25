import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";

import { fetchSiteBlockOptions } from "../api/client";
import { resetComplaintForm, submitComplaintForm, updateField } from "../store/complaintSlice";
import { StatusBadge } from "./StatusBadge";
import DefectAnalysisSection from "./sections/DefectAnalysisSection";
import FacilityImpactSection from "./sections/FacilityImpactSection";
import ProductBatchSection from "./sections/ProductBatchSection";

export default function ComplaintForm() {
  const dispatch = useDispatch();
  const { fields, extractionNonce, submitStatus, formStatus, savedComplaintId, error } = useSelector(
    (state) => state.complaint
  );

  const [siteBlockOptions, setSiteBlockOptions] = useState([]);
  const [npmOptions, setNpmOptions] = useState([]);
  const [justFilled, setJustFilled] = useState(false);

  // Load dropdown reference data once on mount.
  useEffect(() => {
    fetchSiteBlockOptions()
      .then((data) => {
        setSiteBlockOptions(data.site_blocks || []);
        setNpmOptions(data.npm_options || []);
      })
      .catch(() => {
        // Non-fatal: the dropdowns just stay empty and the user can still
        // review other fields. The backend not being reachable yet is a
        // common first-run state for a beginner setting this up.
      });
  }, []);

  // Briefly flash every field whenever a new extraction completes.
  useEffect(() => {
    if (extractionNonce === 0) return;
    setJustFilled(true);
    const timer = setTimeout(() => setJustFilled(false), 1500);
    return () => clearTimeout(timer);
  }, [extractionNonce]);

  const handleFieldChange = (field, value) => {
    dispatch(updateField({ field, value }));
  };

  const handleSubmit = () => {
    dispatch(submitComplaintForm());
  };

  const handleReset = () => {
    dispatch(resetComplaintForm());
  };

  const hasAnyData = Object.values(fields).some((v) => v);

  return (
    <main className="form-panel">
      <div className="panel-header">
        <div>
          <h1 className="panel-title">Log Customer Complaint</h1>
          <p className="panel-subtitle">API &amp; FDF Quality Assurance Module</p>
        </div>
        <StatusBadge status={savedComplaintId ? formStatus : "Pending Triage"} />
      </div>
      <hr className="panel-divider" />

      <ProductBatchSection fields={fields} onFieldChange={handleFieldChange} justFilled={justFilled} />

      <FacilityImpactSection
        fields={fields}
        onFieldChange={handleFieldChange}
        justFilled={justFilled}
        siteBlockOptions={siteBlockOptions}
        npmOptions={npmOptions}
      />

      <DefectAnalysisSection fields={fields} onFieldChange={handleFieldChange} justFilled={justFilled} />

      <div className="form-actions">
        <button className="btn btn-primary" onClick={handleSubmit} disabled={!hasAnyData || submitStatus === "loading"}>
          {submitStatus === "loading" ? "Submitting..." : "Submit Complaint to QMS"}
        </button>
        <button className="btn btn-secondary" onClick={handleReset} disabled={submitStatus === "loading"}>
          Clear Form
        </button>

        {submitStatus === "succeeded" && (
          <span className="submit-confirmation">
            Logged successfully - Complaint ID {String(savedComplaintId).slice(0, 8)}
          </span>
        )}
        {submitStatus === "failed" && <span className="submit-error">{error}</span>}
      </div>
    </main>
  );
}
