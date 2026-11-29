import { Link, useParams } from 'react-router-dom'
import AddToCartButton from '../components/add-to-cart-button'
import SiteLayout from '../components/site-layout'
import { specLabel } from '../format-spec'
import { formatVnd } from '../format-vnd'
import { useProduct } from '../stores/use-product'
import type { Product } from '../types/product'

const formatRom = (gb: number) => (gb >= 1024 ? `${gb / 1024}TB` : `${gb}GB`)

function Notice({ text }: { text: string }) {
  return (
    <section className="rounded-xl bg-white p-8 text-center shadow-sm">
      <p className="text-sm text-gray-600">{text}</p>
      <Link to="/" className="mt-4 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white">Về trang chủ</Link>
    </section>
  )
}

function Specs({ p }: { p: Product }) {
  const rows: [string, string][] = [
    ['Hãng', p.brand],
    ['Dòng máy', p.model],
    ...(p.ram_gb ? [['RAM', `${p.ram_gb}GB`] as [string, string]] : []),
    ...(p.rom_gb ? [['Bộ nhớ trong', formatRom(p.rom_gb)] as [string, string]] : []),
    ['Màu sắc', p.color],
    ['Tình trạng', p.condition === 'new' ? 'Mới 100%' : 'Hàng 99%'],
  ]
  return (
    <table className="w-full text-sm">
      <tbody>
        {rows.map(([k, v]) => (
          <tr key={k} className="border-b border-gray-100 last:border-0">
            <th className="w-40 py-2 text-left font-normal text-gray-500">{k}</th>
            <td className="py-2 font-medium">{v}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

/** Product detail at /san-pham/:id — image, price and specs of a single phone. */
export default function ProductDetailPage() {
  const { product: p, state } = useProduct(useParams().id)
  const title = p ? `${p.brand} ${p.model} ${specLabel(p.ram_gb, p.rom_gb)}`.trim() : 'Chi tiết sản phẩm'

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> › <span className="text-gray-800">{title}</span>
      </nav>
      {state === 'loading' && <Notice text="Đang tải sản phẩm…" />}
      {state === 'not-found' && <Notice text="Không tìm thấy sản phẩm." />}
      {state === 'error' && <Notice text="Không tải được sản phẩm, vui lòng thử lại." />}
      {state === 'ready' && p && (
        <section className="grid gap-6 rounded-xl bg-white p-5 shadow-sm md:grid-cols-2">
          <img src={p.image_url} alt={p.model} className="mx-auto aspect-square w-full max-w-md object-contain" />
          <div className="flex flex-col gap-4">
            <h1 className="text-xl font-bold">{title}</h1>
            <p className="text-2xl font-bold text-[#0b5fd1]">
              {formatVnd(p.retail_price)}
            </p>
            <AddToCartButton product={p} className="py-3 text-base" />
            <div>
              <h2 className="mb-1 text-sm font-semibold uppercase text-gray-700">Thông tin sản phẩm</h2>
              <Specs p={p} />
            </div>
          </div>
        </section>
      )}
    </SiteLayout>
  )
}
