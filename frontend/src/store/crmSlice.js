import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

const sampleHcps = [
  {
    id: 1,
    name: "Dr. Aisha Mehta",
    specialty: "Cardiology",
    institution: "Apollo Heart Centre",
    territory: "Mumbai Central",
    prescribing_interest: "High interest in outcomes evidence"
  },
  {
    id: 2,
    name: "Dr. Rohan Sen",
    specialty: "Endocrinology",
    institution: "City Diabetes Clinic",
    territory: "Bengaluru East",
    prescribing_interest: "Evaluating diabetes positioning"
  },
  {
    id: 3,
    name: "Dr. Kavya Rao",
    specialty: "Internal Medicine",
    institution: "Sunrise Multispeciality",
    territory: "Delhi South",
    prescribing_interest: "Safety and access focused"
  }
];

export const fetchHcps = createAsyncThunk("crm/fetchHcps", async () => {
  const response = await fetch("/api/hcps");
  if (!response.ok) throw new Error("Unable to load HCPs");
  return response.json();
});

export const fetchInteractions = createAsyncThunk("crm/fetchInteractions", async () => {
  const response = await fetch("/api/interactions");
  if (!response.ok) throw new Error("Unable to load interactions");
  return response.json();
});

export const logInteraction = createAsyncThunk("crm/logInteraction", async (payload) => {
  const response = await fetch("/api/interactions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!response.ok) throw new Error("Unable to log interaction");
  return response.json();
});

export const runAgent = createAsyncThunk("crm/runAgent", async (payload) => {
  const response = await fetch("/api/agent", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!response.ok) throw new Error("Agent request failed");
  return response.json();
});

const crmSlice = createSlice({
  name: "crm",
  initialState: {
    hcps: sampleHcps,
    activeHcpId: 1,
    interactions: [],
    chat: [
      {
        role: "assistant",
        text: "Select an HCP, then log a visit by form or chat. I can log, edit, profile, recommend, search content, and schedule follow-up."
      }
    ],
    lastTool: "Ready",
    status: "idle",
    error: null
  },
  reducers: {
    setActiveHcp(state, action) {
      state.activeHcpId = Number(action.payload);
    },
    addUserMessage(state, action) {
      state.chat.push({ role: "user", text: action.payload });
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchHcps.fulfilled, (state, action) => {
        state.hcps = action.payload;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.interactions = action.payload;
      })
      .addCase(logInteraction.pending, (state) => {
        state.status = "saving";
      })
      .addCase(logInteraction.fulfilled, (state, action) => {
        state.status = "saved";
        state.lastTool = "Structured Log Interaction";
        state.chat.push({ role: "assistant", text: `Saved interaction #${action.payload.interaction_id}.` });
      })
      .addCase(logInteraction.rejected, (state, action) => {
        state.status = "error";
        state.error = action.error.message;
      })
      .addCase(runAgent.pending, (state) => {
        state.status = "thinking";
      })
      .addCase(runAgent.fulfilled, (state, action) => {
        state.status = "ready";
        state.lastTool = action.payload.tool_used;
        state.chat.push({ role: "assistant", text: action.payload.reply, data: action.payload.data });
      })
      .addCase(runAgent.rejected, (state, action) => {
        state.status = "error";
        state.error = action.error.message;
        state.chat.push({ role: "assistant", text: "Backend is unavailable. Start FastAPI to use the LangGraph agent." });
      });
  }
});

export const { setActiveHcp, addUserMessage } = crmSlice.actions;
export default crmSlice.reducer;
