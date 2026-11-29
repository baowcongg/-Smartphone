/** Suggested first questions, shown until the customer has asked something. */
const QUESTIONS = ['iPhone 15', 'Galaxy S24 Ultra', 'Redmi Note 13', 'MacBook Air M2']

export default function ChatQuickQuestions({ onAsk }: { onAsk: (text: string) => void }) {
  return (
    <div className="flex flex-wrap gap-2 pl-10">
      {QUESTIONS.map((q) => (
        <button
          key={q}
          type="button"
          onClick={() => onAsk(q)}
          className="rounded-full border border-[#0b5fd1]/30 bg-white px-3 py-1 text-xs font-medium text-[#0b5fd1] shadow-sm transition hover:bg-[#0b5fd1] hover:text-white"
        >
          {q}
        </button>
      ))}
    </div>
  )
}
