/** Element ids of the homepage product sections; category links scroll to them. */
export const ANCHOR = {
  deal: 'deal',
  apple: 'apple',
  samsung: 'samsung',
  oppo: 'oppo',
} as const

/** Label -> homepage section id, for labels with a section but no page of their own (see category-pages.ts). */
export const CATEGORY_ANCHORS: Record<string, string> = {
  'Điện thoại': ANCHOR.apple,
  'Deal sốc': ANCHOR.deal,
  iPhone: ANCHOR.apple,
  Samsung: ANCHOR.samsung,
  OPPO: ANCHOR.oppo,
}
