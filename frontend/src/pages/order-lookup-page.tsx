import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import FormField, { inputClass } from '../components/form-field'
import SiteLayout from '../components/site-layout'
import { formatVnd } from '../format-vnd'
import { lookupOrder, type OrderDetail } from '../services/order-api'

const PHONE = /^(0|\+?84)\d{9}$/

/** SQLite stores UTC as "YYYY-MM-DD HH:MM:SS"; show it in the shopper's local time. */
const formatDate = (utc: string) => new Date(`${utc.replace(' ', 'T')}Z`).toLocaleString('vi-VN')

function OrderResult({ order }: { order: OrderDetail }) {
  return (
    <section className="rounded-xl bg-white p-4 shadow-sm">
      <h2 className="text-lg font-bold text-gray-800">Đơn hàng #{order.order_id}</h2>
      <p className="mt-1 text-sm text-gray-500">Đặt lúc {formatDate(order.created_at)}</p>
      <dl className="mt-3 grid gap-1 text-sm text-gray-700">
        <div><dt className="inline font-semibold">Người nhận: </dt><dd className="inline">{order.customer_name}</dd></div>
        <div><dt className="inline font-semibold">Địa chỉ: </dt><dd className="inline">{order.address}</dd></div>
        {order.note && <div><dt className="inline font-semibold">Ghi chú: </dt><dd className="inline">{order.note}</dd></div>}
      </dl>
      <ul className="mt-3 divide-y divide-gray-100 text-sm">
        {order.items.map((i) => (
          <li key={i.product_name} className="flex justify-between gap-3 py-2">
            <span>{i.product_name} × {i.quantity}</span>
            <span className="font-semibold">{formatVnd(i.unit_price * i.quantity)}</span>
          </li>
        ))}
      </ul>
      <p className="mt-3 flex justify-between border-t border-gray-200 pt-3 font-bold">
        <span>Tổng cộng</span><span className="text-[#0b5fd1]">{formatVnd(order.total)}</span>
      </p>
    </section>
  )
}

/** /tra-cuu-don-hang: look an order up by its id and the phone number used at checkout. */
export default function OrderLookupPage() {
  const [order, setOrder] = useState<OrderDetail | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const id = Number(String(form.get('order_id') ?? '').trim().replace(/^#/, ''))
    const phone = String(form.get('phone') ?? '').replace(/[\s.-]/g, '')
    setOrder(null)
    if (!Number.isInteger(id) || id < 1) return setError('Mã đơn hàng không hợp lệ')
    if (!PHONE.test(phone)) return setError('Số điện thoại không hợp lệ')
    setLoading(true)
    setError('')
    try {
      setOrder(await lookupOrder(id, phone))
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> › <span className="text-gray-800">Tra cứu đơn hàng</span>
      </nav>
      <form onSubmit={submit} noValidate className="flex max-w-xl flex-col gap-3 rounded-xl bg-white p-4 shadow-sm">
        <h1 className="text-lg font-bold text-gray-800">Tra cứu đơn hàng</h1>
        <FormField label="Mã đơn hàng"><input name="order_id" inputMode="numeric" maxLength={12} placeholder="Ví dụ: 12" className={inputClass} /></FormField>
        <FormField label="Số điện thoại đặt hàng"><input name="phone" type="tel" maxLength={20} autoComplete="tel" className={inputClass} /></FormField>
        {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
        <button type="submit" disabled={loading} className="rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white disabled:opacity-60">
          {loading ? 'Đang tra cứu...' : 'Tra cứu'}
        </button>
      </form>
      {order && <OrderResult order={order} />}
    </SiteLayout>
  )
}
