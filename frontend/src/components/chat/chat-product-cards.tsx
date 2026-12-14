import { Link } from 'react-router-dom'
import { specLabel } from '../../format-spec'
import { formatVnd } from '../../format-vnd'
import type { Product } from '../../types/product'

const MAX_CARDS = 6

interface Variant {
  /** Cheapest in-stock colour (or the cheapest at all when every colour is sold out); its page is the link target. */
  product: Product
  colors: number
  inStock: boolean
}

/** The backend returns one row per colour; collapse them so "Galaxy A06 Đen" and "Galaxy A06 Vàng" are one card. */
function groupVariants(products: Product[]): Variant[] {
  const groups = new Map<string, Product[]>()
  for (const p of products) {
    const key = `${p.brand}|${p.model}|${p.ram_gb}|${p.rom_gb}|${p.condition}`
    const rows = groups.get(key)
    if (!rows) groups.set(key, [p])
    else if (!rows.some((r) => r.id === p.id)) rows.push(p)
  }
  return [...groups.values()].map((rows) => {
    const inStock = rows.filter((r) => r.stock > 0)
    const pool = inStock.length ? inStock : rows
    const product = pool.reduce((a, b) => (b.retail_price < a.retail_price ? b : a))
    return { product, colors: new Set(rows.map((r) => r.color)).size, inStock: inStock.length > 0 }
  })
}

/** Horizontally scrolling product cards under a bot reply; each opens the product page. */
export default function ChatProductCards({ products }: { products: Product[] }) {
  const variants = groupVariants(products)
  if (!variants.length) return null
  const shown = variants.slice(0, MAX_CARDS)
  const hidden = variants.length - shown.length

  return (
    <div className="mt-2" aria-label="Sản phẩm gợi ý">
      <ul className="flex snap-x gap-2 overflow-x-auto pb-1">
        {shown.map(({ product: p, colors, inStock }) => (
          <li key={p.id} className="w-32 shrink-0 snap-start">
            <Link
              to={`/san-pham/${p.id}`}
              className="flex h-full flex-col rounded-xl bg-white p-2 text-gray-800 shadow-sm ring-1 ring-black/5 transition hover:ring-[#0b5fd1]"
            >
              <img src={p.image_url} alt={`${p.brand} ${p.model}`} loading="lazy" className="mx-auto aspect-square w-full object-contain" />
              <span className="mt-1 line-clamp-2 text-xs font-semibold leading-snug">
                {p.brand} {p.model}
              </span>
              {specLabel(p.ram_gb, p.rom_gb) && <span className="text-[11px] text-gray-500">{specLabel(p.ram_gb, p.rom_gb)}</span>}
              <span className="mt-auto pt-1 text-sm font-bold text-[#d70018]">{formatVnd(p.retail_price)}</span>
              <span className="text-[11px] text-gray-500">
                {inStock ? (colors > 1 ? `${colors} màu` : p.color) : 'Hết hàng'}
                {p.condition === 'used' && ' · máy cũ'}
              </span>
            </Link>
          </li>
        ))}
      </ul>
      {hidden > 0 && <p className="px-1 text-[11px] text-gray-500">và {hidden} sản phẩm khác</p>}
    </div>
  )
}
