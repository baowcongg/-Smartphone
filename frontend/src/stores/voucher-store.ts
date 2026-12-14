import { useCallback, useEffect, useState, useSyncExternalStore } from 'react'
import { checkVoucher, type OrderRequest, type VoucherCheck } from '../services/order-api'

const STORAGE_KEY = 'voucher-v1'

// Only the code is persisted: the discount is re-checked against the server whenever the cart changes,
// so the cart page and the checkout page always agree and a stale discount is never shown.
let code = ''
try {
  code = localStorage.getItem(STORAGE_KEY) ?? ''
} catch {
  // Storage blocked: the voucher still works for this tab.
}
const listeners = new Set<() => void>()

export function setVoucherCode(next: string) {
  code = next
  try {
    if (next) localStorage.setItem(STORAGE_KEY, next)
    else localStorage.removeItem(STORAGE_KEY)
  } catch {
    // ignore
  }
  listeners.forEach((l) => l())
}

const subscribe = (l: () => void) => {
  listeners.add(l)
  return () => listeners.delete(l)
}

export interface VoucherState {
  /** The checked voucher for the current cart, or null when none is applied. */
  voucher: VoucherCheck | null
  error: string
  busy: boolean
  apply: (code: string) => void
  remove: () => void
}

/** Applied voucher shared by cart and checkout; re-validated against `items` on every change. */
export function useVoucher(items: OrderRequest['items']): VoucherState {
  const appliedCode = useSyncExternalStore(subscribe, () => code)
  const [voucher, setVoucher] = useState<VoucherCheck | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const itemsKey = JSON.stringify(items)

  useEffect(() => {
    if (!appliedCode) {
      setVoucher(null)
      // A rejected code clears appliedCode inside the request's .catch, which marks that request stale before its
      // .finally runs; without this the "Áp dụng" button stayed disabled forever after a wrong code.
      setBusy(false)
      return
    }
    let stale = false
    setBusy(true)
    checkVoucher(appliedCode, JSON.parse(itemsKey) as OrderRequest['items'])
      .then((v) => {
        if (stale) return
        setVoucher(v)
        setError('')
      })
      .catch((err: Error) => {
        if (stale) return
        setVoucher(null)
        setError(err.message)
        setVoucherCode('') // an invalid code must not keep following the customer around
      })
      .finally(() => { if (!stale) setBusy(false) })
    return () => { stale = true }
  }, [appliedCode, itemsKey])

  const apply = useCallback((next: string) => {
    setError('')
    setVoucherCode(next.trim())
  }, [])
  const remove = useCallback(() => {
    setError('')
    setVoucherCode('')
  }, [])
  return { voucher, error, busy, apply, remove }
}
