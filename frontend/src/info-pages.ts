export interface InfoPageContent {
  slug: string
  title: string
  group: 'policy' | 'service'
  paragraphs: string[]
  link?: { to: string; label: string }
}

/** Footer pages at /ho-tro/<slug>. The text describes what the site really does; keep it in step with the features. */
export const INFO_PAGES: InfoPageContent[] = [
  {
    slug: 'mua-hang-va-thanh-toan', title: 'Mua hàng và thanh toán', group: 'policy',
    paragraphs: [
      'Đăng nhập, chọn sản phẩm và bấm thêm vào giỏ hàng. Ở giỏ hàng, bạn có thể đổi số lượng và nhập mã giảm giá.',
      'Ở trang thanh toán, điền họ tên, số điện thoại và địa chỉ nhận hàng rồi bấm đặt hàng. Hệ thống kiểm tra tồn kho và báo mã đơn ngay.',
      'Website chưa hỗ trợ thanh toán trực tuyến và không yêu cầu thông tin thẻ hay tài khoản ngân hàng.',
    ],
    link: { to: '/gio-hang', label: 'Xem giỏ hàng' },
  },
  {
    slug: 'tra-gop', title: 'Mua hàng trả góp', group: 'policy',
    paragraphs: ['Website hiện chưa hỗ trợ mua trả góp. Đơn hàng được tính theo toàn bộ giá trị sản phẩm sau khi trừ mã giảm giá.'],
  },
  {
    slug: 'giao-hang', title: 'Giao hàng', group: 'policy',
    paragraphs: [
      'Đơn hàng dùng địa chỉ và số điện thoại bạn nhập ở trang thanh toán, vì vậy hãy kiểm tra kỹ trước khi đặt. Yêu cầu riêng về giao hàng có thể ghi vào ô ghi chú.',
      'Tổng tiền hiển thị khi đặt hàng chưa bao gồm khoản phí giao hàng nào.',
      'Để xem lại đơn, nhập mã đơn và số điện thoại đã dùng khi đặt hàng.',
    ],
    link: { to: '/tra-cuu-don-hang', label: 'Tra cứu đơn hàng' },
  },
  {
    slug: 'doi-tra', title: 'Đổi trả', group: 'policy',
    paragraphs: [
      'Website chưa có chức năng tự gửi yêu cầu đổi trả. Vui lòng gọi tổng đài khiếu nại 1800 2063 (8:00 - 21:30) để được hướng dẫn.',
      'Khi gọi, hãy chuẩn bị mã đơn hàng, số điện thoại đặt hàng và mô tả tình trạng sản phẩm.',
    ],
    link: { to: '/tra-cuu-don-hang', label: 'Tìm mã đơn hàng' },
  },
  {
    slug: 'bao-hanh', title: 'Bảo hành', group: 'policy',
    paragraphs: [
      'Vui lòng gọi tổng đài bảo hành 1800 2064 (8:00 - 21:00) để được hướng dẫn theo từng sản phẩm.',
      'Khi gọi, hãy chuẩn bị mã đơn hàng, tên sản phẩm và mô tả lỗi gặp phải.',
    ],
  },
  {
    slug: 'xuat-hoa-don', title: 'Xuất hóa đơn', group: 'policy',
    paragraphs: ['Website chưa tự động xuất hóa đơn. Nếu cần hóa đơn, hãy ghi tên đơn vị, mã số thuế và địa chỉ vào ô ghi chú khi đặt hàng.'],
  },
  {
    slug: 'khach-hang-doanh-nghiep', title: 'Khách hàng doanh nghiệp (B2B)', group: 'service',
    paragraphs: [
      'Doanh nghiệp đặt hàng trực tiếp trên website như khách lẻ, số lượng tùy theo tồn kho của từng sản phẩm.',
      'Website hiện chưa có bảng giá riêng cho doanh nghiệp. Thông tin công ty có thể ghi vào ô ghi chú khi đặt hàng.',
    ],
  },
  {
    slug: 'uu-dai-thanh-toan', title: 'Ưu đãi thanh toán', group: 'service',
    paragraphs: [
      'Nhập mã giảm giá ở giỏ hàng hoặc trang thanh toán, mỗi đơn dùng một mã. Điều kiện của mã được kiểm tra ngay khi áp dụng.',
      'Đăng ký nhận tin ở cuối trang để nhận mã giảm 10%, tối đa 500.000đ.',
    ],
    link: { to: '/khuyen-mai', label: 'Xem sản phẩm khuyến mãi' },
  },
  {
    slug: 'quy-che-hoat-dong', title: 'Quy chế hoạt động', group: 'service',
    paragraphs: [
      'Đây là website mô phỏng cho mục đích học tập, không phải trang bán hàng chính thức của bất kỳ thương hiệu nào.',
      'Giá và tồn kho được lấy từ hệ thống tại thời điểm đặt hàng. Đơn vượt quá tồn kho sẽ không được ghi nhận.',
      'Câu trả lời của chatbot do AI tạo nên có thể sai. Hãy xem giá và tồn kho ở trang sản phẩm trước khi đặt.',
    ],
  },
  {
    slug: 'chinh-sach-bao-mat', title: 'Chính sách bảo mật', group: 'service',
    paragraphs: [
      'Tài khoản: website lưu họ tên, email và mật khẩu ở dạng băm, không lưu mật khẩu gốc.',
      'Lịch sử đăng nhập: website lưu email, địa chỉ IP, loại trình duyệt và thời gian đăng ký, đăng nhập, đăng xuất. Người quản trị xem được các thông tin này.',
      'Đơn hàng: website lưu họ tên, số điện thoại, địa chỉ và ghi chú bạn nhập khi đặt hàng.',
      'Chatbot: nội dung trò chuyện được lưu lại và gửi đến máy chủ AI để tạo câu trả lời. Vui lòng không gửi thông tin nhạy cảm qua khung chat.',
      'Nhận tin: website lưu email bạn đăng ký ở cuối trang.',
    ],
  },
  {
    slug: 'tuyen-dung', title: 'Tuyển dụng', group: 'service',
    paragraphs: ['Hiện chưa có vị trí nào đang tuyển.'],
  },
]
