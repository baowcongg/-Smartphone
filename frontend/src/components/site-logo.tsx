import { Link } from 'react-router-dom'

/** Brand mark: round gold crown-phone emblem (public/logo.png) plus the "Điện Thoại" wordmark. */
export default function SiteLogo() {
  return (
    <Link to="/" aria-label="Điện Thoại" className="flex shrink-0 items-center gap-2.5">
      <img src="/logo.png" alt="" width="46" height="46" className="h-[46px] w-[46px] rounded-full shadow-md ring-1 ring-white/30" />
      <span className="text-[22px] leading-none tracking-tight">
        <span className="font-semibold">Điện</span> <span className="font-extrabold text-yellow-300">Thoại</span>
      </span>
    </Link>
  )
}
