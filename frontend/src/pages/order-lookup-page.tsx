import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import FormField, { inputClass } from '../components/form-field'
import OrderDetailCard from '../components/order-detail-card'
import SiteLayout from '../components/site-layout'
import { lookupOrder, type OrderDetail } from '../services/order-api'

const PHONE = /^(0|\+?84)\d{9}$/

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
      {order && <OrderDetailCard order={order} />}
    </SiteLayout>
  )
}
