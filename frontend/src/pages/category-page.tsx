import { Link, useParams } from 'react-router-dom'
import ProductSection from '../components/product-section'
import SiteLayout from '../components/site-layout'
import { pageBySlug } from '../category-pages'

/** One page per category at /<slug>. pages with a `category` or `condition` list matching products; the rest show a placeholder. */
export default function CategoryPage() {
  const page = pageBySlug(useParams().slug)
  const title = page?.title ?? 'Không tìm thấy trang'

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> › <span className="text-gray-800">{title}</span>
      </nav>
      {page?.slug === 'khuyen-mai' ? (
        <ProductSection id="khuyen-mai" title="Khuyến mãi" chips={[]} limit={20} />
      ) : page && 'category' in page ? (
        <ProductSection id={page.slug} title={page.title} chips={[]} limit={20} category={page.category} />
      ) : page && 'condition' in page ? (
        <ProductSection id={page.slug} title={page.title} chips={[]} limit={100} condition={page.condition} />
      ) : (
        <section className="rounded-xl bg-white p-8 text-center shadow-sm">
          <h1 className="text-lg font-bold uppercase text-gray-800">{title}</h1>
          <p className="mt-2 text-sm text-gray-500">
            {page ? 'Danh mục này đang được cập nhật.' : 'Đường dẫn không tồn tại.'}
          </p>
          <Link to="/" className="mt-4 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white">Về trang chủ</Link>
        </section>
      )}
    </SiteLayout>
  )
}
