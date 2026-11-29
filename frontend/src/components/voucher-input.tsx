import { useState } from 'react'
import type { VoucherState } from '../stores/voucher-store'
import { inputClass } from './form-field'

/** Voucher code box; state comes from useVoucher so cart and checkout share the same applied code. */
export default function VoucherInput({ voucher, error, busy, apply, remove }: VoucherState) {
  const [code, setCode] = useState('')
  const [localError, setLocalError] = useState('')

  const submit = () => {
    if (!code.trim()) return setLocalError('Vui lòng nhập mã giảm giá')
    setLocalError('')
    apply(code)
    setCode('')
  }

  if (voucher) {
    return (
      <div className="mt-3 flex items-center justify-between rounded-lg bg-green-50 px-3 py-2 text-sm text-green-700">
        <span>Đã áp dụng mã <b>{voucher.code}</b></span>
        <button type="button" className="text-xs text-gray-500 hover:text-red-600" onClick={remove}>Bỏ mã</button>
      </div>
    )
  }
  const message = localError || error
  return (
    <div className="mt-3">
      <div className="flex gap-2">
        <input
          value={code}
          onChange={(e) => setCode(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); submit() } }}
          placeholder="Mã giảm giá"
          maxLength={40}
          aria-label="Mã giảm giá"
          className={`${inputClass} min-w-0 flex-1 uppercase`}
        />
        <button type="button" disabled={busy} onClick={submit} className="rounded-lg bg-gray-800 px-3 text-sm font-semibold text-white disabled:opacity-60">
          {busy ? '…' : 'Áp dụng'}
        </button>
      </div>
      {message && <p role="alert" className="mt-1 text-xs text-red-600">{message}</p>}
    </div>
  )
}
