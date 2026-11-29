const vnd = new Intl.NumberFormat('vi-VN')

/** 12990000 -> "12.990.000đ" */
export const formatVnd = (n: number) => `${vnd.format(n)}đ`
