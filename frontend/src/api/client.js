import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

/** Runs the LangGraph pipeline on raw complaint text; does not persist anything. */
export async function extractComplaintFields(rawText) {
  const { data } = await apiClient.post("/complaints/extract", { raw_text: rawText });
  return data;
}

/** Persists the (possibly human-edited) complaint draft. */
export async function submitComplaint(complaintPayload) {
  const { data } = await apiClient.post("/complaints", complaintPayload);
  return data;
}

export async function fetchComplaints() {
  const { data } = await apiClient.get("/complaints");
  return data;
}

export async function fetchSiteBlockOptions() {
  const { data } = await apiClient.get("/complaints/site-blocks");
  return data;
}
