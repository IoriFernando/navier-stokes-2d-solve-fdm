import { useEffect, useState, type ReactNode } from 'react'
import { ArrowRight, BookOpen, ImageOff, Play } from 'lucide-react'
import { FieldThumbnail } from '../components/FieldThumbnail'
import { onBridgeReady, type HomeCase } from '../services/bridge'

/** Cabeçalho da tela Início, exibido pelo AppLayout no lugar do título genérico. */
export function HomeHeading() {
  return <>
    <h1 className="home-title">Implementação Numérica das Equações de Navier–Stokes 2D</h1>
    <p className="home-subtitle">Solucionador de escoamentos incompressíveis em malha escalonada
      (Python &amp; Fortran) • Trabalho de Conclusão de Curso</p>
  </>
}

export function HomeActions({ onSimulate, onValidations }: { onSimulate: () => void; onValidations: () => void }) {
  return <div className="home-header-actions">
    <button type="button" className="button primary" onClick={onSimulate}><Play size={16} aria-hidden="true" /> Ir para Simular</button>
    <button type="button" className="button secondary" onClick={onValidations}><BookOpen size={16} aria-hidden="true" /> Explorar Validações</button>
  </div>
}

/** Esquema da malha escalonada: p nos centros, u nas faces verticais, v nas horizontais. */
/** Célula (i, j) da malha escalonada da seção 3.3: p no centro, u nas faces
 * oeste/leste e v nas faces sul/norte (y para cima). */
function StaggeredGrid() {
  const a = 30, b = 98, c = (a + b) / 2   // faces da célula e centro
  return <svg className="staggered-grid" viewBox="0 0 128 128" aria-label="Célula (i, j) da malha escalonada">
    {[4, a, b, 124].map(k => <g key={k} className="grid-back">
      <line x1={4} x2={124} y1={k} y2={k} /><line y1={4} y2={124} x1={k} x2={k} />
    </g>)}
    <rect className="grid-cell" x={a} y={a} width={b - a} height={b - a} />
    <circle className="grid-p" cx={c} cy={c} r={3} />
    <text className="grid-label" x={c} y={c + 16}>p<tspan dy="2">i,j</tspan></text>
    {[a, b].map((x, k) => <g key={x} className="grid-u">
      <line x1={x - 7} x2={x + 7} y1={c} y2={c} /><path d={`M${x + 7},${c} l-4,-3 v6 z`} />
      <text className="grid-label" x={x} y={c - 10}>u<tspan dy="2">{k ? 'i+1,j' : 'i,j'}</tspan></text>
    </g>)}
    {[b, a].map((y, k) => <g key={y} className="grid-v">
      <line x1={c} x2={c} y1={y + 7} y2={y - 7} /><path d={`M${c},${y - 7} l-3,4 h6 z`} />
      <text className="grid-label grid-label-start" x={c + 8} y={y + 4}>v<tspan dy="2">{k ? 'i,j+1' : 'i,j'}</tspan></text>
    </g>)}
  </svg>
}

type Step = { title: string; body: ReactNode; caption: ReactNode }

/** Fração empilhada para as equações do fluxograma. */
function Frac({ num, den }: { num: ReactNode; den: ReactNode }) {
  return <span className="frac"><span>{num}</span><span>{den}</span></span>
}

const u = <b>u</b>

// Fluxograma didático da referência 1-inicio (forma contínua das equações).
const steps: Step[] = [
  { title: '1. Malha Escalonada', body: <StaggeredGrid />,
    // Divergência discreta no centro da célula (seção 3.3, operators.divergence).
    caption: <span className="math mass-eq">
      <Frac num={<>u<sub>i+1,j</sub> − u<sub>i,j</sub></>} den="Δx" /> + <Frac num={<>v<sub>i,j+1</sub> − v<sub>i,j</sub></>} den="Δy" /> = 0
    </span> },
  { title: '2. Convecção & Difusão',
    body: <span className="math"><Frac num={<>∂{u}</>} den="∂t" /> + ({u}·∇){u} = ν∇<sup>2</sup>{u}</span>,
    caption: 'Adams–Bashforth / Crank–Nicolson' },
  { title: '3. Preditor u*',
    body: <span className="math">{u}* = {u}<sup>n</sup> + Δt<br />[−({u}·∇){u} + ν∇<sup>2</sup>{u}]</span>,
    caption: 'Velocidade intermediária' },
  { title: '4. Poisson (Pressão)',
    body: <span className="math">∇<sup>2</sup>p = <Frac num="1" den="Δt" />∇·{u}*</span>,
    caption: 'Resolução por FFT / ADI' },
  { title: '5. Projeção uⁿ⁺¹',
    body: <span className="math">{u}<sup>n+1</sup> = {u}* − Δt ∇p</span>,
    caption: 'Correção e Divergência nula' },
]

// Os GIFs somam alguns MB; guardados na sessão para não reenviar pela ponte a cada visita.
let cachedCases: HomeCase[] | null = null

export function HomePage({ onLoadCase }: { onLoadCase: (item: HomeCase) => void }) {
  const [cases, setCases] = useState<HomeCase[] | null>(cachedCases)
  const [error, setError] = useState('')
  useEffect(() => {
    if (cachedCases) return
    return onBridgeReady(() => {
      window.pywebview!.api.get_home_cases()
        .then(items => { cachedCases = items; setCases(items) })
        .catch(reason => setError(String(reason)))
    })
  }, [])

  return <div className="page-stack">
    <section className="section-card flow-card">
      <h2>Metodologia Numérica — Fluxograma do Solver</h2>
      <div className="method-flow" aria-label="Fluxo dos métodos">
        {steps.map((step, index) => <div className="flow-step-wrap" key={step.title}>
          {index > 0 && <ArrowRight className="flow-arrow" size={20} aria-hidden="true" />}
          <div className="flow-step">
            <strong>{step.title}</strong>
            <div className="flow-body">{step.body}</div>
            <span>{step.caption}</span>
          </div>
        </div>)}
      </div>
    </section>

    <section className="home-cases">
      <h2>Casos de Validação e Evidências Registradas</h2>
      {error && <p className="sim-error" role="alert">{error}</p>}
      <div className="case-grid">
        {(cases ?? []).map(item => <article className="section-card case-card" key={item.id}>
          <div className="case-thumb">
            {item.animation ? <img className="case-gif" src={item.animation} alt={`Evolução registrada: ${item.title}`} />
              : item.frame ? <FieldThumbnail frame={item.frame} label={`Vorticidade de ${item.title}, t=${item.frame.time}`} />
              : <span className="case-missing"><ImageOff size={22} aria-hidden="true" /> Evidência indisponível</span>}
          </div>
          <div className="case-info">
            <h3>{item.title}</h3>
            <p>{item.facts.join(' • ')}</p>
            <small>{item.source}</small>
            <button type="button" className="button secondary case-load" onClick={() => onLoadCase(item)}>Carregar Caso</button>
          </div>
        </article>)}
        {cases === null && !error && <p className="home-note">Lendo casos locais…</p>}
      </div>
    </section>
  </div>
}
