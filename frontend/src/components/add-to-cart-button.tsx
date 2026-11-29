import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../stores/auth-store'
import { addToCart } from '../stores/cart-store'
import { showToast } from '../stores/toast-store'
import type { Product } from '../types/product'

/** "Add to cart" that confirms with a toast; disabled for sold-out phones. Signed-out users are sent to login first. */
export default function AddToCartButton({ product, className = '' }: { product: Product; className?: string }) {
  const soldOut = product.stock <= 0
  const { user, ready } = useAuth()
  const navigate = useNavigate()
  const { pathname, search } = useLocation()
  const name = `${product.brand} ${product.model}`

  const handleClick = () => {
    if (!ready) return // session still loading
    if (!user) {
      showToast('Vui lòng đăng nhập để thêm vào giỏ hàng', name)
      navigate(`/dang-nhap?next=${encodeURIComponent(pathname + search)}`)
      return
    }
    if (addToCart(product)) showToast('Đã thêm vào giỏ hàng', name)
    else showToast('Đã đạt số lượng tồn kho tối đa', name) // sold-out is disabled, so false means the stock cap
  }

  return (
    <button
      type="button"
      disabled={soldOut}
      onClick={handleClick}
      className={`rounded-lg bg-[#0b5fd1] px-3 py-2 text-sm font-semibold text-white transition hover:bg-[#0a54ba] disabled:cursor-not-allowed disabled:bg-gray-300 ${className}`}
    >
      {soldOut ? 'Hết hàng' : '🛒 Thêm vào giỏ'}
    </button>
  )
}
