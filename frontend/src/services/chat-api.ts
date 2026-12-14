import type { ChatSource } from '../types/chat'
import type { Product } from '../types/product'

const FALLBACK_ERROR = 'Hiện chưa kết nối được tư vấn viên. Bạn thử lại sau nhé.'

/** Mirrors ChatResponse in backend/app/schemas/chat.py. */
export interface ChatReply {
  reply: string
  products: Product[]
  sources: ChatSource[]
}

/** POST /api/chat; resolves to the bot reply, the products it found and its reference documents.
 *  Rejects with a user-presentable message. */
export async function sendChatMessage(message: string, sessionId: string): Promise<ChatReply> {
  try {
    const r = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, session_id: sessionId }),
    })
    const d: Partial<ChatReply> & { detail?: unknown } = await r.json().catch(() => ({}))
    // 422 carries pydantic's list of field errors, not a sentence: say what is wrong instead of "cannot connect".
    if (r.status === 422) throw new Error('Tin nhắn không hợp lệ hoặc quá dài (tối đa 500 ký tự).')
    if (!r.ok) throw new Error(typeof d.detail === 'string' ? d.detail : '')
    return { reply: d.reply ?? '', products: d.products ?? [], sources: d.sources ?? [] }
  } catch (err) {
    throw new Error(err instanceof Error && err.message ? err.message : FALLBACK_ERROR)
  }
}
