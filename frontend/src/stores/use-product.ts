import { useEffect, useState } from 'react'
import type { Product } from '../types/product'

export type ProductState = 'loading' | 'ready' | 'not-found' | 'error'

/** Fetches one product from GET /api/products/{id}. */
export function useProduct(id: string | undefined) {
  const [product, setProduct] = useState<Product | null>(null)
  const [state, setState] = useState<ProductState>('loading')
  const validId = id !== undefined && /^\d+$/.test(id)

  useEffect(() => {
    if (!validId) return
    const ctrl = new AbortController()
    fetch(`/api/products/${id}`, { signal: ctrl.signal })
      .then((r) => {
        if (r.status === 404) return null
        return r.ok ? (r.json() as Promise<Product>) : Promise.reject(new Error(String(r.status)))
      })
      .then((p) => {
        setProduct(p)
        setState(p ? 'ready' : 'not-found')
      })
      .catch((e: unknown) => {
        if ((e as Error).name !== 'AbortError') setState('error')
      })
    return () => ctrl.abort()
  }, [id, validId])

  // A malformed id never reaches the network, so it is "not found" by derivation.
  return validId ? { product, state } : { product: null, state: 'not-found' as ProductState }
}
