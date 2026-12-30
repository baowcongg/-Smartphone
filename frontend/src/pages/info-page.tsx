import { Link, useParams } from 'react-router-dom'
import SiteLayout from '../components/site-layout'
import { INFO_PAGES } from '../info-pages'

/** Footer information page at /ho-tro/<slug>. */
export default function InfoPage() {
  const { slug } = useParams()
  const page = INFO_PAGES.find((p) => p.slug === slug)
  const title = page?.title ?? 'Không tìm thấy trang'
  const link = page ? page.link : { to: '/', label: 'Về trang chủ' }

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> › <span className="text-gray-800">{title}</span>
      </nav>
      <section className="rounded-xl bg-white p-6 shadow-sm">
        <h1 className="text-xl font-bold text-gray-800">{title}</h1>
        <div className="mt-3 max-w-3xl space-y-3 text-sm leading-6 text-gray-700">
          {(page?.paragraphs ?? ['Đường dẫn không tồn tại.']).map((text) => <p key={text}>{text}</p>)}
        </div>
        {link && <Link to={link.to} className="mt-5 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white">{link.label}</Link>}
      </section>
    </SiteLayout>
  )
}
