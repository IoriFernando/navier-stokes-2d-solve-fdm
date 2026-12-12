import { useEffect, useRef, useState } from 'react'
import { VorticityPlot } from '../components/VorticityPlot'
import { ModeBadge, TimeNavigator } from '../components/TimeNavigator'
import type { Config, Frame, RunStatus } from '../services/bridge'

const initial: Config = { n: 32, re: 10, dt: 0.01, steps: 100, stride: 5 }
const labels: Record<RunStatus['status'], string> = {
  queued: 'Na fila', running: 'Em execução', completed: 'Concluída',
  failed: 'Falhou', cancelled: 'Cancelada',
}

export function SimulationPage() {
  const [config, setConfig] = useState<Config>(initial)
  const [frame, setFrame] = useState<Frame | null>(null)
  const [runId, setRunId] = useState<string | null>(null)
  const [status, setStatus] = useState<RunStatus | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [selectedStep, setSelectedStep] = useState<number | null>(null)
  const [previewing, setPreviewing] = useState(false)
  const latestStep = useRef(-1)
  const following = useRef(true)
  following.current = selectedStep === null

  const preview = async () => {
    setError('')
    try {
      const next = await window.pywebview?.api.preview_initial(config)
      if (!next) throw new Error('Ponte local indisponível.')
      setFrame(next)
      setPreviewing(true)
    } catch (reason) { setError(String(reason)) }
  }

  const start = async () => {
    setError('')
    setBusy(true)
    latestStep.current = -1
    setSelectedStep(null)
    try {
      const result = await window.pywebview?.api.start_simulation(config)
      if (!result) throw new Error('Ponte local indisponível.')
      setRunId(result.id)
      setStatus(null)
    } catch (reason) { setError(String(reason)) }
    finally { setBusy(false) }
  }

  const cancel = async () => {
    if (!runId) return
    try { setStatus(await window.pywebview!.api.cancel_simulation(runId)) }
    catch (reason) { setError(String(reason)) }
  }

  useEffect(() => {
    if (!runId) return
    let active = true
    let timer: number | undefined
    const poll = async () => {
      try {
        const next = await window.pywebview!.api.get_run_status(runId)
        if (!active) return
        setStatus(next)
        const last = next.frames.at(-1)
        if (last !== undefined && last > latestStep.current && following.current) {
          const published = await window.pywebview!.api.get_frame(runId, last)
          if (active && following.current) { latestStep.current = last; setFrame(published); setPreviewing(false) }
        }
        if (next.status === 'failed') setError(next.error || 'Falha no solver Fortran.')
        if (next.status === 'running' || next.status === 'queued') timer = window.setTimeout(poll, 300)
      } catch (reason) { if (active) setError(String(reason)) }
    }
    void poll()
    return () => { active = false; window.clearTimeout(timer) }
  }, [runId])

  // Navegação temporal: lê um snapshot já publicado, sem interagir com o processo do solver.
  useEffect(() => {
    if (!runId || selectedStep === null) return
    let active = true
    window.pywebview!.api.get_frame(runId, selectedStep)
      .then(next => { if (active) { setFrame(next); setPreviewing(false) } })
      .catch(reason => { if (active) setError(String(reason)) })
    return () => { active = false }
  }, [runId, selectedStep])

  const selectStep = (step: number | null) => {
    if (step === null) latestStep.current = -1
    setSelectedStep(step)
  }

  const running = busy || status?.status === 'running' || status?.status === 'queued'
  const update = (key: keyof Config, value: string) => setConfig(old => ({ ...old, [key]: Number(value) }))
  const mode = previewing ? 'preview' : running && selectedStep === null ? 'live' : 'replay'
  return <div className="page-stack">
    <section className="section-card sim-form">
      <div className="section-heading"><h2>Taylor–Green · Fortran</h2><span>Domínio periódico 2π × 2π</span></div>
      <div className="sim-inputs">
        <label>Malha<select value={config.n} onChange={e => update('n', e.target.value)} disabled={running}>
          {[16, 32, 64, 128].map(n => <option key={n} value={n}>{n} × {n}</option>)}
        </select></label>
        <label>Re<select value={config.re} onChange={e => update('re', e.target.value)} disabled={running}>
          {[10, 100].map(re => <option key={re} value={re}>{re}</option>)}
        </select></label>
        <label>Δt<input type="number" min="0.00001" max="0.01" step="0.001" value={config.dt}
          onChange={e => update('dt', e.target.value)} disabled={running} /></label>
        <label>Passos<input type="number" min="1" max="2000" step="1" value={config.steps}
          onChange={e => update('steps', e.target.value)} disabled={running} /></label>
        <label>Snapshot a cada<input type="number" min="1" max={config.steps} step="1" value={config.stride}
          onChange={e => update('stride', e.target.value)} disabled={running} /></label>
      </div>
      <div className="sim-actions"><button className="button secondary" onClick={() => void preview()} disabled={running}>Prévia t=0</button>
        <button className="button primary" onClick={() => void start()} disabled={running}>Executar</button>
        {running && runId && <button className="button danger" onClick={() => void cancel()}>Cancelar</button>}</div>
      {error && <p className="sim-error" role="alert">{error}</p>}
    </section>
    <section className="section-card viewer-card">
      <div className="section-heading"><h2>Vorticidade ω {frame && <ModeBadge mode={mode} />}</h2><span>{frame ? `Passo ${frame.step} · t=${frame.time.toFixed(4)}` : 'Sem campo carregado'}</span></div>
      {runId && status && <TimeNavigator steps={status.frames} selected={selectedStep} onSelect={selectStep} running={running} />}
      {frame ? <VorticityPlot frame={frame} /> : <p className="sim-placeholder">Escolha Prévia t=0 ou execute o solver.</p>}
    </section>
    <section className="section-card slim-card">
      <h2>Execução</h2>
      <p>{status ? `${labels[status.status]} · ${status.completed_step ?? '–'} / ${status.total_steps} passos confirmados · ${status.frames.length} snapshots` : 'Nenhuma execução iniciada nesta sessão.'}</p>
      {status?.progress !== null && status?.progress !== undefined &&
        <progress value={status.progress} max={1} aria-label="Progresso confirmado" />}
      {runId && <p className="run-id">ID: {runId}</p>}
    </section>
  </div>
}
