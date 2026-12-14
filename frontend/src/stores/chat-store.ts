import { useState } from 'react'
import { sendChatMessage } from '../services/chat-api'
import type { ChatMessage } from '../types/chat'

const GREETING: ChatMessage = {
  role: 'bot',
  text: 'Xin chào! Mình có thể giúp bạn tìm điện thoại. Bạn cần hãng nào, tầm giá bao nhiêu?',
}

/** Conversation state for the chat widget; the server keeps history under the per-page-load session id. */
export function useChatStore() {
  const [messages, setMessages] = useState<ChatMessage[]>([GREETING])
  const [sending, setSending] = useState(false)
  const [sessionId] = useState(() => crypto.randomUUID())

  async function send(text: string) {
    if (!text || sending) return
    setMessages((m) => [...m, { role: 'user', text }])
    setSending(true)
    try {
      const { reply, products, sources } = await sendChatMessage(text, sessionId)
      setMessages((m) => [...m, { role: 'bot', text: reply, products, sources }])
    } catch (err) {
      // The message is already a full sentence ("Bạn gửi quá nhanh..."); prefixing "Xin lỗi, " broke its capitalisation.
      setMessages((m) => [...m, { role: 'bot', text: (err as Error).message }])
    } finally {
      setSending(false)
    }
  }

  return { messages, sending, send }
}
