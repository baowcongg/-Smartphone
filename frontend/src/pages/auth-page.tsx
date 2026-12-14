import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom'
import FormField, { inputClass } from '../components/form-field'
import SiteLayout from '../components/site-layout'
import { login, register, useAuth } from '../stores/auth-store'

const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/

/** Only same-origin paths are valid redirect targets. A prefix check is not enough: browsers read "/\evil.com" as
 *  //evil.com, and react-router then throws during render, blanking the page. Let the URL parser decide instead. */
function safeNext(raw: string | null): string {
  if (!raw || !raw.startsWith('/')) return '/'
  try {
    const url = new URL(raw, window.location.origin)
    return url.origin === window.location.origin ? url.pathname + url.search + url.hash : '/'
  } catch {
    return '/'
  }
}

/** /dang-nhap and /dang-ky share one form; `?next=/path` returns the user where they came from. */
export default function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const isRegister = mode === 'register'
  const navigate = useNavigate()
  const params = useSearchParams()[0]
  const next = safeNext(params.get('next'))
  const { user } = useAuth()
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (user) return <Navigate to={next} replace />

  const submit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const text = (k: string) => String(form.get(k) ?? '')
    const name = text('name').trim()
    const email = text('email').trim()
    const password = text('password')
    if (isRegister && !name) return setError('Vui lòng nhập họ tên')
    if (!EMAIL.test(email)) return setError('Email không hợp lệ')
    if (isRegister && (password.length < 8 || password.length > 128)) return setError('Mật khẩu cần từ 8 đến 128 ký tự')
    if (isRegister && password !== text('confirm')) return setError('Mật khẩu nhập lại không khớp')
    if (!isRegister && !password) return setError('Vui lòng nhập mật khẩu')

    setSubmitting(true)
    setError('')
    try {
      if (isRegister) await register(name, email, password)
      else await login(email, password)
      navigate(next, { replace: true })
    } catch (err) {
      setError((err as Error).message)
      setSubmitting(false)
    }
  }

  const otherPath = `${isRegister ? '/dang-nhap' : '/dang-ky'}${next === '/' ? '' : `?next=${encodeURIComponent(next)}`}`

  return (
    <SiteLayout>
      <section className="mx-auto w-full max-w-md rounded-xl bg-white p-6 shadow-sm">
        <h1 className="mb-4 text-xl font-bold text-gray-800">{isRegister ? 'Tạo tài khoản' : 'Đăng nhập'}</h1>
        <form onSubmit={submit} noValidate className="flex flex-col gap-3">
          {isRegister && <FormField label="Họ và tên"><input name="name" maxLength={100} autoComplete="name" className={inputClass} /></FormField>}
          <FormField label="Email"><input name="email" type="email" maxLength={254} autoComplete="email" className={inputClass} /></FormField>
          <FormField label="Mật khẩu">
            <input name="password" type="password" maxLength={128} autoComplete={isRegister ? 'new-password' : 'current-password'} className={inputClass} />
          </FormField>
          {isRegister && (
            <FormField label="Nhập lại mật khẩu">
              <input name="confirm" type="password" maxLength={128} autoComplete="new-password" className={inputClass} />
            </FormField>
          )}
          {isRegister && <p className="-mt-1 text-xs text-gray-500">Mật khẩu tối thiểu 8 ký tự.</p>}
          {error && <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={submitting}
            className="rounded-lg bg-[#0b5fd1] px-4 py-3 font-semibold text-white transition hover:bg-[#0a54ba] disabled:cursor-wait disabled:opacity-60"
          >
            {submitting ? 'Đang xử lý…' : isRegister ? 'Đăng ký' : 'Đăng nhập'}
          </button>
        </form>
        <p className="mt-4 text-center text-sm text-gray-600">
          {isRegister ? 'Đã có tài khoản?' : 'Chưa có tài khoản?'}{' '}
          <Link to={otherPath} className="font-semibold text-[#0b5fd1]">{isRegister ? 'Đăng nhập' : 'Đăng ký ngay'}</Link>
        </p>
      </section>
    </SiteLayout>
  )
}
