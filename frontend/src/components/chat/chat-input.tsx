import { useState } from 'react'

/** Same cap as MAX_MESSAGE_CHARS in backend/app/schemas/chat.py; longer messages are rejected with 422. */
export const MAX_MESSAGE_CHARS = 500

interface Props {
  sending: boolean
  onSend: (text: string) => void
}

export default function ChatInput({ sending, onSend }: Props) {
  const [input, setInput] = useState('')

  function submit(e: React.FormEvent) {
    e.preventDefault()
    const text = input.trim()
    if (!text || sending) return
    setInput('')
    onSend(text)
  }

  return (
    <form onSubmit={submit} className="flex items-center gap-2 border-t border-gray-100 bg-white p-3">
      <input
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="Nhập tin nhắn..."
        maxLength={MAX_MESSAGE_CHARS}
        aria-label="Tin nhắn"
        className="min-w-0 flex-1 rounded-full bg-gray-100 px-4 py-2.5 text-sm outline-none ring-1 ring-transparent transition focus:bg-white focus:ring-[#0b5fd1]"
      />
      <button
        disabled={sending || !input.trim()}
        aria-label="Gửi"
        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-[#2b8cff] to-[#0b5fd1] text-white shadow transition hover:scale-105 disabled:opacity-40 disabled:hover:scale-100"
      >
        <svg viewBox="0 0 24 24" className="h-5 w-5 fill-current" aria-hidden="true"><path d="M3.4 20.4 21 12 3.4 3.6 3.4 10l12 2-12 2z" /></svg>
      </button>
    </form>
  )
}
