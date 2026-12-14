import { Fragment, type ReactNode } from 'react'

/** "**bold**" runs become <strong>; everything else stays plain text (React escapes it, so no HTML injection). */
function inline(text: string): ReactNode[] {
  return text.split(/(\*\*[^*]+\*\*)/g).map((part, i) =>
    part.startsWith('**') && part.endsWith('**') && part.length > 4 ? <strong key={i}>{part.slice(2, -2)}</strong> : part,
  )
}

/** Renders the small Markdown subset LLM replies use: **bold**, "- "/"* " bullets and "#" headings (shown bold).
 *  Anything else, tables included, is shown as written. */
export default function ChatRichText({ text }: { text: string }) {
  return text.split('\n').map((line, i, lines) => {
    const heading = line.match(/^\s*#{1,6}\s+(.*)$/)
    const bullet = line.match(/^(\s*)[*-]\s+(.*)$/)
    let content: ReactNode
    if (heading) content = <strong>{inline(heading[1])}</strong>
    else if (bullet) content = <>{bullet[1]}• {inline(bullet[2])}</>
    else content = inline(line)
    return (
      <Fragment key={i}>
        {content}
        {i < lines.length - 1 && '\n'}
      </Fragment>
    )
  })
}
