import { useDispatch, useSelector } from 'react-redux'
import {
  updateFormField,
  createInteraction,
  updateInteraction,
  resetForm,
} from '../store/interactionSlice'

const SENTIMENTS = ['Positive', 'Neutral', 'Negative']

function PulseDivider() {
  return (
    <svg className="pulse-divider" viewBox="0 0 400 14" preserveAspectRatio="none">
      <polyline
        points="0,7 130,7 145,1 158,13 172,3 184,7 400,7"
        fill="none"
        stroke="var(--clinical-green)"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

export default function LogInteractionForm() {
  const dispatch = useDispatch()
  const form = useSelector((s) => s.interaction.form)

  let suggestedFollowups = []
  if (form.ai_suggested_followups) {
    try {
      suggestedFollowups = JSON.parse(form.ai_suggested_followups)
    } catch {
      suggestedFollowups = []
    }
  }

  const setField = (field) => (e) => dispatch(updateFormField({ field, value: e.target.value }))

  const handleSubmit = () => {
    const payload = { ...form }
    delete payload.id
    delete payload.ai_suggested_followups
    delete payload.ai_summary

    if (form.id) {
      dispatch(updateInteraction({ id: form.id, payload }))
    } else {
      dispatch(createInteraction(payload))
    }
  }

  return (
    <div className="panel">
      <p className="panel-title">Interaction Details</p>
      <PulseDivider />

      <div className="field-row">
        <div className="field">
          <label>HCP Name</label>
          <input
            type="text"
            placeholder="Search or select HCP..."
            value={form.hcp_name}
            onChange={setField('hcp_name')}
          />
        </div>
        <div className="field">
          <label>Interaction Type</label>
          <select value={form.interaction_type} onChange={setField('interaction_type')}>
            <option>Meeting</option>
            <option>Call</option>
            <option>Email</option>
            <option>Conference</option>
          </select>
        </div>
      </div>

      <div className="field-row">
        <div className="field">
          <label>Date</label>
          <input type="date" value={form.date || ''} onChange={setField('date')} />
        </div>
        <div className="field">
          <label>Time</label>
          <input type="time" value={form.time || ''} onChange={setField('time')} />
        </div>
      </div>

      <div className="field-row">
        <div className="field" style={{ gridColumn: '1 / -1' }}>
          <label>Attendees</label>
          <input
            type="text"
            placeholder="Enter names or search..."
            value={form.attendees || ''}
            onChange={setField('attendees')}
          />
        </div>
      </div>

      <div className="field-row">
        <div className="field" style={{ gridColumn: '1 / -1' }}>
          <label>Topics Discussed</label>
          <textarea
            placeholder="Enter key discussion points..."
            value={form.topics_discussed || ''}
            onChange={setField('topics_discussed')}
          />
        </div>
      </div>

      <div className="section-gap">
        <div className="field-row">
          <div className="field">
            <label>Materials Shared</label>
            <input
              type="text"
              placeholder="No materials added"
              value={form.materials_shared || ''}
              onChange={setField('materials_shared')}
            />
          </div>
          <div className="field">
            <label>Samples Distributed</label>
            <input
              type="text"
              placeholder="No samples added"
              value={form.samples_distributed || ''}
              onChange={setField('samples_distributed')}
            />
          </div>
        </div>

        <div className="field" style={{ marginBottom: 16 }}>
          <label>Observed / Inferred HCP Sentiment</label>
          <div className="sentiment-options">
            {SENTIMENTS.map((s) => (
              <button
                type="button"
                key={s}
                className={`sentiment-chip ${form.sentiment === s ? `selected ${s}` : ''}`}
                onClick={() => dispatch(updateFormField({ field: 'sentiment', value: s }))}
              >
                {s}
              </button>
            ))}
          </div>
        </div>

        <div className="field-row">
          <div className="field" style={{ gridColumn: '1 / -1' }}>
            <label>Outcomes</label>
            <textarea
              placeholder="Key outcomes or agreements..."
              value={form.outcomes || ''}
              onChange={setField('outcomes')}
            />
          </div>
        </div>

        <div className="field-row">
          <div className="field" style={{ gridColumn: '1 / -1' }}>
            <label>Follow-up Actions</label>
            <textarea
              placeholder="Enter next steps or tasks..."
              value={form.followup_actions || ''}
              onChange={setField('followup_actions')}
            />
          </div>
        </div>

        {suggestedFollowups.length > 0 && (
          <div className="suggested-followups">
            <div className="heading">AI Suggested Follow-ups</div>
            <ul>
              {suggestedFollowups.map((f, idx) => (
                <li key={idx}>{f}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="form-actions">
        <button className="btn btn-ghost" onClick={() => dispatch(resetForm())}>
          Clear
        </button>
        <button className="btn btn-primary" onClick={handleSubmit}>
          {form.id ? 'Update Interaction' : 'Log Interaction'}
        </button>
      </div>
    </div>
  )
}
