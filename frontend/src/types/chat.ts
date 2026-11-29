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
}
