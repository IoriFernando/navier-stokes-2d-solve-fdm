import type { LucideIcon } from 'lucide-react'

type Props = {
  icon: LucideIcon
  title: string
  description: string
  compact?: boolean
}

export function EmptyState({ icon: Icon, title, description, compact = false }: Props) {
  return <div className={`empty-state${compact ? ' compact' : ''}`}>
    <span className="empty-icon"><Icon size={26} strokeWidth={1.5} aria-hidden="true" /></span>
    <strong>{title}</strong>
    <p>{description}</p>
  </div>
}
