import { Link } from 'react-router-dom'
import { INFO_PAGES } from '../info-pages'
import NewsletterForm from './newsletter-form'

const HOTLINES = [
  { label: 'Bảo hành: 1800 2064 (8:00 - 21:00)', tel: '18002064' },
  { label: 'Khiếu nại: 1800 2063 (8:00 - 21:30)', tel: '18002063' },
]
const GROUPS = [
  { title: 'Thông tin và chính sách', group: 'policy' },
  { title: 'Dịch vụ khác', group: 'service' },
] as const

export default function SiteFooter() {
  return (
    <footer className="mt-6 border-t bg-white">
      <div className="mx-auto grid max-w-[1200px] gap-6 px-3 py-8 text-sm text-gray-600 md:grid-cols-4">
        <div>
          <h4 className="mb-2 font-bold text-gray-800">Tổng đài hỗ trợ</h4>
          <ul className="space-y-1">
            {HOTLINES.map((h) => <li key={h.tel}><a href={`tel:${h.tel}`} className="hover:text-[#0b5fd1]">{h.label}</a></li>)}
          </ul>
        </div>
        {GROUPS.map(({ title, group }) => (
          <div key={group}>
            <h4 className="mb-2 font-bold text-gray-800">{title}</h4>
            <ul className="space-y-1">
              {INFO_PAGES.filter((p) => p.group === group).map((p) => (
                <li key={p.slug}><Link to={`/ho-tro/${p.slug}`} className="hover:text-[#0b5fd1]">{p.title}</Link></li>
              ))}
            </ul>
          </div>
        ))}
        <div>
          <h4 className="mb-2 font-bold text-gray-800">Đăng ký nhận tin</h4>
          <p className="mb-2">Nhận voucher 10% cho khách hàng mới.</p>
          <NewsletterForm />
        </div>
      </div>
      <p className="border-t py-3 text-center text-xs text-gray-400">Giao diện mô phỏng cho mục đích học tập - không phải trang chính thức.</p>
    </footer>
  )
}
