import { FileCheck2 } from 'lucide-react'
import type { PageId } from '../components/AppLayout'
import { EmptyState } from '../components/EmptyState'
import { HistoryPage } from './HistoryPage'
import { ValidationsPage } from './ValidationsPage'
import { HomePage } from './HomePage'
import { AboutPage } from './AboutPage'
import type { HomeCase } from '../services/bridge'

export function PageContent({ page, onLoadCase }: { page: PageId; onLoadCase: (item: HomeCase) => void }) {
  switch (page) {
    case 'inicio':
      return <HomePage onLoadCase={onLoadCase} />
    case 'simular':
      return null
    case 'validacoes':
      return <ValidationsPage />
    case 'historico':
      return <HistoryPage />
    case 'sobre':
      return <AboutPage />
  }
}

type ContextProps = { page: PageId; bridgeStatus: string; solverAvailable: boolean | null }

export function PageContext({ page, bridgeStatus, solverAvailable }: ContextProps) {
  switch (page) {
    case 'inicio':
      return null
    case 'sobre':
      return <div className="context-stack">
        <section className="context-card"><h3>Componentes locais</h3>
          <dl className="status-list"><div><dt>Ponte</dt><dd>{bridgeStatus}</dd></div>
            <div><dt>Fortran</dt><dd>{solverAvailable === null ? 'Verificando…'
              : solverAvailable ? 'Executável localizado' : 'Indisponível'}</dd></div></dl>
        </section>
        <section className="context-card"><h3>Resultados científicos</h3>
          <p>Nenhuma execução carregada nesta sessão.</p>
        </section>
      </div>
    case 'simular':
      return <div className="context-stack"><section className="context-card"><h3>Sobre o caso</h3>
        <p>A condição inicial Taylor–Green é amostrada na malha escalonada. O solver Fortran publica vorticidade real após cada intervalo configurado.</p>
      </section><section className="context-card"><h3>Leitura do gráfico</h3>
        <p>ω = ∂v/∂x − ∂u/∂y nos vértices periódicos. Passo e tempo vêm do snapshot publicado.</p>
      </section></div>
    case 'validacoes':
      return <div className="context-stack"><section className="context-card"><h3>Fonte das evidências</h3>
        <p>As fichas apontam para arquivos reais dos experimentos e distinguem dados verificados de artefatos ausentes.</p>
      </section></div>
    case 'historico':
      return <div className="context-stack"><section className="context-card"><h3>Execuções locais</h3>
        <p>Reabra uma execução concluída para examinar apenas os snapshots gravados. Exportações ZIP incluem os arquivos originais e hashes SHA-256.</p>
      </section></div>
  }
}
