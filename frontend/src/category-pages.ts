/** Categories that open their own page at /<slug>. `labels` are every menu label that links to the page. */
export const CATEGORY_PAGES = [
  { slug: 'tablet', title: 'Tablet', labels: ['Tablet'], category: 'tablet' },
  { slug: 'laptop', title: 'Laptop', labels: ['Laptop'], category: 'laptop' },
  { slug: 'am-thanh-mic-thu-am', title: 'Âm thanh, Mic thu âm', labels: ['Âm thanh, Mic thu âm', 'Âm thanh'], category: 'audio' },
  { slug: 'phu-kien', title: 'Phụ kiện', labels: ['Phụ kiện'], category: 'accessory' },
  { slug: 'thu-cu-doi-moi', title: 'Thu cũ đổi mới', labels: ['Thu cũ đổi mới'] },
  { slug: 'hang-cu', title: 'Hàng cũ', labels: ['Hàng cũ'], condition: 'used' },
  { slug: 'khuyen-mai', title: 'Khuyến mãi', labels: ['Khuyến mãi'] },
  { slug: 'tin-cong-nghe', title: 'Tin công nghệ', labels: ['Tin công nghệ'] },
] as const

export function pathForLabel(label: string): string | undefined {
  const page = CATEGORY_PAGES.find((p) => (p.labels as readonly string[]).includes(label))
  return page && `/${page.slug}`
}

export function pageBySlug(slug: string | undefined) {
  return CATEGORY_PAGES.find((p) => p.slug === slug)
}
