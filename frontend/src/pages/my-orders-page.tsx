import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import OrderDetailCard from '../components/order-detail-card'
import SiteLayout from '../components/site-layout'
import { listMyOrders, type OrderDetail } from '../services/order-api'
import { useAuth } from '../stores/auth-store'

/** /don-hang-cua-toi: orders the signed-in account has placed, newest first. */
export default function MyOrdersPage() {
  const { user, ready } = useAuth()
  const [orders, setOrders] = useState<OrderDetail[] | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!user) return
    let stale = false
    listMyOrders()
      .then((list) => { if (!stale) setOrders(list) })
      .catch((err: Error) => { if (!stale) setError(err.message) })
    return () => { stale = true }
  }, [user])

  const box = 'rounded-xl bg-white p-8 text-center text-sm text-gray-600 shadow-sm'
  let body
  if (!ready) body = null
  else if (!user) {
    body = (
      <section className={box}>
        <p>Vui lòng đăng nhập để xem các đơn hàng đã chốt.</p>
        <Link to="/dang-nhap" className="mt-4 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 font-semibold text-white">Đăng nhập</Link>
        <p className="mt-3 text-xs text-gray-500">Đơn đặt khi chưa đăng nhập: <Link to="/tra-cuu-don-hang" className="text-[#0b5fd1]">tra cứu bằng mã đơn và số điện thoại</Link>.</p>
      </section>
    )
  } else if (error) body = <p role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-600">{error}</p>
  else if (orders === null) body = <p className={box}>Đang tải…</p>
  else if (orders.length === 0) {
    body = (
      <section className={box}>
        <p>Bạn chưa chốt đơn hàng nào.</p>
        <Link to="/" className="mt-4 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 font-semibold text-white">Tiếp tục mua sắm</Link>
      </section>
    )
  } else body = orders.map((o) => <OrderDetailCard key={o.order_id} order={o} />)

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> › <span className="text-gray-800">Đơn hàng của tôi</span>
      </nav>
      <h1 className="text-lg font-bold text-gray-800">Đơn hàng đã chốt{orders && orders.length > 0 ? ` (${orders.length})` : ''}</h1>
      {body}
    </SiteLayout>
  )
}
