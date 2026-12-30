import { Link } from 'react-router-dom'
import { useProducts } from '../stores/use-products'
import type { Product } from '../types/product'
import ProductCard from './product-card'

interface Props {
  /** Anchor id that category links scroll to. */
  id: string
  title: string
  /** Decorative brand/tag chips next to the title. */
  chips: string[]
  /** Brand sent to the API; omit for "all brands". */
  brand?: string
  /** Max cards to fetch (API caps at 20). */
  limit?: number
  /** Order cards by iPhone generation (newest first), then price high to low. */
  newestFirst?: boolean
  /** Category page mode: list every product of this category, not just the featured phones. */
  category?: Product['category']
  /** Category page mode: every product in this condition, across all categories. */
  condition?: Product['condition']
  /** Target of "Xem tất cả"; omit on pages that already show the full list. */
  viewAllTo?: string
}

/** Generation number from the model name; "iPhone Air" belongs to the 17 generation, "iPhone Duo" is newer than 18. */
function generation(model: string): number {
  if (/duo/i.test(model)) return 19
  if (/air/i.test(model)) return 17
  return Number(/\d+/.exec(model)?.[0] ?? 0)
}

export default function ProductSection({ id, title, chips, brand, limit = 10, newestFirst, category, condition, viewAllTo }: Props) {
  // featured_only: the catalog also holds search-only phones (more colours, sizes, brands) that stay off the homepage.
  const { products: fetched, loading, error } = useProducts({ in_stock_only: false, limit, ...(category ? { category } : condition ? {} : { featured_only: true }), ...(condition ? { condition } : {}), ...(brand ? { brand } : {}) })
  const products = newestFirst
    ? [...fetched].sort((a, b) => generation(b.model) - generation(a.model) || b.retail_price - a.retail_price)
    : fetched
  return (
    // scroll-mt clears the sticky two-row header when jumping to the section.
    <section id={id} className="scroll-mt-28 rounded-xl bg-white p-4 shadow-sm">
      <div className="mb-3 flex flex-wrap items-center gap-3">
        <h2 className="text-lg font-bold uppercase text-gray-800">{title}</h2>
        <div className="flex flex-1 flex-wrap gap-2">
          {chips.map((b) => (
            <span key={b} className="rounded-full border border-gray-300 px-3 py-0.5 text-xs text-gray-600">{b}</span>
          ))}
        </div>
        {viewAllTo && <Link to={viewAllTo} className="text-sm text-[#2563eb]">Xem tất cả</Link>}
      </div>
      {error && <p className="py-8 text-center text-sm text-gray-500">Không tải được sản phẩm. Kiểm tra backend (cổng 8100).</p>}
      {loading && (
        <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
          {Array.from({ length: 5 }, (_, i) => <div key={i} className="h-64 animate-pulse rounded-xl bg-gray-100" />)}
        </div>
      )}
      {!loading && !error && (
        <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
          {products.map((p) => <ProductCard key={p.id} p={p} />)}
        </div>
      )}
    </section>
  )
}
