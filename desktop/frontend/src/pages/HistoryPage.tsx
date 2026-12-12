import { useEffect, useState } from 'react'
import { VorticityPlot } from '../components/VorticityPlot'
import { ModeBadge } from '../components/TimeNavigator'
import { EmptyState } from '../components/EmptyState'
import { History } from 'lucide-react'
import { onBridgeReady, type Field, type HistoryFrame, type StoredRun } from '../services/bridge'

const labels: Record<StoredRun['status'], string> = {
  queued: 'Na fila', running: 'Em execução', completed: 'Concluída',
  failed: 'Falhou', cancelled: 'Cancelada',
}
const fieldLabels: Record<Field, string> = {
  omega: 'Vorticidade ω', u: 'Velocidade u', v: 'Velocidade v', p: 'Pressão p',
}

export function HistoryPage() {
  const [runs, setRuns] = useState<StoredRun[]>([])
  const [selected, setSelected] = useState<StoredRun | null>(null)
  const [step, setStep] = useState<number | null>(null)
  const [field, setField] = useState<Field>('omega')
  const [solver, setSolver] = useState<'python' | 'fortran' | 'difference'>('fortran')
  const [frame, setFrame] = useState<HistoryFrame | null>(null)
  const [playing, setPlaying] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const refresh = async () => {
    const items = await window.pywebview?.api.list_history()
    if (items) setRuns(items)
  }

  useEffect(() => {
    const load = () => void refresh().catch(reason => setError(String(reason)))
    return onBridgeReady(load)
  }, [])

  const open = async (id: string) => {
    setPlaying(false); setError(''); setMessage(''); setFrame(null)
    try {
      const run = await window.pywebview!.api.get_run(id)
      setSelected(run)
      setStep(run.status === 'completed' ? run.frames[0] ?? null : null)
      setField('omega'); setSolver('fortran')
    } catch (reason) { setError(String(reason)) }
  }

  useEffect(() => {
    if (!selected || step === null || selected.status !== 'completed') return
    let active = true
    setFrame(null)
    window.pywebview!.api.get_history_frame(selected.id, step, field)
      .then(next => { if (active) { setFrame(next); setError('') } })
      .catch(reason => { if (active) { setFrame(null); setError(String(reason)) } })
    return () => { active = false }
  }, [selected?.id, selected?.status, step, field])

  useEffect(() => {
    if (!playing || !selected || step === null) return
    const timer = window.setInterval(() => {
      const index = selected.frames.indexOf(step)
      if (index < 0 || index >= selected.frames.length - 1) setPlaying(false)
      else setStep(selected.frames[index + 1])
    }, 650)
    return () => window.clearInterval(timer)
  }, [playing, selected, step])

  const exportSelected = async () => {
    if (!selected) return
    setMessage(''); setError('')
    try {
      const result = await window.pywebview!.api.export_run(selected.id)
      setMessage(`Exportado: ${result.path} · ${result.files} arquivos originais`)
    } catch (reason) { setError(String(reason)) }
  }

  const deleteSelected = async () => {
    if (!selected || !window.confirm('Excluir esta execução e seus arquivos locais?')) return
    setError(''); setMessage('')
    try {
      await window.pywebview!.api.delete_run(selected.id, true)
      setSelected(null); setFrame(null); setPlaying(false)
      await refresh()
      setMessage('Execução local excluída.')
    } catch (reason) { setError(String(reason)) }
  }

  const index = selected && step !== null ? selected.frames.indexOf(step) : 0
  const current = frame?.type === 'single' ? frame.frame : frame?.comparison[solver]
  const shared = frame?.type === 'comparison' && solver !== 'difference' ? frame.comparison.scale : undefined
  return <div className="history-layout">
    <section className="section-card history-list">
      <div className="section-heading"><h2>Execuções locais</h2><button className="button secondary" onClick={() => void refresh()}>Atualizar</button></div>
      {runs.length ? <div className="history-items">{runs.map(run =>
        <button key={run.id} type="button" className={`history-item${selected?.id === run.id ? ' active' : ''}`}
          onClick={() => void open(run.id)}>
          <strong>{run.case === 'taylor_green' || run.case === 'Taylor–Green' ? 'Taylor–Green' : run.case}</strong>
          <span>{run.type === 'comparison' ? 'Python × Fortran' : 'Fortran'} · {run.config.n}×{run.config.n}</span>
          <span>{labels[run.status]} · {run.created_at ? new Date(run.created_at).toLocaleString('pt-BR') : 'Data indisponível'}</span>
        </button>)}</div> : <EmptyState icon={History} title="Histórico vazio"
          description="As execuções feitas neste aplicativo aparecerão aqui." compact />}
    </section>
    <section className="section-card history-detail">
      {selected ? <>
        <div className="section-heading"><h2>{selected.case === 'taylor_green' || selected.case === 'Taylor–Green' ? 'Taylor–Green' : selected.case}</h2><span>{labels[selected.status]}</span></div>
        <p className="history-meta">{selected.solvers.join(' × ')} · {selected.config.n}×{selected.config.n} · Re={selected.config.re} · Δt={selected.config.dt} · {selected.config.steps} passos</p>
        <p className="history-meta">Origem: execução local · ID {selected.id}</p>
        {selected.error && <p className="sim-error">{selected.error}</p>}
        <div className="sim-actions"><button className="button secondary" onClick={() => void exportSelected()} disabled={selected.status === 'running' || selected.status === 'queued'}>Exportar ZIP</button>
          <button className="button danger" onClick={() => void deleteSelected()} disabled={selected.status === 'running' || selected.status === 'queued'}>Excluir</button></div>
        {selected.status === 'completed' && selected.frames.length > 0 && <>
          <div className="history-controls">
            <label>Campo<select value={field} onChange={e => setField(e.target.value as Field)}>
              {Object.entries(fieldLabels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
            </select></label>
            {selected.type === 'comparison' && <label>Mostrar<select value={solver} onChange={e => setSolver(e.target.value as typeof solver)}>
              <option value="fortran">Fortran</option><option value="python">Python</option><option value="difference">Fortran − Python</option>
            </select></label>}
            <button className="button secondary" onClick={() => setPlaying(!playing)}>{playing ? 'Pausar' : 'Reproduzir'}</button>
            <label className="history-slider">Passo {step}<input type="range" min="0" max={selected.frames.length - 1}
              value={Math.max(0, index)} onChange={e => { setPlaying(false); setStep(selected.frames[Number(e.target.value)]) }} /></label>
          </div>
          <p className="history-meta"><ModeBadge mode="replay" /> Replay de snapshots concluídos · {selected.frames.length} instantes reais</p>
          {current && <><div className="history-chart"><VorticityPlot frame={current} zmin={shared?.min} zmax={shared?.max} /></div>
            <p className="history-meta">{fieldLabels[field]} · passo {current.step} · t={current.time.toPrecision(8)} (adimensional)</p></>}
          {frame?.type === 'comparison' && <p className="history-meta">Erro relativo: {frame.comparison.relative.toExponential(4)} · limite {frame.comparison.tolerance.toExponential(4)} · {frame.comparison.within_tolerance ? 'dentro do limite' : 'acima do limite'}</p>}
        </>}
      </> : <p className="sim-placeholder">Selecione uma execução para ver detalhes e replay.</p>}
      {message && <p className="history-message" role="status">{message}</p>}
      {error && <p className="sim-error" role="alert">{error}</p>}
    </section>
  </div>
}
