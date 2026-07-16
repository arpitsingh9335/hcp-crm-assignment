# HCP CRM - Frontend (React + Redux)

## Setup

```bash
cd frontend
npm install
```

## Run

```bash
npm run dev
```

Opens at http://localhost:5173 (make sure the backend is running on
http://localhost:8000, see `../backend/README.md`).

If your backend runs on a different URL, create a `.env` file here with:

```
VITE_API_URL=http://localhost:8000
```

## Structure

```
src/
  main.jsx                 entry point
  App.jsx                  page layout (form + AI console)
  index.css                design tokens & styles
  api/api.js                axios client
  store/
    store.js                 redux store
    interactionSlice.js      form state, interactions list, chat, thunks
  components/
    LogInteractionForm.jsx    structured form (left panel)
    AIChatPanel.jsx           AI assistant chat (right panel)
    InteractionsLog.jsx       table of logged interactions
```

The form and the AI chat panel both write to the **same** Redux state and the
same backend `Interaction` record - logging "Met Dr. Sharma, positive
sentiment..." in chat fills in the structured form on the left automatically.
