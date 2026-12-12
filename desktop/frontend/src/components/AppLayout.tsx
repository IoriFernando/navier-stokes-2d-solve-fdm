import { useState, type ReactNode } from 'react'
import { FileCheck2, History, House, Info, Maximize2, Minimize2, PanelRightClose, PanelRightOpen, Play } from 'lucide-react'

export type PageId = 'inicio' | 'simular' | 'validacoes' | 'historico' | 'sobre'

const navigation = [
  { id: 'inicio', label: 'Início', icon: House, description: 'Visão geral do projeto' },
  { id: 'simular', label: 'Simular', icon: Play, description: 'Visualização de simulações' },
  { id: 'validacoes', label: 'Validações anteriores', icon: FileCheck2, description: 'Evidências experimentais' },
  { id: 'historico', label: 'Histórico', icon: History, description: 'Execuções locais' },
  { id: 'sobre', label: 'Sobre', icon: Info, description: 'Informações do projeto' },
] as const

const contextTitles: Record<PageId, string> = {
  inicio: 'Status do aplicativo',
  simular: 'Parâmetros e controle',
  validacoes: 'Detalhes da validação',
  historico: 'Detalhes da execução',
  sobre: 'Integridade do sistema',
}

type Props = {
  page: PageId
  onNavigate: (page: PageId) => void
  bridgeStatus: string
  solverAvailable: boolean | null
  context: ReactNode
  heading?: ReactNode
  headerActions?: ReactNode
  presentation: boolean
  presentationNote: string
  onPresentation: (enabled: boolean) => void
  children: ReactNode
}

export function AppLayout({ page, onNavigate, bridgeStatus, solverAvailable, context, heading, headerActions,
                           presentation, presentationNote, onPresentation, children }: Props) {
  // Telas sem conteúdo contextual (como Início) não exibem o painel lateral.
  const hasPanel = context !== null && context !== undefined
  const [panelOpen, setPanelOpen] = useState(() => window.innerWidth >= 1100)
  const active = navigation.find((item) => item.id === page)!
  const solverStatus = solverAvailable === null ? 'Verificando executável…'
    : solverAvailable ? 'Executável Fortran localizado' : 'Executável Fortran indisponível'

  // Modo apresentação: só oculta a moldura. A árvore mantém as mesmas posições para que as
  // páginas não sejam remontadas; execuções, consultas e parâmetros continuam intactos.
  return <div className={`app-layout${presentation ? ' presentation' : panelOpen && hasPanel ? '' : ' panel-collapsed'}`}
              data-testid={presentation ? 'presentation-layout' : undefined}>
    {!presentation && <aside className="sidebar" aria-label="Navegação principal">
      <div className="sidebar-brand"><span className="brand-mark">N·S</span><span className="brand-name">NS-Sim</span></div>
      <nav className="sidebar-nav" aria-label="Telas">
        {navigation.map(({ id, label, icon: Icon }) =>
          <button key={id} type="button" className={`nav-item${page === id ? ' active' : ''}`}
                  aria-current={page === id ? 'page' : undefined} title={label} data-page={id}
                  onClick={() => onNavigate(id)}>
            <Icon size={18} aria-hidden="true" /><span>{label}</span>
          </button>)}
      </nav>
      <div className="sidebar-footer">
        <span className="footer-label">Offline · execução local</span>
        <span className="status-line" data-testid="bridge-status">{bridgeStatus}</span>
        <span className="status-line muted"><span className={`status-dot ${solverAvailable ? 'ok' : solverAvailable === false ? 'bad' : ''}`} aria-hidden="true" />{solverStatus}</span>
      </div>
    </aside>}

    <div className="main-column">
      {presentation ? <header className="presentation-bar">
        <strong>{active.label}</strong>
        {presentationNote && <span className="presentation-note">{presentationNote}</span>}
        <button type="button" className="button secondary" data-testid="presentation-exit"
                onClick={() => onPresentation(false)}>
          <Minimize2 size={18} aria-hidden="true" /><span>Sair da apresentação (Esc)</span>
        </button>
      </header> : <header className="page-header">
        <div className="page-heading">
          <span className="page-context">{active.label} — {active.description}</span>
          {heading ?? <h1>{active.label}</h1>}
        </div>
        <div className="header-side">
        <div className="header-actions">
          <button type="button" className="button secondary" data-testid="presentation-enter"
                  onClick={() => onPresentation(true)} title="Tela cheia com gráficos expandidos">
            <Maximize2 size={18} aria-hidden="true" /><span>Modo apresentação</span>
          </button>
          {hasPanel && <button type="button" className="button secondary panel-toggle"
                  onClick={() => setPanelOpen(!panelOpen)} aria-expanded={panelOpen}
                  aria-controls="context-panel">
            {panelOpen ? <PanelRightClose size={18} aria-hidden="true" />
              : <PanelRightOpen size={18} aria-hidden="true" />}
            <span>{panelOpen ? 'Ocultar painel' : 'Mostrar painel'}</span>
          </button>}
        </div>
        {headerActions}
        </div>
      </header>}
      <main className="page-content" id="main-content">{children}</main>
    </div>

    {panelOpen && hasPanel && !presentation && <aside className="context-panel" id="context-panel" aria-label="Painel contextual">
      <div className="context-header">
        <h2>{contextTitles[page]}</h2>
        <button type="button" className="icon-button" onClick={() => setPanelOpen(false)}
                aria-label="Ocultar painel contextual" title="Ocultar painel">
          <PanelRightClose size={18} aria-hidden="true" />
        </button>
      </div>
      <div className="context-content">{context}</div>
    </aside>}
  </div>
}
