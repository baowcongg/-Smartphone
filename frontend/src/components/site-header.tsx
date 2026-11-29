import { Link } from 'react-router-dom'
import { logout, useAuth } from '../stores/auth-store'
import { useCart } from '../stores/cart-store'
import CategoryLink from './category-link'
import CategoryMenu from './category-menu'
import HeaderSearchForm from './header-search-form'
import NavPhoneMenuItem from './nav-phone-menu-item'
import ProvinceSelector from './province-selector'
import SiteLogo from './site-logo'
import { PHONE_CATEGORY_LABEL } from '../categories'

const NAV = [
  PHONE_CATEGORY_LABEL, 'Tablet', 'Laptop', 'Âm thanh', 'Phụ kiện',
  'Thu cũ đổi mới', 'Hàng cũ', 'Khuyến mãi', 'Tin công nghệ',
]

export default function SiteHeader() {
  const { count } = useCart()
  const { user, ready } = useAuth()
  return (
    <header className="sticky top-0 z-40 bg-[#0b5fd1] text-white">
      <div className="mx-auto flex max-w-[1200px] items-center gap-3 px-3 py-2">
        <SiteLogo />
        <CategoryMenu />
        <ProvinceSelector />
        <HeaderSearchForm />
        <a className="hidden text-xs leading-tight lg:block" href="#">Cửa hàng<br />gần bạn</a>
        <Link to="/tra-cuu-don-hang" className="hidden text-xs leading-tight lg:block">Tra cứu<br />đơn hàng</Link>
        <Link to="/gio-hang" className="relative rounded-lg bg-white/20 px-3 py-2 text-sm">
          🛒 <span className="hidden sm:inline">Giỏ hàng</span>
          {count > 0 && (
            <span aria-label={`${count} sản phẩm trong giỏ`} className="absolute -right-1.5 -top-1.5 min-w-5 rounded-full bg-red-500 px-1 text-center text-xs font-bold leading-5">
              {count}
            </span>
          )}
        </Link>
        {user ? (
          <div className="flex items-center gap-2">
            <Link to="/don-hang-cua-toi" className="rounded-lg bg-white/20 px-3 py-2 text-sm">📦 <span className="hidden sm:inline">Đơn của tôi</span></Link>
            <span className="hidden max-w-32 truncate text-sm sm:inline" title={user.email}>👤 {user.name}</span>
            <button onClick={logout} className="rounded-lg bg-white/20 px-3 py-2 text-sm">Đăng xuất</button>
          </div>
        ) : (
          // Hidden (not removed) until the session check finishes, so the header does not shift or flash "Đăng nhập".
          <Link to="/dang-nhap" className={`rounded-lg bg-white/20 px-3 py-2 text-sm ${ready ? '' : 'invisible'}`}>
            👤 <span className="hidden sm:inline">Đăng nhập</span>
          </Link>
        )}
      </div>
      <nav className="hidden border-t border-white/20 md:block">
        <ul className="mx-auto flex max-w-[1200px] flex-wrap gap-1 px-3 text-sm">
          {NAV.map((n) => n === PHONE_CATEGORY_LABEL ? (
            <NavPhoneMenuItem key={n} label={n} />
          ) : (
            <li key={n}>
              <CategoryLink label={n} className="block whitespace-nowrap px-3 py-2 hover:bg-white/15">{n}</CategoryLink>
            </li>
          ))}
        </ul>
      </nav>
    </header>
  )
}
