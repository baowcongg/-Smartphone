import type { CSSProperties, ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { pathForLabel } from '../category-pages'
import { CATEGORY_ANCHORS } from '../section-anchors'

interface Props {
  label: string
  className?: string
  style?: CSSProperties
  children: ReactNode
}

/**
 * Category pages open their own route; labels backed by a homepage section jump to it;
 * anything else has no content yet and renders as plain, non-clickable text.
 */
export default function CategoryLink({ label, className, style, children }: Props) {
  const path = pathForLabel(label)
  if (path) return <Link to={path} className={className} style={style}>{children}</Link>

  const anchor = CATEGORY_ANCHORS[label]
  if (anchor) return <Link to={{ pathname: '/', hash: `#${anchor}` }} className={className} style={style}>{children}</Link>

  return <span className={`${className ?? ''} cursor-default`} style={style}>{children}</span>
}
