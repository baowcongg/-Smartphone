import { Link } from 'react-router-dom'
import { formatVnd } from '../format-vnd'
import type { OrderDetail } from '../services/order-api'

/** SQLite stores UTC as "YYYY-MM-DD HH:MM:SS"; show it in the shopper's local time. */
const formatDate = (utc: string) => new Date(`${utc.replace(' ', 'T')}Z`).toLocaleString('vi-VN')

/** One placed order: recipient, lines, voucher and total. Shared by order lookup and "my orders". */
export default function OrderDetailCard({ order }: { order: OrderDetail }) {
  return (
    <section className="rounded-xl bg-white p-4 shadow-sm">
      <h2 className="text-lg font-bold text-gray-800">Mã đơn hàng: <span className="text-[#0b5fd1]">#{order.order_id}</span></h2>
      <p className="mt-1 text-sm text-gray-500">Đặt lúc {formatDate(order.created_at)} · {order.items.length} sản phẩm</p>
      <dl className="mt-3 grid gap-1 text-sm text-gray-700">
        <div><dt className="inline font-semibold">Người nhận: </dt><dd className="inline">{order.customer_name}</dd></div>
        <div><dt className="inline font-semibold">Địa chỉ: </dt><dd className="inline">{order.address}</dd></div>
        {order.note && <div><dt className="inline font-semibold">Ghi chú: </dt><dd className="inline">{order.note}</dd></div>}
      </dl>
      <ul className="mt-3 divide-y divide-gray-100 text-sm">
        {order.items.map((i) => (
          <li key={i.product_id} className="flex justify-between gap-3 py-2">
            <span className="min-w-0">
              {i.product_name}
              <span className="block text-xs text-gray-500">
                Mã SP: <Link to={`/san-pham/${i.product_id}`} className="font-medium text-[#0b5fd1] hover:underline">#{i.product_id}</Link>
                {' '}· {formatVnd(i.unit_price)} × {i.quantity}
              </span>
            </span>
            <span className="shrink-0 font-semibold">{formatVnd(i.unit_price * i.quantity)}</span>
          </li>
        ))}
      </ul>
      {order.discount > 0 && (
        <p className="mt-2 flex justify-between text-sm text-green-700">
          <span>Giảm giá{order.voucher_code ? ` (${order.voucher_code})` : ''}</span><span>-{formatVnd(order.discount)}</span>
        </p>
      )}
      <p className="mt-3 flex justify-between border-t border-gray-200 pt-3 font-bold">
        <span>Tổng cộng</span><span className="text-[#0b5fd1]">{formatVnd(order.total)}</span>
      </p>
    </section>
  )
}
