import type { ChatSource } from '../types/chat'

const FALLBACK_ERROR = 'Hiện chưa kết nối được tư vấn viên. Bạn thử lại sau nhé.'

export interface ChatReply {
  reply: string
  sources: ChatSource[]
}

/** POST /api/chat; resolves to the bot reply and its reference documents, rejects with a user-presentable message. */
export async function sendChatMessage(message: string, sessionId: string): Promise<ChatReply> {
  try {
    const r = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, session_id: sessionId }),
    })
    const d: { reply?: string; sources?: ChatSource[]; detail?: unknown } = await r.json().catch(() => ({}))
    if (!r.ok) throw new Error(typeof d.detail === 'string' ? d.detail : '')
    return { reply: d.reply ?? '', sources: d.sources ?? [] }
  } catch (err) {
    throw new Error(err instanceof Error && err.message ? err.message : FALLBACK_ERROR)
  }
}
