import { CATEGORIES, PHONE_CATEGORY_LABEL } from '../categories'
import CategoryLink from './category-link'
import PhoneMenuItem from './phone-menu-item'

export default function CategorySidebar() {
  return (
    // relative: the phone-models panel opens against this box, to its right.
    <aside className="relative z-20 hidden w-[220px] shrink-0 self-start rounded-xl bg-white p-1 shadow-sm lg:block">
      <ul>
        {CATEGORIES.map(([icon, label]) =>
          label === PHONE_CATEGORY_LABEL ? (
            <PhoneMenuItem key={label} icon={icon} label={label} />
          ) : (
            <li key={label}>
              <CategoryLink label={label} className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-gray-700 hover:bg-gray-100 hover:text-[#0b5fd1]">
                <span className="w-5 text-center">{icon}</span>
                <span className="flex-1">{label}</span>
                <span className="text-gray-400">›</span>
              </CategoryLink>
            </li>
          ),
        )}
      </ul>
    </aside>
  )
}
