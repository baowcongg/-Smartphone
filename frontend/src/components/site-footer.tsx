const COLS: [string, string[]][] = [
  ['Tổng đài hỗ trợ', ['Bảo hành: 1800 2064 (8:00 - 21:00)', 'Khiếu nại: 1800 2063 (8:00 - 21:30)']],
  ['Thông tin và chính sách', ['Mua hàng và thanh toán', 'Mua hàng trả góp', 'Giao hàng', 'Đổi trả', 'Bảo hành', 'Xuất hóa đơn']],
  ['Dịch vụ khác', ['Khách hàng doanh nghiệp (B2B)', 'Ưu đãi thanh toán', 'Quy chế hoạt động', 'Chính sách bảo mật', 'Tuyển dụng']],
]

export default function SiteFooter() {
  return (
    <footer className="mt-6 border-t bg-white">
      <div className="mx-auto grid max-w-[1200px] gap-6 px-3 py-8 text-sm text-gray-600 md:grid-cols-4">
        {COLS.map(([h, items]) => (
          <div key={h}>
            <h4 className="mb-2 font-bold text-gray-800">{h}</h4>
            <ul className="space-y-1">
              {items.map((i) => <li key={i}><a href="#" className="hover:text-[#0b5fd1]">{i}</a></li>)}
            </ul>
          </div>
        ))}
        <div>
          <h4 className="mb-2 font-bold text-gray-800">Đăng ký nhận tin</h4>
          <p className="mb-2">Nhận voucher 10% cho khách hàng mới.</p>
          <input placeholder="Email của bạn" className="w-full rounded-lg border px-3 py-2 outline-none" />
        </div>
      </div>
      <p className="border-t py-3 text-center text-xs text-gray-400">Giao diện mô phỏng cho mục đích học tập - không phải trang chính thức.</p>
    </footer>
  )
}
