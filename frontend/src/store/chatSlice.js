import { createSlice } from "@reduxjs/toolkit";

let messageId = 0;
const nextId = () => `msg-${++messageId}`;

const initialState = {
  messages: [
    {
      id: nextId(),
      role: "ai",
      content:
        "Ready to process new complaints. You can paste the raw email from the customer, or upload a PDF of the complaint report. I will extract the data and run the initial risk assessment.",
    },
  ],
  isProcessing: false,
};

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ id: nextId(), role: "user", content: action.payload });
    },
    addAiMessage(state, action) {
      state.messages.push({ id: nextId(), role: "ai", content: action.payload });
    },
    setProcessing(state, action) {
      state.isProcessing = action.payload;
    },
  },
});

export const { addUserMessage, addAiMessage, setProcessing } = chatSlice.actions;
export default chatSlice.reducer;
