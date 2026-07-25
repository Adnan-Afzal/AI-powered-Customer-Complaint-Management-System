import { configureStore } from "@reduxjs/toolkit";

import chatReducer from "./chatSlice";
import complaintReducer from "./complaintSlice";

export const store = configureStore({
  reducer: {
    complaint: complaintReducer,
    chat: chatReducer,
  },
});
