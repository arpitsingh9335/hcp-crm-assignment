import { useDispatch, useSelector } from 'react-redux'
import { loadInteractionIntoForm } from '../store/interactionSlice'

export default function InteractionsLog() {
  const dispatch = useDispatch()
  const interactions = useSelector((s) => s.interaction.interactions)

  if (!interactions.length) return null

  return (
    <div className="panel interactions-log">
      <p className="panel-title">Logged Interactions</p>
      <table>
        <thead>
          <tr>
            <th>HCP</th>
            <th>Type</th>
            <th>Sentiment</th>
            <th>Topics</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {interactions.map((i) => (
            <tr key={i.id}>
              <td>{i.hcp_name}</td>
              <td>{i.interaction_type}</td>
              <td>
                <span className={`badge ${i.sentiment || 'Neutral'}`}>{i.sentiment || 'Neutral'}</span>
              </td>
              <td>{(i.topics_discussed || '').slice(0, 60)}</td>
              <td>
                <button className="btn btn-ghost" onClick={() => dispatch(loadInteractionIntoForm(i))}>
                  Edit
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
