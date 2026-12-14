import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'

// Sections above the target finish loading after navigation and push it down, so re-aim a few times.
const RETRY_DELAYS_MS = [500, 1200]
const USER_SCROLL_EVENTS = ['wheel', 'touchstart', 'keydown'] as const

/** "#%ZZ" makes decodeURIComponent throw, which used to blank the whole page; fall back to the raw text. */
function decodeHash(raw: string): string {
  try {
    return decodeURIComponent(raw)
  } catch {
    return raw
  }
}

/** Router does not scroll on its own: jump to the #section if present, otherwise reset to the top of the new page. */
export default function ScrollToHash() {
  const { pathname, hash, key } = useLocation()

  useEffect(() => {
    const target = hash ? document.getElementById(decodeHash(hash.slice(1))) : null
    if (!target) {
      window.scrollTo({ top: 0, behavior: 'instant' })
      return
    }
    target.scrollIntoView({ behavior: 'smooth' })

    const timers = RETRY_DELAYS_MS.map((ms) => window.setTimeout(() => target.scrollIntoView({ behavior: 'auto' }), ms))
    // Stop re-aiming as soon as the user takes over scrolling.
    const cancel = () => timers.forEach(window.clearTimeout)
    USER_SCROLL_EVENTS.forEach((e) => window.addEventListener(e, cancel, { once: true, passive: true }))
    return () => {
      cancel()
      USER_SCROLL_EVENTS.forEach((e) => window.removeEventListener(e, cancel))
    }
  }, [pathname, hash, key])

  return null
}
