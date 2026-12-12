import { useEffect, useState } from 'react'
import { VorticityPlot } from '../components/VorticityPlot'
import { ModeBadge, TimeNavigator } from '../components/TimeNavigator'
import { onBridgeReady, type ComparisonCase, type ComparisonFrame, type ComparisonStatus, type Config, type Field } from '../services/bridge'

const initial: Config = { n: 32, re: 10, dt: 0.01, steps: 100, stride: 5 }
const fields: { id: Field; label: string }[] = [
  { id: 'omega', label: 'Vorticidade ω' }, { id: 'u', label: 'Velocidade u' },
  { id: 'v', label: 'Velocidade v' }, { id: 'p', label: 'Pressão p' },
]

export function ComparisonPage({ requestedCase }: { requestedCase?: { id: string; nonce: number } | null }) {
  const [cases, setCases] = useState<ComparisonCase[]>([])
  const [caseId, setCaseId] = useState('taylor_green')
  const [config, setConfig] = useState<Config>(initial)
  const [field, setField] = useState<Field>('omega')
  const [runId, setRunId] = useState<string | null>(null)
  const [status, setStatus] = useState<ComparisonStatus | null>(null)
  const [selectedStep, setSelectedStep] = useState<number | null>(null)
  const [result, setResult] = useState<ComparisonFrame | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    const load = () => void window.pywebview?.api.get_comparison_cases().then(setCases)
      .catch(reason => setError(String(reason)))
    return onBridgeReady(load)
  }, [])

  const start = async () => {
    setBusy(true); setError(''); setResult(null); setStatus(null); setSelectedStep(null); setRunId(null)
    try {
      const request = caseId === 'taylor_green' ? { case: caseId, ...config } : { case: caseId }
      const started = await window.pywebview?.api.start_comparison(request)
      if (!started) throw new Error('Ponte local indisponível.')
      setRunId(started.id)
    } catch (reason) { setError(String(reason)) }
    finally { setBusy(false) }
  }

  const cancel = async () => {
    if (!runId) return
    try { setStatus(await window.pywebview!.api.cancel_comparison(runId)) }
    catch (reason) { setError(String(reason)) }
  }

  useEffect(() => {
    if (!runId) return
    let active = true
    let timer: number | undefined
    const poll = async () => {
      try {
        const next = await window.pywebview!.api.get_comparison_status(runId)
        if (!active) return
        setStatus(next)
        if (next.status === 'failed') setError(next.error || 'Um dos solvers falhou.')
        if (next.status === 'running' || next.status === 'queued') timer = window.setTimeout(poll, 300)
      } catch (reason) { if (active) setError(String(reason)) }
    }
    void poll()
    return () => { active = false; window.clearTimeout(timer) }
  }, [runId])

  const step = selectedStep ?? status?.aligned_frames.at(-1)
  useEffect(() => {
    if (!runId || step === undefined) return
    let active = true
    window.pywebview!.api.get_comparison_frame(runId, step, field)
      .then(next => { if (active) { setResult(next); setError('') } })
      .catch(reason => { if (active) { setResult(null); setError(String(reason)) } })
    return () => { active = false }
  }, [runId, step, field])

  const running = busy || status?.status === 'running' || status?.status === 'queued'
  const chosen = cases.find(item => item.id === caseId)
  const update = (key: keyof Config, value: string) => {
    setConfig(old => ({ ...old, [key]: Number(value) }))
    setRunId(null); setStatus(null); setResult(null)
  }
  const changeCase = (value: string) => {
    setCaseId(value); setRunId(null); setStatus(null); setResult(null); setSelectedStep(null); setError('')
  }
  // Caso pedido pelo Início; ignorado se uma comparação estiver em andamento.
  useEffect(() => {
    if (requestedCase && !running) changeCase(requestedCase.id)
  }, [requestedCase?.nonce])

  return <div className="page-stack">
    <section className="section-card sim-form">
      <div className="section-heading"><h2>Comparar Python × Fortran</h2><span>Instantes alinhados</span></div>
      <div className="sim-inputs">
        <label>Caso<select value={caseId} onChange={e => changeCase(e.target.value)} disabled={running}>
          {cases.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}
        </select></label>
        {caseId === 'taylor_green' ? <>
          <label>Malha<select value={config.n} onChange={e => update('n', e.target.value)} disabled={running}>
            {[16, 32, 64, 128].map(n => <option key={n} value={n}>{n} × {n}</option>)}
          </select></label>
          <label>Re<select value={config.re} onChange={e => update('re', e.target.value)} disabled={running}>
            {[10, 100].map(re => <option key={re} value={re}>{re}</option>)}
          </select></label>
          <label>Δt<input type="number" value={config.dt} min="0.00001" max="0.01" step="0.001"
            onChange={e => update('dt', e.target.value)} disabled={running} /></label>
          <label>Passos<input type="number" value={config.steps} min="1" max="2000" step="1"
            onChange={e => update('steps', e.target.value)} disabled={running} /></label>
          <label>Snapshot a cada<input type="number" value={config.stride} min="1" max={config.steps} step="1"
            onChange={e => update('stride', e.target.value)} disabled={running} /></label>
        </> : <p className="fixed-config">Configuração oficial: {chosen?.n}×{chosen?.n}, Re={chosen?.re}, Δt={chosen?.dt}, {chosen?.steps} passos.</p>}
      </div>
      <div className="sim-actions"><button data-testid="compare-start" className="button primary" onClick={() => void start()} disabled={running || cases.length === 0}>Executar comparação</button>
        {running && runId && <button className="button danger" onClick={() => void cancel()}>Cancelar</button>}</div>
      {error && <p className="sim-error" role="alert">{error}</p>}
    </section>
    <section className="section-card compare-controls">
      <label>Campo<select value={field} onChange={e => setField(e.target.value as Field)}>
        {fields.map(item => <option key={item.id} value={item.id}>{item.label}</option>)}
      </select></label>
      <label>Instante<select value={selectedStep === null ? 'latest' : String(selectedStep)}
        onChange={e => setSelectedStep(e.target.value === 'latest' ? null : Number(e.target.value))}>
        <option value="latest">Mais recente alinhado</option>
        {status?.aligned_frames.map(value => <option key={value} value={value}>Passo {value}</option>)}
      </select></label>
      {result && <ModeBadge mode={running && selectedStep === null ? 'live' : 'replay'} />}
      <span>{status ? `Python: ${status.python_status} · Fortran: ${status.fortran_status} · ${status.aligned_frames.length} instantes alinhados` : 'Aguardando execução.'}</span>
      {status && <TimeNavigator steps={status.aligned_frames} selected={selectedStep} onSelect={setSelectedStep} running={running} />}
    </section>
    {result ? <>
      <section className="compare-grid">
        <div className="section-card compare-chart"><h2>Python</h2><VorticityPlot frame={result.python} zmin={result.scale.min} zmax={result.scale.max} /></div>
        <div className="section-card compare-chart"><h2>Fortran</h2><VorticityPlot frame={result.fortran} zmin={result.scale.min} zmax={result.scale.max} /></div>
        <div className="section-card compare-chart"><h2>Fortran − Python</h2><VorticityPlot frame={result.difference} /></div>
      </section>
      <section className="section-card compare-metrics"><h2>Passo {result.step} · t={result.time.toPrecision(8)}</h2>
        <p>Diferença máxima: {result.max_abs.toExponential(4)} · Erro relativo: {result.relative.toExponential(4)} · Limite: {result.tolerance.toExponential(4)} · {result.within_tolerance ? 'Dentro do limite' : 'Acima do limite'}</p>
        <p>{result.tolerance_source}{result.pressure_reference ? ` · pressão com referência de ${result.pressure_reference}` : ''}</p>
      </section>
    </> : <section className="section-card compare-empty">A comparação aparece quando ambos os solvers publicam o mesmo instante.</section>}
  </div>
}
