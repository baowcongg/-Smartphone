import type { ChatMessage as Message } from '../../types/chat'
import ChatAvatar from './chat-avatar'
import ChatProductCards from './chat-product-cards'
import ChatRichText from './chat-rich-text'

/** "products-apple.md" -> "products apple", a readable label for the reference list. */
const sourceLabel = (source: string) => source.replace(/\.[^.]+$/, '').replace(/[-_]/g, ' ')

export default function ChatMessage({ message }: { message: Message }) {
  const mine = message.role === 'user'
  const sources = message.sources ?? []
  return (
    <div className={`flex items-end gap-2 ${mine ? 'justify-end' : 'justify-start'}`}>
      {!mine && <ChatAvatar size="sm" />}
      <div className="max-w-[78%]">
        <p
          className={`whitespace-pre-wrap rounded-2xl px-3.5 py-2 text-sm leading-relaxed ${
            mine ? 'rounded-br-md bg-gradient-to-br from-[#2b8cff] to-[#0b5fd1] text-white shadow' : 'rounded-bl-md bg-white text-gray-800 shadow-sm ring-1 ring-black/5'
          }`}
        >
          {mine ? message.text : <ChatRichText text={message.text} />}
        </p>
        {!mine && message.products && <ChatProductCards products={message.products} />}
        {sources.length > 0 && (
          <details className="mt-1 px-1 text-xs text-gray-500">
            <summary className="cursor-pointer select-none">Nguồn tham khảo ({sources.length})</summary>
            <ul className="mt-1 space-y-1">
              {sources.map((s) => (
                <li key={s.source}>
                  <span className="font-medium text-gray-700">{sourceLabel(s.source)}</span>
                  <span className="block line-clamp-2">{s.excerpt}</span>
                </li>
              ))}
            </ul>
          </details>
        )}
      </div>
    </div>
  )
}
