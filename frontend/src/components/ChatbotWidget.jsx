
import { useEffect, useRef, useState } from 'react'
import './ChatbotWidget.css'

const suggestions = [
  'Scholarships for students',
  'Schemes for farmers',
  'Women welfare schemes',
  'Pension schemes',
]

function ChatbotWidget() {
  const [isOpen, setIsOpen] = useState(false)
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: "Hello! I'm SevaSaathi, your SevaConnect assistant. Ask me about government schemes, scholarships, eligibility or benefits.",
    },
  ])
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  const sendMessage = async (text = message) => {
    const question = text.trim()

    if (!question || isLoading) return

    setMessages((previous) => [
      ...previous,
      { role: 'user', text: question },
    ])
    setMessage('')
    setIsLoading(true)

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: question }),
      })

      const data = await response.json()

      if (!response.ok || !data.success) {
        throw new Error(data.message || 'Unable to get a response.')
      }

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          text: data.answer,
          schemes: data.schemes || [],
        },
      ])
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          text: 'I could not connect to the scheme database. Please check that the SevaConnect backend is running and try again.',
        },
      ])
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="seva-chatbot">
      {isOpen && (
        <section className="seva-chat-panel" aria-label="SevaSaathi chat">
          <header className="seva-chat-header">
            <div className="seva-chat-avatar">S</div>

            <div className="seva-chat-heading">
              <h3>SevaSaathi</h3>
              <span>SevaConnect Assistant</span>
            </div>

            <button
              className="seva-chat-close"
              onClick={() => setIsOpen(false)}
              aria-label="Close chat"
            >
              ×
            </button>
          </header>

          <div className="seva-chat-messages">
            {messages.map((item, index) => (
              <div
                className={`seva-chat-message ${item.role}`}
                key={index}
              >
                <div className="seva-chat-bubble">
                  {item.text}
                </div>

                {item.schemes?.map((scheme) => (
                  <article
                    className="seva-scheme-result"
                    key={`${scheme.source_type}-${scheme.id}`}
                  >
                    <h4>{scheme.name}</h4>

                    {scheme.authority && (
                      <p>
                        <strong>Department:</strong> {scheme.authority}
                      </p>
                    )}

                    {scheme.category && (
                      <p>
                        <strong>Category:</strong> {scheme.category}
                      </p>
                    )}

                    <span className="seva-verification-status">
                      {scheme.verification_status === 'verified'
                        ? 'Verified'
                        : 'Pending official verification'}
                    </span>

                    {scheme.application_url && (
                      <a
                        href={scheme.application_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        View provided application link ↗
                      </a>
                    )}
                  </article>
                ))}
              </div>
            ))}

            {isLoading && (
              <div className="seva-chat-message assistant">
                <div className="seva-chat-bubble">
                  Searching schemes...
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {messages.length === 1 && (
            <div className="seva-chat-suggestions">
              <p>Try asking about:</p>
              {suggestions.map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => sendMessage(suggestion)}
                  disabled={isLoading}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          )}

          <p className="seva-chat-disclaimer">
            Scheme information may require official verification.
            Always check eligibility and the original source.
          </p>

          <form
            className="seva-chat-input-area"
            onSubmit={(event) => {
              event.preventDefault()
              sendMessage()
            }}
          >
            <input
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Ask about government schemes..."
              maxLength={500}
              aria-label="Your question"
            />

            <button
              type="submit"
              disabled={!message.trim() || isLoading}
              aria-label="Send message"
            >
              ➤
            </button>
          </form>
        </section>
      )}

      <button
        className="seva-chat-toggle"
        onClick={() => setIsOpen((previous) => !previous)}
        aria-label={isOpen ? 'Close SevaSaathi' : 'Open SevaSaathi'}
      >
        {isOpen ? '×' : '💬'}
      </button>
    </div>
  )
}

export default ChatbotWidget
