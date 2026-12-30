import { useState, type FormEvent } from 'react'
import { subscribeNewsletter } from '../services/newsletter-api'

/** Footer sign-up: saves the email and shows the welcome voucher on screen (no mail is sent). */
export default function NewsletterForm() {
  const [email, setEmail] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [voucher, setVoucher] = useState('')

  async function submit(e: FormEvent) {
    e.preventDefault()
    if (!email.trim()) return setError('Vui lòng nhập email.')
    setBusy(true)
    setError('')
    try {
      setVoucher(await subscribeNewsletter(email))
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setBusy(false)
    }
  }

  if (voucher) {
    return (
      <p role="status" className="rounded-lg bg-green-50 px-3 py-2 text-green-700">
        Đăng ký thành công! Nhập mã <b>{voucher}</b> ở giỏ hàng để giảm 10% (tối đa 500.000đ).
      </p>
    )
  }
  return (
    <form onSubmit={submit} noValidate>
      <div className="flex gap-2">
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Email của bạn"
          aria-label="Email nhận tin"
          autoComplete="email"
          maxLength={254}
          className="min-w-0 flex-1 rounded-lg border px-3 py-2 outline-none"
        />
        <button type="submit" disabled={busy} className="shrink-0 rounded-lg bg-[#0b5fd1] px-3 font-semibold text-white disabled:opacity-60">
          {busy ? '…' : 'Đăng ký'}
        </button>
      </div>
      {error && <p role="alert" className="mt-1 text-xs text-red-600">{error}</p>}
    </form>
  )
}
