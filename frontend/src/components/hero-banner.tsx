import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

type Slide = { title: string; to: string; sub?: string; cls?: string; image?: string }

const SLIDES: Slide[] = [
  // Image slides already contain their own text and button, so no overlay is drawn for them.
  { title: 'Điện thoại flagship - Thu cũ đổi mới, trợ giá đến 3 triệu', image: '/ads/anh3.png', to: '/khuyen-mai' },
  { title: 'Deal sốc mỗi ngày - Giảm đến 50%, số lượng có hạn', image: '/ads/deal.png', to: '/khuyen-mai' },
  { title: 'Back to School - Ưu đãi sinh viên, học sinh', image: '/ads/backtoschool.png', to: '/laptop' },
]

export default function HeroBanner() {
  const [i, setI] = useState(0)
  useEffect(() => {
    const t = setInterval(() => setI((p) => (p + 1) % SLIDES.length), 4500)
    return () => clearInterval(t)
  }, [])
  const s = SLIDES[i]
  return (
    <div className="relative min-w-0 flex-1 overflow-hidden rounded-xl shadow-sm">
      {s.image ? (
        <Link to={s.to} className="block aspect-[2/1]">
          <img src={s.image} alt={s.title} className="h-full w-full object-cover" />
        </Link>
      ) : (
        <div className={`flex aspect-[2/1] flex-col justify-center bg-gradient-to-r p-8 text-white ${s.cls}`}>
          <h2 className="text-3xl font-extrabold md:text-4xl">{s.title}</h2>
          <p className="mt-2 text-lg opacity-90">{s.sub}</p>
          <Link to={s.to} className="mt-4 w-fit rounded-full bg-white px-5 py-2 text-sm font-semibold text-gray-900">Xem ngay</Link>
        </div>
      )}
      <div className="absolute bottom-3 left-1/2 flex -translate-x-1/2 gap-2">
        {SLIDES.map((x, n) => (
          <button
            key={x.title}
            aria-label={x.title}
            onClick={() => setI(n)}
            className={`h-2 rounded-full transition-all ${n === i ? 'w-6 bg-white' : 'w-2 bg-white/50'}`}
          />
        ))}
      </div>
    </div>
  )
}
