const RISK_VARIANT = {
  Critical: "critical",
  Major: "major",
  Minor: "success",
};

export function StatusBadge({ status }) {
  const variant = status === "Escalated to CAPA" || status === "Under Investigation" ? "major" : "pending";
  return <span className={`status-badge ${variant}`}>{status}</span>;
}

export function RiskBadge({ level }) {
  if (!level) return null;
  const variant = RISK_VARIANT[level] || "pending";
  return <span className={`status-badge ${variant}`}>{level} risk</span>;
}
