import { useEffect, useState } from 'react'

const SHOW_AFTER_PX = 400

/** Pill-shaped "Lên đầu" button above the chat bubble (bottom-right); appears once the page is scrolled down. */
export default function BackToTopButton() {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY > SHOW_AFTER_PX)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  if (!visible) return null
  return (
    <button
      onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
      aria-label="Quay lại đầu trang"
      // bottom-24 = chat button (bottom-4 + h-14) plus a gap, so the two never touch.
      className="fixed bottom-24 right-4 z-40 flex h-12 items-center justify-center rounded-full bg-white px-4 text-sm font-semibold text-[#0b5fd1] shadow-lg ring-1 ring-black/10 transition hover:scale-105 hover:bg-gray-50"
    >
      Lên đầu
    </button>
  )
}
