export interface ActiveSession {
  user_id: number
  name: string
  email: string
  signed_in_at: string
}

export interface LoginEvent {
  id: number
  user_id: number | null
  email: string
  kind: 'login' | 'login_failed' | 'register' | 'logout'
  ip: string
  user_agent: string
  created_at: string
}

export interface LoginOverview {
  active_users: number
  active_sessions: ActiveSession[]
  recent_events: LoginEvent[]
}

/** GET /api/admin/logins with the admin password (HTTP Basic). Throws Error with a displayable message. */
export async function fetchLoginOverview(password: string): Promise<LoginOverview> {
  let res: Response
  try {
    // btoa only takes Latin-1; encode first so a non-ASCII password does not throw.
    const token = btoa(String.fromCharCode(...new TextEncoder().encode(`admin:${password}`)))
    res = await fetch('/api/admin/logins?limit=200', { headers: { Authorization: `Basic ${token}` } })
  } catch {
    throw new Error('Không kết nối được máy chủ, vui lòng thử lại.')
  }
  if (res.status === 404) throw new Error('Khu quản trị chưa được bật (chưa đặt LEADS_ADMIN_PASSWORD trên máy chủ).')
  if (res.status === 401) throw new Error('Sai mật khẩu quản trị.')
  if (!res.ok) throw new Error('Không tải được dữ liệu đăng nhập.')
  return (await res.json()) as LoginOverview
}
