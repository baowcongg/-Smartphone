/** POST /api/newsletter; resolves to the welcome voucher code. Throws Error with a displayable message. */
export async function subscribeNewsletter(email: string): Promise<string> {
  let res: Response
  try {
    res = await fetch('/api/newsletter', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    })
  } catch {
    throw new Error('Không kết nối được máy chủ, vui lòng thử lại.')
  }
  const body = (await res.json().catch(() => null)) as { voucher_code?: string; detail?: unknown } | null
  if (res.status === 422) throw new Error('Email không hợp lệ.')
  if (!res.ok || !body?.voucher_code) {
    throw new Error(typeof body?.detail === 'string' ? body.detail : 'Không đăng ký được, vui lòng thử lại.')
  }
  return body.voucher_code
}
