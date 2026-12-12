APP_PLAN.md — Roteiro de implementação desktop
1. Objetivo e limites
Entregar um aplicativo Windows x64 offline para demonstrar o solver Navier–Stokes 2D já desenvolvido, executar casos reais, comparar Python × Fortran e consultar evidências experimentais. As cinco telas são Início, Simular, Validações anteriores, Histórico e Sobre. Não ampliar o modelo físico nem substituir os experimentos da monografia.

Base informada: Fortran 2008 em real64, Python/NumPy, malha escalonada periódica, AB2 com partida Euler, CN/ADI, Poisson FFT2 no solver principal, projeção e atualização incremental da pressão. O Poisson híbrido é uma implementação de referência Python, não migrada. Confirmar no repositório antes de qualquer alteração. As imagens de referência não comprovam funcionalidades nem resultados.
2. Estrutura proposta (criar conforme necessário)
AGENTS.md
src/python/                     # existente
src/fortran/                    # existente
experiments/                    # evidências originais, somente leitura pelo app
tests/                          # existente
docs/
  DESIGN.md
  APP_PLAN.md
  ui-reference/
  APP_STATUS.md                 # criar na auditoria, registro curto
desktop/
  main.py                       # janela pywebview
  backend/
    api.py                      # ponte JS/Python
    simulation_manager.py       # ciclo de vida das execuções
    solver_adapter.py           # integração com código existente
    validation_repository.py    # manifestos e evidências
    history_repository.py       # armazenamento local
  frontend/
    src/
      components/
      pages/
      services/
      hooks/
      types/
  app.spec                      # PyInstaller
  tests/                        # testes de integração da aplicação
Adaptar aos caminhos existentes; não mover nem duplicar os solvers. Versionar fontes, configurações e manifestos; manter builds e dados gerados fora do Git conforme regras do projeto.
3. Contratos mínimos (propostas, validar no marco 0)
Ponte desktop
Operação	Finalidade
get_capabilities()	Casos, parâmetros, campos e solvers realmente disponíveis
preview_initial(config)	Condição inicial real
start_simulation(config)	Validar entrada e retornar ID da execução sem bloquear UI
get_run_status(id)	Estado, progresso confirmado, erros e snapshots disponíveis
get_frame(id, index, field, solver)	Campo real, coordenadas, tempo e metadados
cancel_simulation(id)	Cancelamento controlado
list_validations(), get_validation(id)	Evidências e configuração reproduzível, se disponível
list_history(), get_run(id)	Execuções registradas
export_run(id), export_validation(id)	Exportação local


Nomes são um contrato sugerido da camada desktop, não APIs existentes. Implementar somente operações necessárias ao marco. Usar respostas serializáveis, erros explícitos e validação no backend; evitar expor execução de comandos arbitrários ou acesso irrestrito ao sistema de arquivos.
Execução ao vivo
- Processo separado para cada solver, com argumentos validados, diretório de execução exclusivo e logs próprios. Não bloquear o bridge ou a janela.
- Verificar se os executáveis e módulos já produzem snapshots intermediários. Se não, instrumentar a saída com opção desativada por padrão, sem alterar as operações numéricas. Não gerar uma sequência artificial a partir do campo final.
- Metadados por execução: ID, versão/commit quando disponível, caso, linguagem, parâmetros efetivos, dimensões, precisão, estado, timestamps e referência aos arquivos de saída.
- Snapshot: índice, passo, tempo adimensional, campos disponíveis, forma/orientação da malha e diagnósticos reais. Aproveitar formatos binários/NPZ existentes. Publicar metadados ou marcador de conclusão somente após fechar a escrita; leitura nunca acessa arquivo parcial.
- Frontend consulta estado a cada 200–500 ms inicialmente; solicita apenas novos frames/campo visível. Atualizar gráfico existente. Manter a taxa de snapshots configurável e independente do passo do solver; medir impacto e limitar tamanho dos dados se necessário. Nunca inventar frames perdidos.
- Estados: queued, running, completed, failed, cancelled. Progresso derivado de passos/tempo real; quando desconhecido, usar indicador indeterminado. Cancelar processo e limpar recursos; preservar o estado real no histórico.
- Comparação: mesma configuração efetiva e instantes de saída. Se um solver estiver adiantado, aguardar o outro no frame comparado. Se tempos não coincidirem, não calcular diferença ponto a ponto até resolver alinhamento documentado. Comparar pressão com referência comum e aplicar tolerâncias válidas para o caso/malha.
- Playback lê snapshots reais concluídos. Live segue a execução; play/pause/scrub atuam no visualizador, não no integrador. Latência e taxa de atualização não são garantias de tempo real rígido.
- Tempo de execução medido com GUI deve ser rotulado como diagnóstico da sessão; benchmarks oficiais vêm de experiments/.
Manifesto de validação
Usar um esquema único versionado e gerar índice a partir dos artefatos existentes. Campos: schema_version, id, category, title, objective, method, parameters, criteria, metrics, artifacts, limitations, status, source, reproduction_config (opcional). Cada artefato aponta para arquivo real; caminhos relativos e verificados. Cada métrica inclui valor, unidade/convenção e fonte; status sem evidência é not_verified. Não preencher lacunas com estimativas.

Categorias fixas: núcleo numérico; validação analítica; casos físicos; verificação e convergência; desempenho e reprodutibilidade. Não organizar a interface por números das etapas do TCC.

Dados de histórico em diretório local gravável do usuário (ex.: %LOCALAPPDATA%/NS-Sim/), separado do diretório de instalação e dos experimentos oficiais. Não salvar execuções no diretório temporário do PyInstaller. Validar caminhos e confirmar exclusão. Exportar dados com metadados suficientes para reprodução.
4. Marcos e critérios de aceite
Executar um marco por vez, com microtarefas pequenas. Ao terminar, registrar em docs/APP_STATUS.md: marco, alterações, comandos/testes e resultados, pendências e próxima microtarefa. Não duplicar registros extensos.
Marco	Entrega	Critério objetivo de aceite
0 — Auditoria de integração	Localizar entradas, saídas, snapshots, executáveis, dependências, casos e evidências. Criar APP_STATUS.	Mapear contratos reais, identificar como executar um caso pequeno, lacunas de instrumentação e dependências Windows. Nenhuma alteração no núcleo.
1 — Shell e build	React/Vite + pywebview; ponte mínima; build e PyInstaller onedir com um binário Fortran real.	Janela abre, ponte funciona e binário executa fora da árvore do repositório; teste sem rede. Não declarar release final ainda.
2 — Design System	Layout compartilhado, navegação das cinco telas, tema, estados vazios.	Referências visuais respeitadas; 1440×900 e 1280×720; sem conteúdo experimental inventado.
3 — Fortran ao vivo	Taylor–Green pequeno, formulário mínimo, preview real, execução, snapshots, campo de vorticidade e cancelamento.	Evidenciar atualização antes do término do processo (usar execução adequada para teste); campo final confere com execução de referência e tolerância aplicável. Testar falha e cancelamento.
4 — Python × Fortran	Adaptador Python, comparação sincronizada, seletor de campos e diferença.	Mesmos parâmetros/tempos, escalas iguais, tolerâncias reais; nenhuma diferença calculada entre frames incompatíveis. Testar KH e dipolos dentro das configurações suportadas.
5 — Validações anteriores	Manifestos, cinco categorias, ficha padrão, gráficos reais e exportação/reprodução.	Arquivos e métricas rastreáveis aos experimentos; dados ausentes tratados; reprodução apenas para casos integrados.
6 — Histórico e replay	Persistência local, listagem, reabertura, exportação e exclusão confirmada.	Execução concluída pode ser reaberta após reiniciar o app; falhas/cancelamentos não aparecem como sucesso; dados exportados correspondem aos originais.
7 — Início e Sobre	Fluxograma didático, atalhos, contexto acadêmico e integridade.	Métodos e versões conferidos no código e fontes; indicadores dinâmicos ou indisponíveis, sem números ilustrativos.
8 — Modo apresentação	Tela cheia, gráficos expandidos, navegação temporal, controles essenciais.	Live e replay identificados, modo não interfere no solver, saída de tela cheia funcional; ensaio de demonstração.
9 — Release offline	Build release, bundle, instruções de execução e testes finais.	Testar em Windows x64 fora do ambiente de desenvolvimento, sem rede e preferencialmente sem Python/compilador instalados; dependências de runtime incluídas/documentadas. Rodar regressões pertinentes e validar um caso real.


Prioridade de defesa
Essencial: marcos 0–9 com escopo mínimo, campos disponíveis, comparação, evidências e replay real. Se houver restrição de tempo, simplificar histórico (sem filtros avançados), Início/Sobre (conteúdo conciso) e fichas de validação (sem visualizações novas). Não sacrificar correção numérica e funcionamento offline.

Pós-defesa: perfis 1D interativos, malha didática interativa, tema claro, VTK/ParaView, streaming avançado e otimizações. Não começar antes do MVP estável.
5. Empacotamento e teste final
Usar PyInstaller onedir primeiro, incluir build estático do Vite, bibliotecas do frontend localmente, executáveis e DLLs necessárias, manifestos e evidências selecionadas. Verificar caminhos do bundle e diretório de trabalho, licença de redistribuição e runtime WebView2; disponibilizar instalador offline se necessário. Não depender de CDN, Node, Python ou compilador instalados na máquina da banca. Avaliar onefile somente se houver benefício demonstrado. Não prometer independência de runtime do sistema sem teste.
6. Primeira tarefa a enviar ao agente
Execute apenas o Marco 0 de docs/APP_PLAN.md, obedecendo AGENTS.md. Inspecione os caminhos e interfaces reais dos solvers, especialmente run_case.f90, a condição inicial Taylor–Green, a configuração namelist, os formatos binários e a existência de snapshots intermediários. Identifique como executar um caso pequeno e quais dependências precisam ser empacotadas. Registre contratos, lacunas e comandos verificados em docs/APP_STATUS.md. Não altere o solver, não crie frontend e não avance ao Marco 1. Responda apenas com arquivos, achados, testes e pendências.