import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import FormField, { inputClass } from '../components/form-field'
import SiteLayout from '../components/site-layout'
import VoucherInput from '../components/voucher-input'
import { formatVnd } from '../format-vnd'
import { placeOrder, type OrderConfirmation } from '../services/order-api'
import { useAuth } from '../stores/auth-store'
import { clearCart, useCart } from '../stores/cart-store'
import { useVoucher } from '../stores/voucher-store'

const PHONE = /^(0|\+?84)\d{9}$/

function Success({ order }: { order: OrderConfirmation }) {
  return (
    <section className="rounded-xl bg-white p-8 text-center shadow-sm">
      <p className="text-4xl">✅</p>
      <h1 className="mt-2 text-lg font-bold text-gray-800">Đặt hàng thành công</h1>
      <p className="mt-2 text-sm text-gray-600">
        Mã đơn hàng <span className="font-bold">#{order.order_id}</span> · {order.item_count} sản phẩm · Tổng{' '}
        <span className="font-bold text-[#0b5fd1]">{formatVnd(order.total)}</span>
        {order.discount > 0 && <> (đã giảm {formatVnd(order.discount)})</>}
      </p>
      <p className="mt-1 text-sm text-gray-500">Chúng tôi sẽ liên hệ qua số điện thoại của bạn để xác nhận đơn.</p>
      <Link to="/" className="mt-4 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white">Tiếp tục mua sắm</Link>
    </section>
  )
}

/** Checkout at /thanh-toan: order summary + contact form; POSTs to /api/orders and empties the cart on success. */
export default function CheckoutPage() {
  const { items, total } = useCart()
  const { user } = useAuth()
  const [confirmed, setConfirmed] = useState<OrderConfirmation | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const voucherState = useVoucher(items.map((i) => ({ product_id: i.id, quantity: i.quantity })))
  const { voucher } = voucherState
  const payable = total - (voucher?.discount ?? 0)

  const submit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const text = (k: string) => String(form.get(k) ?? '').trim()
    const phone = text('phone').replace(/[\s.-]/g, '')
    if (!text('customer_name')) return setError('Vui lòng nhập họ tên')
    if (!PHONE.test(phone)) return setError('Số điện thoại không hợp lệ')
    if (text('address').length < 5) return setError('Vui lòng nhập địa chỉ nhận hàng')

    setSubmitting(true)
    setError('')
    try {
      const order = await placeOrder({
        customer_name: text('customer_name'),
        phone,
        address: text('address'),
        note: text('note') || undefined,
        items: items.map((i) => ({ product_id: i.id, quantity: i.quantity })),
        voucher_code: voucher?.code,
      })
      clearCart()
      voucherState.remove()
      setConfirmed(order)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> ›{' '}
        <Link to="/gio-hang" className="hover:text-[#0b5fd1]">Giỏ hàng</Link> › <span className="text-gray-800">Thanh toán</span>
      </nav>
      {confirmed ? (
        <Success order={confirmed} />
      ) : items.length === 0 ? (
        <section className="rounded-xl bg-white p-8 text-center shadow-sm">
          <p className="text-sm text-gray-600">Giỏ hàng trống, chưa có gì để thanh toán.</p>
          <Link to="/" className="mt-4 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white">Tiếp tục mua sắm</Link>
        </section>
      ) : (
        <div className="grid gap-4 md:grid-cols-[1fr_340px]">
          <form onSubmit={submit} noValidate className="flex flex-col gap-3 rounded-xl bg-white p-4 shadow-sm">
            <h1 className="text-lg font-bold text-gray-800">Thông tin nhận hàng</h1>
            <FormField label="Họ và tên"><input key={user?.id ?? 'guest'} name="customer_name" defaultValue={user?.name} maxLength={100} autoComplete="name" className={inputClass} /></FormField>
            <FormField label="Số điện thoại"><input name="phone" type="tel" maxLength={20} autoComplete="tel" className={inputClass} /></FormField>
            <FormField label="Địa chỉ nhận hàng"><input name="address" maxLength={300} autoComplete="street-address" className={inputClass} /></FormField>
            <FormField label="Ghi chú (không bắt buộc)"><textarea name="note" maxLength={500} rows={3} className={inputClass} /></FormField>
            {error && <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">{error}</p>}
            <button
              type="submit"
              disabled={submitting}
              className="rounded-lg bg-[#0b5fd1] px-4 py-3 font-semibold text-white transition hover:bg-[#0a54ba] disabled:cursor-wait disabled:opacity-60"
            >
              {submitting ? 'Đang đặt hàng…' : `Đặt hàng · ${formatVnd(payable)}`}
            </button>
          </form>
          <aside className="h-fit rounded-xl bg-white p-4 shadow-sm">
            <h2 className="mb-2 text-sm font-semibold uppercase text-gray-700">Đơn hàng ({items.length})</h2>
            <ul className="divide-y divide-gray-100 text-sm">
              {items.map((i) => (
                <li key={i.id} className="flex justify-between gap-2 py-2">
                  <span className="min-w-0">{i.brand} {i.model} <span className="text-gray-500">× {i.quantity}</span></span>
                  <span className="shrink-0 font-medium">{formatVnd(i.retail_price * i.quantity)}</span>
                </li>
              ))}
            </ul>
            <VoucherInput {...voucherState} />
            {voucher && (
              <p className="mt-2 flex justify-between text-sm text-green-700">
                <span>Giảm giá ({voucher.code})</span><span>-{formatVnd(voucher.discount)}</span>
              </p>
            )}
            <p className="mt-2 flex justify-between border-t border-gray-200 pt-2 font-bold">
              <span>Tổng cộng</span><span className="text-[#0b5fd1]">{formatVnd(payable)}</span>
            </p>
          </aside>
        </div>
      )}
    </SiteLayout>
  )
}
