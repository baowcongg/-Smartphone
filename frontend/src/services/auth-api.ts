export interface User {
  id: number
  email: string
  name: string
}

/** Message for a FastAPI error body: string detail as-is, pydantic's list mapped by field. */
function errorMessage(body: unknown): string {
  const detail = (body as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    const loc = (detail[0] as { loc?: unknown[] } | undefined)?.loc
    const field = loc?.[loc.length - 1]
    if (field === 'email') return 'Email không hợp lệ'
    if (field === 'password') return 'Mật khẩu cần từ 8 đến 128 ký tự'
    if (field === 'name') return 'Vui lòng nhập họ tên'
  }
  return 'Có lỗi xảy ra, vui lòng thử lại.'
}

/** Same-origin request: the browser attaches the HttpOnly session cookie by itself. */
async function call(path: string, method: 'GET' | 'POST', body?: object): Promise<Response> {
  try {
    return await fetch(`/api/auth/${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new Error('Không kết nối được máy chủ, vui lòng thử lại.')
  }
}

async function readUser(res: Response): Promise<User> {
  const body: unknown = await res.json().catch(() => null)
  if (!res.ok) throw new Error(errorMessage(body))
  return body as User
}

/** The signed-in user, or null when there is no valid session. */
export async function fetchMe(): Promise<User | null> {
  const res = await call('me', 'GET')
  return res.status === 401 ? null : readUser(res)
}

export const loginRequest = async (email: string, password: string) => readUser(await call('login', 'POST', { email, password }))

export const registerRequest = async (name: string, email: string, password: string) =>
  readUser(await call('register', 'POST', { name, email, password }))

export const logoutRequest = async () => {
  await call('logout', 'POST')
}
