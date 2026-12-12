import { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { AppLayout, type PageId } from './components/AppLayout'
import { PageContent, PageContext } from './pages/Pages'
import { SimulationPage } from './pages/SimulationPage'
import { ComparisonPage } from './pages/ComparisonPage'
import { onBridgeReady, type Capabilities, type HomeCase } from './services/bridge'
import { HomeActions, HomeHeading } from './pages/HomePage'
import './style.css'

function App() {
  const [page, setPage] = useState<PageId>('inicio')
  const [bridgeStatus, setBridgeStatus] = useState('Conectando à ponte local…')
  const [solverAvailable, setSolverAvailable] = useState<boolean | null>(null)
  const [simMode, setSimMode] = useState<'live' | 'compare'>('live')
  const [presentation, setPresentation] = useState(false)
  const [requestedCase, setRequestedCase] = useState<{ id: string; nonce: number } | null>(null)

  // "Carregar Caso" do Início: Taylor–Green abre o Fortran ao vivo; os casos físicos, a comparação.
  const loadCase = (item: HomeCase) => {
    setSimMode(item.target === 'live' ? 'live' : 'compare')
    if (item.target === 'compare') setRequestedCase({ id: item.id, nonce: Date.now() })
    setPage('simular')
  }
  const [presentationNote, setPresentationNote] = useState('')
  const fullscreenQueue = useRef<Promise<unknown>>(Promise.resolve())

  // A tela cheia é só da janela; parâmetros e processos dos solvers não são tocados.
  const changePresentation = (enabled: boolean) => {
    setPresentation(enabled)
    setPresentationNote('')
    // Encadeia as chamadas: a ponte atende cada uma em thread própria e a ordem precisa ser mantida.
    fullscreenQueue.current = fullscreenQueue.current
      .then(() => window.pywebview?.api.set_fullscreen(enabled))
      .catch((error: unknown) => setPresentationNote(`Tela cheia indisponível: ${String(error)}`))
  }

  useEffect(() => {
    if (!presentation) return
    const onKey = (event: KeyboardEvent) => { if (event.key === 'Escape') changePresentation(false) }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [presentation])

  useEffect(() => {
    const load = () => {
      window.pywebview?.api.get_capabilities()
        .then((result) => {
          setBridgeStatus(result.bridge === 'ready' ? 'Ponte local conectada' : 'Ponte indisponível')
          setSolverAvailable(result.run_component_available)
        })
        .catch((error: unknown) => setBridgeStatus(`Falha na ponte: ${String(error)}`))
    }
    return onBridgeReady(load)
  }, [])

  return <AppLayout page={page} onNavigate={setPage} bridgeStatus={bridgeStatus}
                    solverAvailable={solverAvailable} presentation={presentation}
                    presentationNote={presentationNote} onPresentation={changePresentation}
                    heading={page === 'inicio' ? <HomeHeading /> : undefined}
                    headerActions={page === 'inicio' ? <HomeActions onSimulate={() => setPage('simular')}
                                                                    onValidations={() => setPage('validacoes')} /> : undefined}
                    context={page === 'inicio' ? null : <PageContext page={page} bridgeStatus={bridgeStatus}
                                                                      solverAvailable={solverAvailable} />}>
    <div style={{ display: page === 'simular' ? undefined : 'none' }}>
      <div className="sim-tabs" role="tablist" aria-label="Modo de simulação">
        <button type="button" role="tab" aria-selected={simMode === 'live'} className={simMode === 'live' ? 'active' : ''}
          onClick={() => setSimMode('live')}>Fortran ao vivo</button>
        <button type="button" role="tab" aria-selected={simMode === 'compare'} className={simMode === 'compare' ? 'active' : ''}
          onClick={() => setSimMode('compare')}>Python × Fortran</button>
      </div>
      <div style={{ display: simMode === 'live' ? undefined : 'none' }}><SimulationPage /></div>
      <div style={{ display: simMode === 'compare' ? undefined : 'none' }}><ComparisonPage requestedCase={requestedCase} /></div>
    </div>
    {page !== 'simular' && <PageContent page={page} onLoadCase={loadCase} />}
  </AppLayout>
}

createRoot(document.getElementById('root')!).render(<App />)
