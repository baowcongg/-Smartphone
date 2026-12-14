import type { Product } from './product'

/** A retrieved document the bot's answer was grounded on. */
export interface ChatSource {
  source: string
  excerpt: string
  score: number
}

export interface ChatMessage {
  role: 'user' | 'bot'
  text: string
  sources?: ChatSource[]
  /** Catalog rows the bot looked up for this answer (one per colour), shown as cards under the reply. */
  products?: Product[]
}
