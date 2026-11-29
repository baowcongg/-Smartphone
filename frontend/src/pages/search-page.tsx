import { Link, useSearchParams } from 'react-router-dom'
import ProductCard from '../components/product-card'
import SiteLayout from '../components/site-layout'
import { useProductSearch } from '../stores/use-product-search'

/** Search results at /tim-kiem?q=… */
export default function SearchPage() {
  const params = useSearchParams()[0]
  const q = (params.get('q') ?? '').trim().slice(0, 80)
  // The phone-brand menu links with category=phone so "Apple" lists iPhones only, not iPads, Macs or AirPods.
  const category = params.get('category') === 'phone' ? 'phone' : undefined
  const { products, loading, error } = useProductSearch(q, category)

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> › <span className="text-gray-800">Tìm kiếm</span>
      </nav>
      <section className="rounded-xl bg-white p-4 shadow-sm">
        <h1 className="mb-3 text-lg font-bold text-gray-800">
          {q ? <>Kết quả cho “{q}”{!loading && !error && ` (${products.length})`}</> : 'Tìm kiếm'}
        </h1>
        {!q && <p className="py-8 text-center text-sm text-gray-500">Nhập tên máy, hãng, màu hoặc dung lượng để tìm.</p>}
        {error && <p className="py-8 text-center text-sm text-gray-500">Không tìm kiếm được. Kiểm tra backend (cổng 8100).</p>}
        {loading && (
          <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
            {Array.from({ length: 5 }, (_, i) => <div key={i} className="h-64 animate-pulse rounded-xl bg-gray-100" />)}
          </div>
        )}
        {q && !loading && !error && products.length === 0 && (
          <p className="py-8 text-center text-sm text-gray-500">
            Không tìm thấy sản phẩm nào phù hợp với “{q}”. Thử tên máy, hãng hoặc màu, ví dụ: iPhone 15, Galaxy S24, Pixel 9.
          </p>
        )}
        {products.length > 0 && (
          <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
            {products.map((p) => <ProductCard key={p.id} p={p} />)}
          </div>
        )}
      </section>
    </SiteLayout>
  )
}
