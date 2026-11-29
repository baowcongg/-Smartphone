import CategoryLink from './category-link'

const LINKS = [
  ['🔥', 'Deal sốc'], ['🔍', 'Thu cũ đổi mới'], ['🎓', 'Ưu đãi sinh viên'],
] as const

export default function QuickLinks() {
  return (
    <div className="grid grid-cols-3 gap-2">
      {LINKS.map(([icon, label]) => (
        <CategoryLink key={label} label={label} className="flex items-center justify-center gap-2 rounded-xl bg-white p-3 text-sm font-medium text-gray-700 shadow-sm hover:text-[#0b5fd1]">
          <span className="text-xl">{icon}</span>{label}
        </CategoryLink>
      ))}
    </div>
  )
}
