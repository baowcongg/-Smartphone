import { specLabel } from '../format-spec'
import { Link } from 'react-router-dom'
import { formatVnd } from '../format-vnd'
import type { Product } from '../types/product'
import AddToCartButton from './add-to-cart-button'

export default function ProductCard({ p }: { p: Product }) {
  return (
    <div className="relative flex flex-col rounded-xl border border-gray-200 bg-white p-3 text-black transition hover:shadow-md">
      {/* The button sits outside the link: interactive elements must not nest inside <a>. */}
      <Link to={`/san-pham/${p.id}`} className="flex flex-1 flex-col">
        <img src={p.image_url} alt={p.model} loading="lazy" className="mx-auto aspect-square w-full object-contain" />
        <h3 className="mt-2 line-clamp-2 min-h-10 text-sm font-semibold">
          {p.brand} {p.model} {specLabel(p.ram_gb, p.rom_gb)}
        </h3>
        <div className="mt-1 flex items-baseline gap-2">
          <span className="font-bold">{formatVnd(p.retail_price)}</span>
        </div>
        <div className="mt-1 flex flex-wrap gap-1 text-[11px]">
          <span className="rounded bg-gray-100 px-1.5 py-0.5">{p.color}</span>
          {p.stock <= 0 && <span className="rounded bg-gray-100 px-1.5 py-0.5">Hết hàng</span>}
        </div>
      </Link>
      <AddToCartButton product={p} className="mt-2" />
    </div>
  )
}
