import { useState } from 'react'

const PROVINCES = [
  'An Giang', 'Bà Rịa - Vũng Tàu', 'Bạc Liêu', 'Bắc Giang', 'Bắc Kạn', 'Bắc Ninh', 'Bến Tre', 'Bình Dương',
  'Bình Định', 'Bình Phước', 'Bình Thuận', 'Cà Mau', 'Cao Bằng', 'Cần Thơ', 'Đà Nẵng', 'Đắk Lắk', 'Đắk Nông',
  'Điện Biên', 'Đồng Nai', 'Đồng Tháp', 'Gia Lai', 'Hà Giang', 'Hà Nam', 'Hà Nội', 'Hà Tĩnh', 'Hải Dương',
  'Hải Phòng', 'Hậu Giang', 'Hòa Bình', 'Hồ Chí Minh', 'Hưng Yên', 'Khánh Hòa', 'Kiên Giang', 'Kon Tum',
  'Lai Châu', 'Lâm Đồng', 'Lạng Sơn', 'Lào Cai', 'Long An', 'Nam Định', 'Nghệ An', 'Ninh Bình', 'Ninh Thuận',
  'Phú Thọ', 'Phú Yên', 'Quảng Bình', 'Quảng Nam', 'Quảng Ngãi', 'Quảng Ninh', 'Quảng Trị', 'Sóc Trăng',
  'Sơn La', 'Tây Ninh', 'Thái Bình', 'Thái Nguyên', 'Thanh Hóa', 'Thừa Thiên Huế', 'Tiền Giang', 'Trà Vinh',
  'Tuyên Quang', 'Vĩnh Long', 'Vĩnh Phúc', 'Yên Bái',
]

const STORAGE_KEY = 'selected-province'
const DEFAULT_PROVINCE = 'Hồ Chí Minh'

function loadProvince(): string {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    return saved && PROVINCES.includes(saved) ? saved : DEFAULT_PROVINCE
  } catch {
    return DEFAULT_PROVINCE // storage unavailable (private mode)
  }
}

/** Province picker; the choice is remembered in localStorage. */
export default function ProvinceSelector() {
  const [province, setProvince] = useState(loadProvince)

  function onChange(value: string) {
    setProvince(value)
    try {
      localStorage.setItem(STORAGE_KEY, value)
    } catch {
      /* ignore: selection still works for this session */
    }
  }

  return (
    <label className="hidden items-center gap-1 rounded-lg bg-white/20 px-3 py-2 text-sm lg:flex">
      <span aria-hidden>📍</span>
      <select
        aria-label="Chọn tỉnh thành"
        value={province}
        onChange={(e) => onChange(e.target.value)}
        className="cursor-pointer bg-transparent outline-none [&>option]:text-gray-900"
      >
        {PROVINCES.map((p) => <option key={p} value={p}>{p}</option>)}
      </select>
    </label>
  )
}
