import { useEffect, useState } from 'react'

export interface BrandModels {
  brand: string
  models: string[]
}

interface State {
  groups: BrandModels[] | null
  error: boolean
}

// The list only changes when the catalog does, so one request serves every menu and every re-open.
let cached: Promise<BrandModels[]> | null = null

function load(): Promise<BrandModels[]> {
  cached ??= fetch('/api/products/models')
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
    .then((d: { brands: BrandModels[] }) => d.brands)
    .catch((e: unknown) => {
      cached = null // let the next open retry instead of remembering the failure
      throw e
    })
  return cached
}

/** All brands with their model names. Nothing is fetched until `enabled` first becomes true. */
export function usePhoneModels(enabled: boolean) {
  const [state, setState] = useState<State>({ groups: null, error: false })

  useEffect(() => {
    if (!enabled) return
    let active = true
    load()
      .then((groups) => active && setState({ groups, error: false }))
      .catch(() => active && setState({ groups: null, error: true }))
    return () => {
      active = false
    }
  }, [enabled])

  return { ...state, loading: enabled && state.groups === null && !state.error }
}
