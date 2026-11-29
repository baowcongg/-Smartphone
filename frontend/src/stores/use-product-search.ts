import { useEffect, useState } from 'react'
import type { Product } from '../types/product'

const MAX_RESULTS = 300 // the API's ceiling for text search; a whole brand has well over 100 rows

interface Result {
  q: string
  products: Product[]
  error: boolean
}

/** Free-text search via GET /api/products/search; `loading` is derived, so no setState runs in the effect body. */
export function useProductSearch(q: string, category?: string) {
  const [result, setResult] = useState<Result | null>(null)

  useEffect(() => {
    if (!q) return
    const ctrl = new AbortController()
    fetch(`/api/products/search?${new URLSearchParams({ q, limit: String(MAX_RESULTS), ...(category ? { category } : {}) })}`, { signal: ctrl.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d: { products: Product[] }) => setResult({ q, products: d.products, error: false }))
      .catch((e: unknown) => {
        if ((e as Error).name !== 'AbortError') setResult({ q, products: [], error: true })
      })
    return () => ctrl.abort()
  }, [q, category])

  // A stored result only counts if it belongs to the current query.
  const current = result?.q === q ? result : null
  return { products: current?.products ?? [], loading: q !== '' && current === null, error: current?.error ?? false }
}
