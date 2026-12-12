import { useEffect, useState } from 'react'
import { FileCheck2 } from 'lucide-react'
import { EmptyState } from '../components/EmptyState'
import { onBridgeReady, type Validation } from '../services/bridge'

const statusLabel = { verified: 'Verificado', not_verified: 'Não verificado' } as const

export function ValidationsPage() {
  const [items, setItems] = useState<Validation[]>([])
  const [selected, setSelected] = useState<Validation | null>(null)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    const load = () => void window.pywebview?.api.list_validations().then(setItems)
      .catch(reason => setError(String(reason)))
    return onBridgeReady(load)
  }, [])

  const open = async (id: string) => {
    setError(''); setMessage('')
    try { setSelected(await window.pywebview!.api.get_validation(id)) }
    catch (reason) { setError(String(reason)) }
  }

  const exportSelected = async () => {
    if (!selected) return
    setError(''); setMessage('')
    try {
      const result = await window.pywebview!.api.export_validation(selected.id)
      setMessage(`Exportado: ${result.path} · ${result.files} arquivos`)
    } catch (reason) { setError(String(reason)) }
  }

  return <div className="validation-layout">
    <section className="section-card validation-list">
      <div className="section-heading"><h2>Catálogo de validações</h2><span>{items.length} fichas</span></div>
      {items.length ? <div className="validation-items">{items.map(item =>
        <button key={item.id} type="button" className={`validation-item${selected?.id === item.id ? ' active' : ''}`} onClick={() => void open(item.id)}>
          <strong>{item.title}</strong><span>{item.category}</span><span className={item.status === 'verified' ? 'valid-ok' : 'valid-muted'}>{statusLabel[item.status]}</span>
        </button>)} </div> : <EmptyState icon={FileCheck2} title="Nenhuma validação carregada" description="Não há manifestos disponíveis." compact />}
    </section>
    <section className="section-card validation-detail">
      {selected ? <>
        <div className="section-heading"><h2>{selected.title}</h2><span className={selected.status === 'verified' ? 'valid-ok' : 'valid-muted'}>{statusLabel[selected.status]}</span></div>
        <p className="validation-category">{selected.category}</p>
        <h3>Objetivo</h3><p>{selected.objective}</p>
        <h3>Método</h3><p>{selected.method}</p>
        <h3>Critérios</h3><ul>{selected.criteria.map(criterion => <li key={criterion}>{criterion}</li>)}</ul>
        <h3>Métricas registradas</h3><div className="validation-metrics">{selected.metrics.map(metric => <div key={metric.id}><dt>{metric.label}</dt><dd>{metric.value === null ? 'Indisponível' : typeof metric.value === 'object' ? JSON.stringify(metric.value) : String(metric.value)} <small>{metric.unit}</small></dd></div>)}</div>
        <h3>Artefatos</h3><ul className="validation-artifacts">{selected.artifacts.map(artifact => <li key={artifact.path}><span className={artifact.exists ? 'valid-ok' : 'sim-error'}>{artifact.exists ? '✓' : '×'}</span> {artifact.path}</li>)}</ul>
        {selected.artifacts.find(artifact => artifact.image_data)?.image_data && <img className="validation-figure" src={selected.artifacts.find(artifact => artifact.image_data)?.image_data} alt={`Figura de ${selected.title}`} />}
        <p className="validation-limit">Limitações: {selected.limitations}</p>
        {selected.reproduction_config && <p className="validation-limit">Configuração de reprodução: {selected.reproduction_config}</p>}
        <div className="sim-actions"><button className="button secondary" onClick={() => void exportSelected()} disabled={selected.status !== 'verified'}>Exportar ficha</button></div>
      </> : <p className="sim-placeholder">Selecione uma ficha para ver a evidência e os critérios.</p>}
      {message && <p className="history-message">{message}</p>}
      {error && <p className="sim-error">{error}</p>}
    </section>
  </div>
}
