import type { ReactNode } from 'react'
import SiteFooter from './site-footer'
import SiteHeader from './site-header'

/** Page chrome shared by every route: backdrop, sticky header, content column, footer. */
export default function SiteLayout({ children }: { children: ReactNode }) {
  return (
    <div className="page-backdrop flex min-h-screen flex-col bg-[#f4f4f4] font-sans text-gray-900">
      <SiteHeader />
      {/* flex-1 keeps the footer at the bottom on short pages. */}
      <main className="mx-auto flex w-full max-w-[1200px] flex-1 flex-col gap-4 px-3 py-4">{children}</main>
      <SiteFooter />
    </div>
  )
}
