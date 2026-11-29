import { Link } from 'react-router-dom'
import SiteLayout from '../components/site-layout'
import VoucherInput from '../components/voucher-input'
import { specLabel } from '../format-spec'
import { formatVnd } from '../format-vnd'
import { clearCart, removeFromCart, setQuantity, useCart, type CartItem } from '../stores/cart-store'
import { useVoucher } from '../stores/voucher-store'


function CartRow({ item }: { item: CartItem }) {
  const name = `${item.brand} ${item.model} ${specLabel(item.ram_gb, item.rom_gb)}`.trim()
  const stepper = 'h-8 w-8 rounded border border-gray-300 text-lg leading-none disabled:cursor-not-allowed disabled:opacity-40'
  return (
    <li className="flex gap-3 py-3">
      <Link to={`/san-pham/${item.id}`} className="shrink-0">
        <img src={item.image_url} alt={item.model} className="h-20 w-20 object-contain" />
      </Link>
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <Link to={`/san-pham/${item.id}`} className="text-sm font-semibold hover:text-[#0b5fd1]">{name}</Link>
        <span className="text-xs text-gray-500">Màu {item.color}</span>
        <span className="text-sm font-bold">{formatVnd(item.retail_price)}</span>
        <div className="mt-1 flex items-center gap-2">
          <button className={stepper} aria-label="Giảm số lượng" disabled={item.quantity <= 1} onClick={() => setQuantity(item.id, item.quantity - 1)}>−</button>
          <span className="w-8 text-center text-sm" aria-label="Số lượng">{item.quantity}</span>
          <button className={stepper} aria-label="Tăng số lượng" disabled={item.quantity >= item.stock} onClick={() => setQuantity(item.id, item.quantity + 1)}>+</button>
          {item.quantity >= item.stock && <span className="text-xs text-gray-500">Đã đạt tồn kho ({item.stock})</span>}
        </div>
      </div>
      <div className="flex flex-col items-end justify-between">
        <button className="text-xs text-gray-500 hover:text-red-600" onClick={() => removeFromCart(item.id)}>Xóa</button>
        <span className="text-sm font-bold text-[#0b5fd1]">{formatVnd(item.retail_price * item.quantity)}</span>
      </div>
    </li>
  )
}

/** Cart at /gio-hang; persisted in localStorage by cart-store. */
export default function CartPage() {
  const { items, count, total } = useCart()
  const voucherState = useVoucher(items.map((i) => ({ product_id: i.id, quantity: i.quantity })))
  const { voucher } = voucherState

  return (
    <SiteLayout>
      <nav aria-label="Đường dẫn" className="text-sm text-gray-500">
        <Link to="/" className="hover:text-[#0b5fd1]">Trang chủ</Link> › <span className="text-gray-800">Giỏ hàng</span>
      </nav>
      {items.length === 0 ? (
        <section className="rounded-xl bg-white p-8 text-center shadow-sm">
          <p className="text-sm text-gray-600">Giỏ hàng của bạn đang trống.</p>
          <Link to="/" className="mt-4 inline-block rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white">Tiếp tục mua sắm</Link>
        </section>
      ) : (
        <section className="rounded-xl bg-white p-4 shadow-sm">
          <h1 className="mb-1 text-lg font-bold text-gray-800">Giỏ hàng ({count} sản phẩm)</h1>
          <ul className="divide-y divide-gray-100">
            {items.map((i) => <CartRow key={i.id} item={i} />)}
          </ul>
          <div className="border-t border-gray-200 pb-1">
            <VoucherInput {...voucherState} />
            {voucher && (
              <p className="mt-2 flex justify-between text-sm text-green-700">
                <span>Giảm giá ({voucher.code})</span><span>-{formatVnd(voucher.discount)}</span>
              </p>
            )}
          </div>
          <div className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-gray-200 pt-3">
            <button className="text-sm text-gray-500 hover:text-red-600" onClick={clearCart}>Xóa giỏ hàng</button>
            <div className="flex items-center gap-4">
              <p className="text-sm">Tổng cộng: <span className="text-xl font-bold text-[#0b5fd1]">{formatVnd(total - (voucher?.discount ?? 0))}</span></p>
              <Link to="/thanh-toan" className="rounded-lg bg-[#0b5fd1] px-6 py-2.5 font-semibold text-white transition hover:bg-[#0a54ba]">Thanh toán</Link>
            </div>
          </div>
        </section>
      )}
    </SiteLayout>
  )
}
