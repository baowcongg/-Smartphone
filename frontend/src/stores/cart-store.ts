import { useSyncExternalStore } from 'react'
import type { Product } from '../types/product'

/** What the cart keeps of a product: enough to render a row without refetching. */
export interface CartItem {
  id: number
  brand: string
  model: string
  ram_gb: number
  rom_gb: number
  color: string
  retail_price: number
  image_url: string
  /** Stock when the item was added; caps the quantity. */
  stock: number
  quantity: number
}

const STORAGE_KEY = 'cart-v1'

const isCartItem = (x: unknown): x is CartItem => {
  const i = x as CartItem
  return (
    typeof i === 'object' && i !== null &&
    Number.isInteger(i.id) && typeof i.retail_price === 'number' &&
    Number.isInteger(i.stock) && Number.isInteger(i.quantity) && i.quantity > 0
  )
}

/** Reads the persisted cart; anything unreadable or malformed means an empty cart. */
function load(): CartItem[] {
  try {
    const parsed: unknown = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '[]')
    return Array.isArray(parsed) ? parsed.filter(isCartItem) : []
  } catch {
    return []
  }
}

// Module-level store: the header badge, product cards and cart page all read the same state.
let items: CartItem[] = load()
const listeners = new Set<() => void>()

function commit(next: CartItem[], persist = true) {
  items = next
  if (persist) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
    } catch {
      // Storage full or blocked (private mode): the cart still works for this tab.
    }
  }
  listeners.forEach((l) => l())
}

// Another tab changed the cart.
window.addEventListener('storage', (e) => {
  if (e.key === STORAGE_KEY) commit(load(), false)
})

const subscribe = (l: () => void) => {
  listeners.add(l)
  return () => listeners.delete(l)
}
const getSnapshot = () => items

/** Adds one unit; returns false when the product is sold out or the cart already holds all its stock. */
export function addToCart(p: Product): boolean {
  if (p.stock <= 0) return false
  const existing = items.find((i) => i.id === p.id)
  if (!existing) {
    const { id, brand, model, ram_gb, rom_gb, color, retail_price, image_url, stock } = p
    commit([...items, { id, brand, model, ram_gb, rom_gb, color, retail_price, image_url, stock, quantity: 1 }])
    return true
  }
  if (existing.quantity >= existing.stock) return false
  commit(items.map((i) => (i.id === p.id ? { ...i, quantity: i.quantity + 1 } : i)))
  return true
}

/** Sets the quantity, clamped to 1..stock. Use removeFromCart to delete. */
export function setQuantity(id: number, quantity: number) {
  commit(items.map((i) => (i.id === id ? { ...i, quantity: Math.min(Math.max(1, quantity), i.stock) } : i)))
}

export const removeFromCart = (id: number) => commit(items.filter((i) => i.id !== id))
export const clearCart = () => commit([])

export function useCart() {
  const current = useSyncExternalStore(subscribe, getSnapshot)
  return {
    items: current,
    count: current.reduce((n, i) => n + i.quantity, 0),
    total: current.reduce((sum, i) => sum + i.retail_price * i.quantity, 0),
  }
}
