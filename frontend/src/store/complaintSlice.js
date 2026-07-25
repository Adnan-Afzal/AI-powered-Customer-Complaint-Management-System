import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

import { extractComplaintFields, submitComplaint } from "../api/client";

const emptyFields = {
  productName: null,
  batchLotNumber: null,
  manufacturingDate: null,
  expiryDate: null,
  complainantName: null,
  originatingSiteBlock: null,
  impactedNpm: null,
  defectSummary: null,
  riskLevel: null,
  riskRationale: null,
};

const initialState = {
  rawText: "",
  fields: { ...emptyFields },
  extractionStatus: "idle", // idle | loading | succeeded | failed
  extractionNonce: 0, // bumped on every successful extraction, used to retrigger UI highlight
  submitStatus: "idle", // idle | loading | succeeded | failed
  formStatus: "Pending Triage",
  savedComplaintId: null,
  error: null,
};

// Maps the API's snake_case payload -> the form's camelCase field names
function mapApiFieldsToForm(apiFields) {
  return {
    productName: apiFields.product_name ?? null,
    batchLotNumber: apiFields.batch_lot_number ?? null,
    manufacturingDate: apiFields.manufacturing_date ?? null,
    expiryDate: apiFields.expiry_date ?? null,
    complainantName: apiFields.complainant_name ?? null,
    originatingSiteBlock: apiFields.originating_site_block ?? null,
    impactedNpm: apiFields.impacted_npm ?? null,
    defectSummary: apiFields.defect_summary ?? null,
    riskLevel: apiFields.risk_level ?? null,
    riskRationale: apiFields.risk_rationale ?? null,
  };
}

export const runExtraction = createAsyncThunk(
  "complaint/runExtraction",
  async (rawText, { rejectWithValue }) => {
    try {
      const data = await extractComplaintFields(rawText);
      return { rawText, fields: mapApiFieldsToForm(data), warnings: data.warnings || [] };
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "Extraction failed. Please try again.");
    }
  }
);

export const submitComplaintForm = createAsyncThunk(
  "complaint/submit",
  async (_, { getState, rejectWithValue }) => {
    const { complaint } = getState();
    try {
      const payload = {
        raw_text: complaint.rawText,
        product_name: complaint.fields.productName,
        batch_lot_number: complaint.fields.batchLotNumber,
        manufacturing_date: complaint.fields.manufacturingDate,
        expiry_date: complaint.fields.expiryDate,
        complainant_name: complaint.fields.complainantName,
        originating_site_block: complaint.fields.originatingSiteBlock,
        impacted_npm: complaint.fields.impactedNpm,
        defect_summary: complaint.fields.defectSummary,
        risk_level: complaint.fields.riskLevel,
        risk_rationale: complaint.fields.riskRationale,
      };
      const data = await submitComplaint(payload);
      return data;
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || "Submission failed. Please try again.");
    }
  }
);

const complaintSlice = createSlice({
  name: "complaint",
  initialState,
  reducers: {
    updateField(state, action) {
      const { field, value } = action.payload;
      state.fields[field] = value;
    },
    resetComplaintForm() {
      return { ...initialState, fields: { ...emptyFields } };
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(runExtraction.pending, (state) => {
        state.extractionStatus = "loading";
        state.error = null;
      })
      .addCase(runExtraction.fulfilled, (state, action) => {
        state.extractionStatus = "succeeded";
        state.rawText = action.payload.rawText;
        state.fields = action.payload.fields;
        state.extractionNonce += 1;
      })
      .addCase(runExtraction.rejected, (state, action) => {
        state.extractionStatus = "failed";
        state.error = action.payload;
      })
      .addCase(submitComplaintForm.pending, (state) => {
        state.submitStatus = "loading";
      })
      .addCase(submitComplaintForm.fulfilled, (state, action) => {
        state.submitStatus = "succeeded";
        state.formStatus = action.payload.status;
        state.savedComplaintId = action.payload.id;
      })
      .addCase(submitComplaintForm.rejected, (state, action) => {
        state.submitStatus = "failed";
        state.error = action.payload;
      });
  },
});

export const { updateField, resetComplaintForm } = complaintSlice.actions;
export default complaintSlice.reducer;
