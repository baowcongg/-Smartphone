import { useEffect, useState, type FormEvent } from 'react'
import SiteLayout from '../components/site-layout'
import { fetchLoginOverview, type LoginEvent, type LoginOverview } from '../services/admin-api'

/** SQLite stores UTC as "YYYY-MM-DD HH:MM:SS"; show it in local time. */
const formatDate = (utc: string) => new Date(`${utc.replace(' ', 'T')}Z`).toLocaleString('vi-VN')

const KIND: Record<LoginEvent['kind'], { label: string; tone: string }> = {
  login: { label: 'Đăng nhập', tone: 'bg-green-100 text-green-700' },
  login_failed: { label: 'Đăng nhập sai', tone: 'bg-red-100 text-red-700' },
  register: { label: 'Đăng ký', tone: 'bg-blue-100 text-blue-700' },
  logout: { label: 'Đăng xuất', tone: 'bg-gray-100 text-gray-600' },
}

const REFRESH_MS = 15000
const th = 'px-2 py-1.5 text-left font-semibold'
const td = 'px-2 py-1.5 align-top'

function Overview({ data }: { data: LoginOverview }) {
  return (
    <>
      <section className="rounded-xl bg-white p-4 shadow-sm">
        <h2 className="text-lg font-bold text-gray-800">
          Đang đăng nhập: <span className="text-[#0b5fd1]">{data.active_users}</span> tài khoản
        </h2>
        {data.active_sessions.length === 0 ? (
          <p className="mt-2 text-sm text-gray-500">Hiện không có ai đăng nhập.</p>
        ) : (
          <table className="mt-2 w-full text-sm">
            <thead><tr className="border-b text-gray-600"><th className={th}>Tên</th><th className={th}>Email</th><th className={th}>Đăng nhập lúc</th></tr></thead>
            <tbody>
              {data.active_sessions.map((s, i) => (
                <tr key={`${s.user_id}-${i}`} className="border-b border-gray-100">
                  <td className={td}>{s.name}</td><td className={td}>{s.email}</td><td className={td}>{formatDate(s.signed_in_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        <p className="mt-2 text-xs text-gray-500">Tính theo phiên còn hạn (30 ngày); một tài khoản đăng nhập trên nhiều thiết bị hiện nhiều dòng.</p>
      </section>
      <section className="overflow-x-auto rounded-xl bg-white p-4 shadow-sm">
        <h2 className="text-lg font-bold text-gray-800">Lịch sử đăng nhập ({data.recent_events.length} gần nhất)</h2>
        <table className="mt-2 w-full text-sm">
          <thead><tr className="border-b text-gray-600"><th className={th}>Thời gian</th><th className={th}>Sự kiện</th><th className={th}>Email</th><th className={th}>IP</th><th className={th}>Thiết bị</th></tr></thead>
          <tbody>
            {data.recent_events.map((e) => (
              <tr key={e.id} className="border-b border-gray-100">
                <td className={`${td} whitespace-nowrap`}>{formatDate(e.created_at)}</td>
                <td className={td}><span className={`rounded px-1.5 py-0.5 text-xs font-semibold ${KIND[e.kind].tone}`}>{KIND[e.kind].label}</span></td>
                <td className={td}>{e.email}</td>
                <td className={td}>{e.ip}</td>
                <td className={`${td} max-w-xs truncate`} title={e.user_agent}>{e.user_agent}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  )
}

function EyeIcon({ crossed }: { crossed: boolean }) {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z" />
      <circle cx="12" cy="12" r="3" />
      {crossed && <path d="M4 4l16 16" />}
    </svg>
  )
}

/** /quan-tri/dang-nhap: owner-only view of signed-in accounts and login history. The password stays in memory only. */
export default function AdminLoginsPage() {
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [unlocked, setUnlocked] = useState<string | null>(null)
  const [data, setData] = useState<LoginOverview | null>(null)
  const [error, setError] = useState('')

  // Once unlocked, refresh periodically so a new sign-in shows up without reloading the page.
  useEffect(() => {
    if (unlocked === null) return
    let stale = false
    const load = () => fetchLoginOverview(unlocked)
      .then((d) => { if (!stale) { setData(d); setError('') } })
      .catch((err: Error) => { if (!stale) { setError(err.message); setUnlocked(null); setData(null) } })
    void load()
    const timer = setInterval(() => void load(), REFRESH_MS)
    return () => { stale = true; clearInterval(timer) }
  }, [unlocked])

  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (password) setUnlocked(password)
  }

  return (
    <SiteLayout>
      <h1 className="text-lg font-bold text-gray-800">Quản trị · Đăng nhập</h1>
      {data ? (
        <Overview data={data} />
      ) : (
        <form onSubmit={submit} className="flex max-w-sm flex-col gap-3 rounded-xl bg-white p-4 shadow-sm">
          <label className="text-sm font-medium text-gray-700" htmlFor="admin-password">Mật khẩu quản trị</label>
          <div className="relative">
            <input
              id="admin-password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="current-password"
              autoCapitalize="none"
              spellCheck={false}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-lg border py-2 pl-3 pr-11 outline-none"
            />
            <button
              type="button"
              aria-label={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
              title={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
              onClick={() => setShowPassword((shown) => !shown)}
              className="absolute inset-y-0 right-0 flex w-11 items-center justify-center text-gray-500 hover:text-gray-800"
            >
              <EyeIcon crossed={showPassword} />
            </button>
          </div>
          {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
          <button type="submit" className="rounded-lg bg-[#0b5fd1] px-4 py-2 text-sm font-semibold text-white">Xem</button>
        </form>
      )}
    </SiteLayout>
  )
}
