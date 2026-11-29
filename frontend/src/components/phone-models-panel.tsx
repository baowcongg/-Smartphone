import { createSearchParams, Link } from 'react-router-dom'
import { usePhoneModels } from '../stores/use-phone-models'

const searchLink = (q: string) => ({ pathname: '/tim-kiem', search: createSearchParams({ q, category: 'phone' }).toString() })

/** Every phone brand; each name opens the search results for it. */
export default function PhoneModelsPanel({ onNavigate }: { onNavigate: () => void }) {
  const { groups, loading, error } = usePhoneModels(true)

  return (
    <div className="max-h-[70vh] overflow-y-auto p-4">
      <h2 className="mb-3 text-sm font-bold uppercase text-gray-800">Chọn hãng điện thoại</h2>
      {loading && <p className="py-6 text-center text-sm text-gray-500">Đang tải…</p>}
      {error && <p className="py-6 text-center text-sm text-gray-500">Không tải được danh sách. Kiểm tra backend (cổng 8100).</p>}
      {groups && (
        <ul className="grid grid-cols-2 gap-2 md:grid-cols-3 xl:grid-cols-4">
          {groups.map((g) => (
            <li key={g.brand}>
              <Link to={searchLink(g.brand)} onClick={onNavigate} className="block rounded-lg px-3 py-2 text-sm font-semibold text-[#0b5fd1] hover:bg-gray-100">
                {g.brand}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
