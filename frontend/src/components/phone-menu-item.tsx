import { useEffect, useRef, useState } from 'react'
import PhoneModelsPanel from './phone-models-panel'

/**
 * The "Điện thoại" row of a category list. Clicking it opens a panel beside the list (to its right) with every
 * phone model; clicking again, pressing Escape or clicking elsewhere closes it.
 *
 * The panel is absolutely positioned against the nearest positioned ancestor, so the list that contains this row
 * (the sidebar, or the header dropdown) must be `relative`/`absolute`: `left-full top-0` then puts the panel
 * right next to that list.
 */
export default function PhoneMenuItem({ icon, label, onNavigate }: { icon: string; label: string; onNavigate?: () => void }) {
  const [open, setOpen] = useState(false)
  const rowRef = useRef<HTMLLIElement>(null)

  useEffect(() => {
    if (!open) return
    // The panel is a DOM child of this <li>, so one contains() check covers both the row and the panel.
    const onPointerDown = (e: PointerEvent) => {
      if (!rowRef.current?.contains(e.target as Node)) setOpen(false)
    }
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false)
    }
    document.addEventListener('pointerdown', onPointerDown)
    document.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('pointerdown', onPointerDown)
      document.removeEventListener('keydown', onKeyDown)
    }
  }, [open])

  const close = () => {
    setOpen(false)
    onNavigate?.()
  }

  return (
    <li ref={rowRef}>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-haspopup="true"
        className={`flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm hover:bg-gray-100 hover:text-[#0b5fd1] ${open ? 'bg-gray-100 text-[#0b5fd1]' : 'text-gray-700'}`}
      >
        <span className="w-5 text-center">{icon}</span>
        <span className="flex-1">{label}</span>
        <span className="text-gray-400">›</span>
      </button>
      {open && (
        <div
          role="region"
          aria-label="Tất cả điện thoại"
          className="absolute left-full top-0 z-30 ml-2 w-[min(760px,calc(100vw-280px))] rounded-xl bg-white text-gray-700 shadow-2xl ring-1 ring-black/10"
        >
          <PhoneModelsPanel onNavigate={close} />
        </div>
      )}
    </li>
  )
}
