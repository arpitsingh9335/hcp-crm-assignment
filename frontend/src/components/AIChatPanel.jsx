import { useState, useRef, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { sendChatMessage, addChatMessage } from '../store/interactionSlice'

export default function AIChatPanel() {
  const dispatch = useDispatch()
  const { chatMessages, status, form } = useSelector((s) => s.interaction)
  const [input, setInput] = useState('')
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatMessages])

  const handleSend = () => {
    if (!input.trim()) return
    dispatch(addChatMessage({ role: 'user', text: input }))
    dispatch(sendChatMessage({ message: input, interactionId: form.id }))
    setInput('')
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="ai-console">
      <div className="ai-console-header">
        <div className="title">
          <span className="dot" />
          AI Assistant
        </div>
        <div className="desc">Log interaction via chat, powered by LangGraph + Groq</div>
      </div>

      <div className="ai-console-messages">
        {chatMessages.map((m, idx) => (
          <div key={idx} className={`chat-bubble ${m.role === 'user' ? 'user' : 'assistant'}`}>
            {m.text}
          </div>
        ))}
        {status === 'loading' && (
          <div className="chat-bubble assistant">Thinking…</div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="ai-console-input">
        <input
          type="text"
          placeholder="Describe interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button onClick={handleSend} disabled={status === 'loading'}>
          Log
        </button>
      </div>
    </div>
  )
}
