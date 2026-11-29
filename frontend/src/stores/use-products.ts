import { useEffect, useState } from 'react'
import type { Product } from '../types/product'

/** Fetches products from the FastAPI search endpoint; params mirror SearchProductsInput. */
export function useProducts(params: Record<string, string | number | boolean>) {
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)
  const key = new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString()

  useEffect(() => {
    const ctrl = new AbortController()
    setLoading(true)
    setError(false)
    fetch(`/api/products?${key}`, { signal: ctrl.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d: { products: Product[] }) => setProducts(d.products))
      .catch((e: unknown) => {
        if ((e as Error).name !== 'AbortError') setError(true)
      })
      .finally(() => {
        if (!ctrl.signal.aborted) setLoading(false)
      })
    return () => ctrl.abort()
  }, [key])

  return { products, loading, error }
}
