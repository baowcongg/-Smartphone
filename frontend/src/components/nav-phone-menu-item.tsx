import { useEffect, useRef, useState } from 'react'
import PhoneModelsPanel from './phone-models-panel'

/**
 * The "Điện thoại" entry of the header's horizontal bar. Clicking it opens the phone-brand panel under the bar
 * (same panel as the "Danh mục" menu); clicking again, pressing Escape or clicking elsewhere closes it.
 * The bar's <ul> must not clip overflow, otherwise the absolutely positioned panel would be cut off.
 */
export default function NavPhoneMenuItem({ label }: { label: string }) {
  const [open, setOpen] = useState(false)
  const rootRef = useRef<HTMLLIElement>(null)

  useEffect(() => {
    if (!open) return
    // The panel is a DOM child of this <li>, so one contains() check covers both the button and the panel.
    const onPointerDown = (e: PointerEvent) => {
      if (!rootRef.current?.contains(e.target as Node)) setOpen(false)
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

  return (
    <li ref={rootRef} className="relative">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-haspopup="true"
        className={`block whitespace-nowrap px-3 py-2 hover:bg-white/15 ${open ? 'bg-white/25' : ''}`}
      >
        {label} <span className="text-xs opacity-80">▾</span>
      </button>
      {open && (
        <div
          role="region"
          aria-label="Chọn hãng điện thoại"
          className="absolute left-0 top-full z-50 w-[min(760px,calc(100vw-24px))] rounded-b-xl bg-white text-gray-700 shadow-2xl ring-1 ring-black/10"
        >
          <PhoneModelsPanel onNavigate={() => setOpen(false)} />
        </div>
      )}
    </li>
  )
}
