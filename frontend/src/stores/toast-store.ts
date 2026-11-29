import { useSyncExternalStore } from 'react'

export interface Toast {
  /** Changes on every call so a repeated message restarts its animation. */
  id: number
  message: string
  detail?: string
}

// Module-level store (same pattern as cart-store): any component can raise a toast, one host renders it.
let current: Toast | null = null
let seq = 0
let timer: ReturnType<typeof setTimeout> | undefined
const listeners = new Set<() => void>()
const emit = () => listeners.forEach((l) => l())

export function dismissToast() {
  clearTimeout(timer)
  current = null
  emit()
}

/** Shows one toast at a time; a new one replaces the current and restarts the auto-dismiss timer. */
export function showToast(message: string, detail?: string, durationMs = 2500) {
  clearTimeout(timer)
  current = { id: ++seq, message, detail }
  emit()
  timer = setTimeout(dismissToast, durationMs)
}

const subscribe = (l: () => void) => {
  listeners.add(l)
  return () => listeners.delete(l)
}

export const useToast = () => useSyncExternalStore(subscribe, () => current)
