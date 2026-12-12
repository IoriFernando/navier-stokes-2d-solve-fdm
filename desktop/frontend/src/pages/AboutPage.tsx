import { useEffect, useState } from 'react'
import { CheckCircle2, Info, XCircle } from 'lucide-react'
import { onBridgeReady, type About } from '../services/bridge'

export function AboutPage() {
  const [about, setAbout] = useState<About | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    const load = () => void window.pywebview?.api.get_about().then(setAbout).catch(reason => setError(String(reason)))
    return onBridgeReady(load)
  }, [])
  if (error) return <p className="sim-error">{error}</p>
  if (!about) return <p className="sim-placeholder">Lendo informações do projeto…</p>
  const entries = Object.entries(about.integrity).filter(([key]) => typeof about.integrity[key as keyof About['integrity']] === 'boolean') as [string, boolean][]
  return <div className="page-stack">
    <section className="hero-card about-card"><span className="eyebrow">Engenharia de Computação · TCC</span><h2>{about.title}</h2><p>{about.institution_note}</p></section>
    <section className="section-card about-grid"><div><h2>Contexto acadêmico</h2><dl className="about-list"><div><dt>Autoria</dt><dd>{about.authors.length ? about.authors.join(', ') : 'Indisponível no repositório'}</dd></div><div><dt>Orientação</dt><dd>{about.advisor ?? 'Indisponível no repositório'}</dd></div><div><dt>Instituição</dt><dd>{about.institution ?? 'Indisponível no repositório'}</dd></div></dl></div><div><h2>Método</h2><ul className="method-list">{about.method.map(item => <li key={item}>{item}</li>)}</ul><p className="about-reference">{about.reference}</p></div></section>
    <section className="section-card"><h2>Versões do ambiente atual</h2><div className="version-grid">{Object.entries(about.versions).map(([name, value]) => <div key={name}><dt>{name}</dt><dd>{value ?? 'Indisponível'}</dd></div>)}</div><p className="about-reference">Sistema: {about.environment.os} · arquitetura: {about.environment.machine}</p></section>
    <section className="section-card"><div className="section-heading"><h2>Integridade dos componentes</h2><span>verificação dinâmica</span></div><div className="integrity-grid">{entries.map(([name, ok]) => <div key={name}>{ok ? <CheckCircle2 className="valid-ok" size={18} /> : <XCircle className="sim-error" size={18} />}<span>{name}</span><strong>{ok ? 'disponível' : 'indisponível'}</strong></div>)}</div><p className="about-reference">Fichas verificadas: {about.integrity.verified_validations}/{about.integrity.validation_total}. Auditoria aprovada: {about.integrity.audit_approved === null ? 'indisponível no artefato' : String(about.integrity.audit_approved)}.</p></section>
    <section className="section-card"><h2>Fontes acadêmicas no projeto</h2><ul className="method-list">{about.academic_sources.map(source => <li key={source}>{source}</li>)}</ul><p className="about-reference">{about.limitations.join(' ')}</p></section>
  </div>
}
