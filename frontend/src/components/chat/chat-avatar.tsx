/** Round shop logo used as the advisor's picture in the chat header and beside its messages. */
export default function ChatAvatar({ size = 'md', online = false }: { size?: 'sm' | 'md'; online?: boolean }) {
  const dimension = size === 'md' ? 'h-11 w-11' : 'h-8 w-8'
  return (
    <span className={`relative inline-block shrink-0 ${dimension}`}>
      <img src="/logo.png" alt="" className={`${dimension} rounded-full bg-white object-cover ring-2 ring-white/80`} />
      {online && <span className="absolute bottom-0 right-0 h-3 w-3 rounded-full border-2 border-white bg-green-400" />}
    </span>
  )
}
