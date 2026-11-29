import { Link } from 'react-router-dom'
import { dismissToast, useToast } from '../stores/toast-store'

/** Renders the current toast under the sticky header; mounted once in App. */
export default function ToastHost() {
  const toast = useToast()
  return (
    // aria-live region stays mounted so screen readers announce the text when it appears.
    <div role="status" aria-live="polite" className="pointer-events-none fixed right-4 top-24 z-[60] w-72 max-w-[calc(100vw-2rem)]">
      {toast && (
        <div key={toast.id} className="pointer-events-auto flex items-start gap-3 rounded-xl bg-white p-3 shadow-xl ring-1 ring-black/10">
          <span aria-hidden className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-green-500 text-sm text-white">✓</span>
          <div className="min-w-0 flex-1 text-sm">
            <p className="font-semibold text-gray-900">{toast.message}</p>
            {toast.detail && <p className="truncate text-xs text-gray-500">{toast.detail}</p>}
            <Link to="/gio-hang" onClick={dismissToast} className="mt-1 inline-block text-xs font-semibold text-[#0b5fd1]">Xem giỏ hàng</Link>
          </div>
          <button onClick={dismissToast} aria-label="Đóng thông báo" className="text-lg leading-none text-gray-400 hover:text-gray-700">×</button>
        </div>
      )}
    </div>
  )
}
