import { ChevronLeft, ChevronRight, Radio } from 'lucide-react'

export type ViewMode = 'live' | 'replay' | 'preview'

const modeLabels: Record<ViewMode, string> = {
  live: 'Ao vivo', replay: 'Reprodução', preview: 'Prévia t=0',
}

export function ModeBadge({ mode }: { mode: ViewMode }) {
  return <span className={`mode-badge ${mode}`} data-testid="view-mode">{modeLabels[mode]}</span>
}

type Props = {
  steps: number[]
  selected: number | null
  onSelect: (step: number | null) => void
  running: boolean
}

/** Navega apenas entre snapshots já publicados; null acompanha o mais recente. */
export function TimeNavigator({ steps, selected, onSelect, running }: Props) {
  if (steps.length === 0) return null
  const current = selected ?? steps.at(-1)!
  const index = Math.max(0, steps.indexOf(current))
  const go = (next: number) => onSelect(next >= steps.length - 1 && running ? null : steps[next])
  return <div className="time-navigator">
    <button type="button" className="icon-button" aria-label="Snapshot anterior" title="Snapshot anterior"
      disabled={index === 0} onClick={() => go(index - 1)}><ChevronLeft size={18} aria-hidden="true" /></button>
    <label className="history-slider">Passo {current} · {index + 1}/{steps.length} snapshots
      <input type="range" min="0" max={steps.length - 1} value={index}
        onChange={e => go(Number(e.target.value))} /></label>
    <button type="button" className="icon-button" aria-label="Próximo snapshot" title="Próximo snapshot"
      disabled={index >= steps.length - 1} onClick={() => go(index + 1)}><ChevronRight size={18} aria-hidden="true" /></button>
    {running && <button type="button" className="button secondary" data-testid="follow-live"
      disabled={selected === null} onClick={() => onSelect(null)}>
      <Radio size={16} aria-hidden="true" /> Acompanhar ao vivo</button>}
  </div>
}
