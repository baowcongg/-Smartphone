import { useState } from 'react'
import { useChatStore } from '../../stores/chat-store'
import ChatAvatar from './chat-avatar'
import ChatHistory from './chat-history'
import ChatInput from './chat-input'

/** Floating chat bubble fixed at the bottom-right; talks to POST /api/chat. */
export default function ChatWidget() {
  const [open, setOpen] = useState(false)
  const { messages, sending, send } = useChatStore()

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col items-end gap-3">
      {open && (
        <section className="flex h-[520px] max-h-[78vh] w-[360px] max-w-[calc(100vw-2rem)] flex-col overflow-hidden rounded-3xl bg-white shadow-2xl ring-1 ring-black/10">
          <header className="flex items-center gap-3 bg-gradient-to-r from-[#0b5fd1] to-[#2b8cff] px-4 py-3 text-white">
            <ChatAvatar online />
            <div className="flex-1">
              <p className="font-bold leading-tight">Nhân viên tư vấn</p>
              <p className="text-xs text-white/85">Trực tuyến · Phản hồi ngay</p>
            </div>
            <button onClick={() => setOpen(false)} aria-label="Đóng chat" className="flex h-8 w-8 items-center justify-center rounded-full text-xl leading-none transition hover:bg-white/20">×</button>
          </header>
          <ChatHistory messages={messages} sending={sending} onAsk={send} />
          <ChatInput sending={sending} onSend={send} />
        </section>
      )}
      <button
        onClick={() => setOpen((o) => !o)}
        // The accessible name must contain the visible text ("Liên hệ") so voice-control users can say it (WCAG 2.5.3).
        aria-label={open ? 'Đóng chat' : 'Liên hệ tư vấn'}
        className={`flex h-14 items-center justify-center gap-2 rounded-full bg-gradient-to-br from-[#2b8cff] to-[#0b5fd1] text-2xl text-white shadow-xl shadow-blue-500/40 ring-4 ring-white/70 transition hover:scale-105 ${open ? 'w-14' : 'px-5'}`}
      >
        {open ? '×' : (<><span>💬</span><span className="text-base font-semibold">Liên hệ</span></>)}
      </button>
    </div>
  )
}
