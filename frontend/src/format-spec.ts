/** "8GB/256GB" for phones, tablets and laptops; empty for audio and accessories, which store 0 for both. */
export function specLabel(ramGb: number, romGb: number): string {
  if (!ramGb && !romGb) return ''
  return `${ramGb}GB/${romGb >= 1024 ? `${romGb / 1024}TB` : `${romGb}GB`}`
}
