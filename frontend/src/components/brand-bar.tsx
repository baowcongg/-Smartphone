import CategoryLink from './category-link'

// Row of phone brand names in their logo colours (Simple Icons, realme from its brand palette); brands with a product section scroll to it.
const BRANDS = [
  ['iPhone', '#000000'], ['Samsung', '#1428a0'], ['OPPO', '#2d683d'], ['vivo', '#415fff'], ['realme', '#ffc915'], ['Xiaomi', '#ff6900'],
  ['Honor', '#000000'], ['Huawei', '#ff0000'], ['OnePlus', '#f5010c'], ['Nokia', '#005aff'], ['Tecno', '#0070f3'], ['Infinix', '#4d9a2a'],
] as const

export default function BrandBar() {
  return (
    <div className="flex items-center gap-2 overflow-x-auto rounded-xl bg-white p-3 shadow-sm">
      {BRANDS.map(([name, color]) => (
        <CategoryLink
          key={name}
          label={name}
          style={{ color }}
          className="min-w-[110px] flex-1 whitespace-nowrap rounded-lg border border-gray-200 bg-gray-50 px-4 py-2 text-center text-lg font-extrabold tracking-wide transition hover:-translate-y-0.5 hover:bg-white hover:shadow"
        >
          {name}
        </CategoryLink>
      ))}
    </div>
  )
}
