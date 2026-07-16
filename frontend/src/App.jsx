import { useEffect } from 'react'
import { useDispatch } from 'react-redux'
import { fetchInteractions } from './store/interactionSlice'
import LogInteractionForm from './components/LogInteractionForm'
import AIChatPanel from './components/AIChatPanel'
import InteractionsLog from './components/InteractionsLog'

export default function App() {
  const dispatch = useDispatch()

  useEffect(() => {
    dispatch(fetchInteractions())
  }, [dispatch])

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <div className="brand-mark">Rx</div>
          <div>
            <h1>AI-First CRM · HCP Module</h1>
            <div className="subtitle">Log HCP Interaction</div>
          </div>
        </div>
      </header>

      <div className="main-layout">
        <div>
          <LogInteractionForm />
          <InteractionsLog />
        </div>
        <AIChatPanel />
      </div>
    </div>
  )
}
