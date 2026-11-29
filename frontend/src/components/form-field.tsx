import type { ReactNode } from 'react'

/** Shared input styling for the checkout and account forms. */
export const inputClass = 'w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-[#0b5fd1]'

/** Label + control stacked; the wrapping <label> ties the text to the input for clicks and screen readers. */
export default function FormField({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="flex flex-col gap-1 text-sm">
      <span className="font-medium text-gray-700">{label}</span>
      {children}
    </label>
  )
}
