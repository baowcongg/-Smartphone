import { createSearchParams, useNavigate, useSearchParams } from 'react-router-dom'

const MAX_QUERY_LENGTH = 80 // matches the API's limit on q

/** Header search box: submits to /tim-kiem?q=…; shows the current query when already on the results page. */
export default function HeaderSearchForm() {
  const navigate = useNavigate()
  const current = useSearchParams()[0].get('q') ?? ''

  return (
    <form
      // key re-seeds the uncontrolled input when the query changes via back/forward.
      key={current}
      className="flex min-w-0 flex-1 items-center rounded-lg bg-white"
      onSubmit={(e) => {
        e.preventDefault()
        const q = String(new FormData(e.currentTarget).get('q') ?? '').trim().slice(0, MAX_QUERY_LENGTH)
        if (q) navigate({ pathname: '/tim-kiem', search: createSearchParams({ q }).toString() })
      }}
    >
      <input
        name="q"
        defaultValue={current}
        maxLength={MAX_QUERY_LENGTH}
        aria-label="Tìm kiếm"
        placeholder="Bạn muốn mua gì hôm nay?"
        className="min-w-0 flex-1 bg-transparent px-3 py-2 text-sm text-gray-800 outline-none"
      />
      <button type="submit" className="px-3 text-gray-500" aria-label="Tìm">🔍</button>
    </form>
  )
}
