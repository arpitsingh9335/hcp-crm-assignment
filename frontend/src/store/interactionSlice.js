import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../api/api'

const emptyForm = {
  id: null,
  hcp_name: '',
  interaction_type: 'Meeting',
  date: '',
  time: '',
  attendees: '',
  topics_discussed: '',
  materials_shared: '',
  samples_distributed: '',
  sentiment: 'Neutral',
  outcomes: '',
  followup_actions: '',
  ai_suggested_followups: null,
}

export const createInteraction = createAsyncThunk(
  'interaction/create',
  async (payload) => {
    const { data } = await api.post('/api/interactions/', payload)
    return data
  }
)

export const updateInteraction = createAsyncThunk(
  'interaction/update',
  async ({ id, payload }) => {
    const { data } = await api.put(`/api/interactions/${id}`, payload)
    return data
  }
)

export const fetchInteractions = createAsyncThunk(
  'interaction/fetchAll',
  async () => {
    const { data } = await api.get('/api/interactions/')
    return data
  }
)

export const sendChatMessage = createAsyncThunk(
  'interaction/sendChatMessage',
  async ({ message, interactionId }) => {
    const { data } = await api.post('/api/chat/', {
      message,
      interaction_id: interactionId || null,
    })
    return data
  }
)

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    form: { ...emptyForm },
    interactions: [],
    chatMessages: [
      {
        role: 'assistant',
        text: 'Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.',
      },
    ],
    status: 'idle',
    error: null,
  },
  reducers: {
    updateFormField(state, action) {
      const { field, value } = action.payload
      state.form[field] = value
    },
    resetForm(state) {
      state.form = { ...emptyForm }
    },
    loadInteractionIntoForm(state, action) {
      state.form = { ...emptyForm, ...action.payload }
    },
    addChatMessage(state, action) {
      state.chatMessages.push(action.payload)
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.form = { ...emptyForm, ...action.payload }
        state.interactions.unshift(action.payload)
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        state.form = { ...emptyForm, ...action.payload }
        const idx = state.interactions.findIndex((i) => i.id === action.payload.id)
        if (idx !== -1) state.interactions[idx] = action.payload
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.interactions = action.payload
      })
      .addCase(sendChatMessage.pending, (state) => {
        state.status = 'loading'
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = 'idle'
        state.chatMessages.push({ role: 'assistant', text: action.payload.reply })
        if (action.payload.interaction) {
          state.form = { ...emptyForm, ...action.payload.interaction }
          const idx = state.interactions.findIndex((i) => i.id === action.payload.interaction.id)
          if (idx !== -1) state.interactions[idx] = action.payload.interaction
          else state.interactions.unshift(action.payload.interaction)
        }
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.status = 'idle'
        state.chatMessages.push({
          role: 'assistant',
          text: "Sorry, I couldn't reach the AI agent. Please check the backend is running.",
        })
        state.error = action.error.message
      })
  },
})

export const { updateFormField, resetForm, loadInteractionIntoForm, addChatMessage } =
  interactionSlice.actions

export default interactionSlice.reducer
