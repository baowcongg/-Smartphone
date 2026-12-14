import { useSyncExternalStore } from 'react'
import { fetchMe, loginRequest, logoutRequest, registerRequest, type User } from '../services/auth-api'
import { clearCart } from './cart-store'
import { setVoucherCode } from './voucher-store'

interface AuthState {
  user: User | null
  /** False until the first /me answer arrives, so the UI does not flash "signed out" for a signed-in user. */
  ready: boolean
}

// Module-level store (same pattern as cart-store). The session itself is an HttpOnly cookie; only the
// public user fields live here.
let state: AuthState = { user: null, ready: false }
const listeners = new Set<() => void>()

function set(next: AuthState) {
  state = next
  listeners.forEach((l) => l())
}

// Restore the session on page load. A login that finished first wins over this older answer.
fetchMe()
  .catch(() => null)
  .then((user) => {
    if (!state.ready) set({ user, ready: true })
  })

export async function login(email: string, password: string) {
  set({ user: await loginRequest(email, password), ready: true })
}

export async function register(name: string, email: string, password: string) {
  set({ user: await registerRequest(name, email, password), ready: true })
}

export async function logout() {
  try {
    await logoutRequest()
  } finally {
    set({ user: null, ready: true }) // sign out locally even if the request failed
    // The cart and voucher live in localStorage; the next person on this browser must not inherit them.
    clearCart()
    setVoucherCode('')
  }
}

const subscribe = (l: () => void) => {
  listeners.add(l)
  return () => listeners.delete(l)
}

export const useAuth = () => useSyncExternalStore(subscribe, () => state)
