import { useEffect, useRef } from 'react'
import type { ChatMessage as Message } from '../../types/chat'
import ChatAvatar from './chat-avatar'
import ChatMessage from './chat-message'
import ChatQuickQuestions from './chat-quick-questions'

interface Props {
  messages: Message[]
  sending: boolean
  onAsk: (text: string) => void
}

/** Scrollable message list that keeps the newest message in view. */
export default function ChatHistory({ messages, sending, onAsk }: Props) {
  const endRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, sending])

  return (
    <div className="flex-1 space-y-3 overflow-y-auto bg-gradient-to-b from-[#eaf3ff] to-[#f7faff] p-3">
      {messages.map((m, i) => <ChatMessage key={i} message={m} />)}
      {messages.length === 1 && !sending && <ChatQuickQuestions onAsk={onAsk} />}
      {sending && (
        <div className="flex items-end gap-2">
          <ChatAvatar size="sm" />
          <div className="flex gap-1 rounded-2xl rounded-bl-md bg-white px-4 py-3 shadow-sm" aria-label="Đang trả lời">
            {[0, 150, 300].map((delay) => (
              <span key={delay} className="h-2 w-2 animate-bounce rounded-full bg-[#0b5fd1]/60" style={{ animationDelay: `${delay}ms` }} />
            ))}
          </div>
        </div>
      )}
      <div ref={endRef} />
    </div>
  )
}
