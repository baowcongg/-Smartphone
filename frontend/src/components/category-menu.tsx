import { useEffect, useRef, useState } from 'react'
import { CATEGORIES, PHONE_CATEGORY_LABEL } from '../categories'
import CategoryLink from './category-link'
import PhoneMenuItem from './phone-menu-item'

/** Header "Danh mục" button; opens a panel under it (top-left) that stays reachable while the page is scrolled. */
export default function CategoryMenu() {
  const [open, setOpen] = useState(false)
  const rootRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!open) return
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
    <div ref={rootRef} className="relative hidden md:block">
      <button
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-haspopup="true"
        className={`flex items-center gap-1 rounded-lg px-3 py-2 text-sm ${open ? 'bg-white/35' : 'bg-white/20'}`}
      >
        ☰ Danh mục
      </button>
      {open && (
        <ul className="absolute left-0 top-full z-50 mt-2 w-[240px] rounded-xl bg-white p-1 text-gray-700 shadow-2xl ring-1 ring-black/10">
          {CATEGORIES.map(([icon, label]) =>
            label === PHONE_CATEGORY_LABEL ? (
              // Opens the phone-models panel beside this list; picking a model also closes the whole menu.
              <PhoneMenuItem key={label} icon={icon} label={label} onNavigate={() => setOpen(false)} />
            ) : (
              <li key={label} onClick={() => setOpen(false)}>
                <CategoryLink label={label} className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm hover:bg-gray-100 hover:text-[#0b5fd1]">
                  <span className="w-5 text-center">{icon}</span>
                  <span className="flex-1">{label}</span>
                  <span className="text-gray-400">›</span>
                </CategoryLink>
              </li>
            ),
          )}
        </ul>
      )}
    </div>
  )
}
