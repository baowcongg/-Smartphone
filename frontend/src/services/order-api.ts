export interface OrderRequest {
  customer_name: string
  phone: string
  address: string
  note?: string
  items: { product_id: number; quantity: number }[]
  voucher_code?: string
}

export interface OrderConfirmation {
  order_id: number
  total: number
  item_count: number
  discount: number
}

export interface VoucherCheck {
  code: string
  subtotal: number
  discount: number
  total: number
}

/** POST /api/vouchers/check: previews the discount for the cart. Throws Error with a displayable message. */
export async function checkVoucher(code: string, items: OrderRequest['items']): Promise<VoucherCheck> {
  let res: Response
  try {
    res = await fetch('/api/vouchers/check', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, items }),
    })
  } catch {
    throw new Error('Không kết nối được máy chủ, vui lòng thử lại.')
  }
  const body: unknown = await res.json().catch(() => null)
  if (!res.ok) {
    const detail = (body as { detail?: unknown } | null)?.detail
    throw new Error(typeof detail === 'string' ? detail : 'Mã giảm giá không hợp lệ.')
  }
  return body as VoucherCheck
}

/** Pulls a customer-readable message out of a FastAPI error body (string detail, or pydantic's list). */
function errorMessage(body: unknown): string {
  const detail = (body as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    const first = (detail[0] as { msg?: string; loc?: unknown[] } | undefined)
    const field = first?.loc?.[first.loc.length - 1]
    if (field === 'phone') return 'Số điện thoại không hợp lệ'
    if (field === 'address') return 'Địa chỉ quá ngắn'
    if (field === 'customer_name') return 'Vui lòng nhập họ tên'
  }
  return 'Không đặt được hàng, vui lòng kiểm tra lại thông tin.'
}

/** POST /api/orders. Throws Error with a displayable message on any failure. */
export async function placeOrder(order: OrderRequest): Promise<OrderConfirmation> {
  let res: Response
  try {
    res = await fetch('/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(order),
    })
  } catch {
    throw new Error('Không kết nối được máy chủ, vui lòng thử lại.')
  }
  const body: unknown = await res.json().catch(() => null)
  if (!res.ok) throw new Error(errorMessage(body))
  return body as OrderConfirmation
}

export interface OrderDetail {
  order_id: number
  customer_name: string
  address: string
  note: string | null
  total: number
  created_at: string
  items: { product_id: number; product_name: string; unit_price: number; quantity: number }[]
  voucher_code: string | null
  discount: number
}

/** GET /api/orders/mine: the signed-in account's orders, newest first. */
export async function listMyOrders(): Promise<OrderDetail[]> {
  let res: Response
  try {
    res = await fetch('/api/orders/mine')
  } catch {
    throw new Error('Không kết nối được máy chủ, vui lòng thử lại.')
  }
  const body: unknown = await res.json().catch(() => null)
  if (!res.ok) {
    const detail = (body as { detail?: unknown } | null)?.detail
    throw new Error(typeof detail === 'string' ? detail : 'Không tải được danh sách đơn hàng.')
  }
  return body as OrderDetail[]
}

/** GET /api/orders/lookup. Throws Error with a displayable message (404 when id and phone do not match). */
export async function lookupOrder(orderId: number, phone: string): Promise<OrderDetail> {
  let res: Response
  try {
    res = await fetch(`/api/orders/lookup?${new URLSearchParams({ order_id: String(orderId), phone })}`)
  } catch {
    throw new Error('Không kết nối được máy chủ, vui lòng thử lại.')
  }
  const body: unknown = await res.json().catch(() => null)
  if (!res.ok) {
    const detail = (body as { detail?: unknown } | null)?.detail
    throw new Error(typeof detail === 'string' ? detail : 'Mã đơn hoặc số điện thoại không hợp lệ.')
  }
  return body as OrderDetail
}
