# Aplicativo desktop — Marco 0: auditoria de integração

**Estado:** concluído como auditoria, em 11/12/2026. O plano está em `desktop/APP_PLAN.md`; `docs/APP_PLAN.md`, citado no pedido e no próprio plano, não existe nesta árvore. Nenhum solver ou artefato experimental foi alterado.

## Contratos encontrados

| Entrada | Entradas reais | Saídas reais |
| --- | --- | --- |
| `src/python/navier_stokes.py` | `solve_navier_stokes(u0, v0, p0, grid, dt, re, n_steps)`; `prepare_navier_stokes` e `advance_step` permitem avanço por passo. `grid` vem de `create_grid(lx, ly, nx, ny)`. | Estado final `u, v, p, Hu_anterior, Hv_anterior, tempo, iteracao` e lista de diagnósticos para os passos `0..n_steps`. Campos `float64` de forma `(nx, ny)`; não há gravação de arquivos nessa API. |
| Casos Python | `experiments/solver/comum/passive_scalar_common.py`: `CASES` contém `caso1`, `caso2`, `caso3_001`, `caso3_01`, `caso4_001`, `caso4_01`; `prepare_case`, `time_schedule`, `simulate_case`, `run_case`. Taylor–Green é amostrado por `experiments/solver/validacao/valida_taylor_green.py:solucao_analitica`. | Os laços Python retêm estados/snapshots em memória. A exportação dos casos grava `configuracao*.json`, `diagnosticos*.csv` por passo e `campos*.npz` com tempos, coordenadas e `u,v,p,omega,chi` de forma `(n_snapshots,nx,ny)`. |
| `build/<perfil>/run_case.exe` | CLI: `run_case <caso.nml> <entrada.bin> <saida.bin>`. Namelist `&caso_fisico`: `caso` (1–4), `lx,ly,nx,ny,re,pe,dt,n_steps,psi0,u0,pj,rj,ax,lambda_x,n_snapshots,snapshot_steps`. Limite de 16 snapshots; passos entre 0 e `n_steps`. `entrada.bin` é argumento obrigatório, mas **não é lido**. | `saida.bin`: stream sem cabeçalho, `float64` em ordem Fortran; primeiro `records(21,0:n_steps)`, depois `snapshots(nx,ny,5,n_snapshots)` na ordem `u,v,p,omega,chi`. `stdout`: `stat N` e, se `N=0`, `tempo_solver_s T`. `stat` 1–8 discrimina falhas numéricas/entrada; erro de abertura/namelist usa `error stop 2`. |
| `build/<perfil>/run_component.exe` | CLI e stream equivalentes com `&componente`. Para Taylor–Green, `nome='solve_navier_stokes'`, `lx,ly,nx,ny,dt,re,n_steps`; `entrada.bin` contém `u0,v0,p0` amostrados em Python, cada qual `(nx,ny)`. | `saida.bin`: `u,v,p,hu,hv` e diagnósticos `(13,n_steps+1)`, todos `float64` em ordem Fortran. Apenas estado final e série escalar; `stdout` informa `stat` e tempo no sucesso. `run_thomas.exe` também é compilado, mas serve à validação do componente Thomas. |

Os campos são periódicos e escalonados: `u` em `(x_primary,y_secondary)`, `v` em `(x_secondary,y_primary)`, `p` nos centros `(x_secondary,y_secondary)`. A ponte `experiments/fortran/comum/ponte.py` escreve namelist ASCII e binário em diretório temporário, chama o executável por subprocesso e reconstrói os blocos pela forma conhecida. O binário não inclui metadados, coordenadas, endianness declarada nem marcador de conclusão próprio; o leitor precisa da configuração e deve esperar o processo terminar. O `.npz` Fortran dos casos é produzido posteriormente pela validação Python, não pelo executável.

## Snapshots e evidências

- `run_case` calcula os snapshots nos passos solicitados, mas acumula tudo em memória e executa **um único `write` após o laço**. `run_component` também grava apenas ao final. Não há frames, progresso por passo ou cancelamento controlado disponíveis durante a execução; `tempo_solver_s` só aparece no sucesso final. A saída existente sustenta replay de execução concluída, não visualização ao vivo.
- Os casos físicos possuem evidências em `experiments/solver/resultados/` (seis configurações, JSON/CSV/NPZ e figuras), validação Fortran em `experiments/fortran/resultados/casos_fisicos/`, Taylor–Green em `experiments/solver/registros/`, `experiments/fortran/resultados/taylor_green/` e execuções em `experiments/refinamento/resultados/execucoes/`. Há ainda registros de convergência e desempenho em `experiments/convergencia/` e `experiments/desempenho/`. As tolerâncias e limites pertencem aos validadores correspondentes; não são um contrato genérico da aplicação.
- Um `.npz` Python do caso 1 foi inspecionado: `requested_times`, `times`, quatro vetores de coordenadas e `u,v,p,omega,chi` de forma `(4,64,64)`. O `.npz` Fortran correspondente contém `steps`, `times` e os cinco campos, sem coordenadas. O `.npz` Taylor–Green de refinamento contém campos finais e `diagnosticos`.

## Execução pequena verificada

- Ambiente atual: Python 3.10.11, NumPy 2.2.6, Matplotlib 3.10.9; existem `build/release/run_case.exe` e `run_component.exe`.
- Pela função `ponte.executar`, `run_case` Release com caso 1 Kelvin–Helmholtz, malha 16×16, `dt=0.001`, 1 passo e snapshots `[0,1]` retornou `stat=0`, blocos `(21,2)` e `(16,16,5,2)`, com passos `0,1`. A mesma ponte com `run_component` Release, Taylor–Green 16×16, `Re=10`, `dt=0.001`, 1 passo e condições iniciais de `solucao_analitica` retornou estado `(16,16)` e diagnósticos `(2,13)`, passos `0,1`. Ambos usam arquivos temporários; não houve escrita nas evidências.
- Comando de build documentado, **não reexecutado nesta auditoria**: `cmake -S src/fortran -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release` e `cmake --build build/release`. Para reproduzir os ensaios curtos, usar `ponte.executar` com os parâmetros acima; o executável bruto exige namelist, arquivo de entrada e caminho de saída.

## Dependências e pendências

- A compilação requer GNU Fortran, CMake e Ninja. O núcleo liga o subconjunto FFTPACK incluído em `src/fortran/third_party/fftpack`; `CMakeLists.txt` não vincula FFTW/OpenMP. Para o aplicativo Python, `requirements.txt` declara NumPy e Matplotlib; `pywebview`, frontend e PyInstaller ainda não fazem parte das dependências verificadas.
- `objdump -p` dos dois executáveis Release mostrou dependência direta de `libgfortran-5.dll` e UCRT/Windows. `libgfortran-5.dll` depende de `libquadmath-0.dll`, `libgcc_s_seh-1.dll` e `libwinpthread-1.dll`, disponíveis no ambiente Strawberry atual. **Pendente:** testar o conjunto de DLLs e o runtime WebView2 em Windows x64 sem compilador/Python instalados; a presença local não comprova o bundle offline.
- **Lacuna de instrumentação:** para execução ao vivo serão necessários snapshots fechados/publicados durante o laço, metadados de passo/tempo e progresso observável, com saída opcional e validação de equivalência. Isso pertence a marco posterior e não foi implementado aqui. Taylor–Green em Fortran depende da amostragem inicial Python via `run_component`; `run_case` cobre apenas os casos físicos 1–4.
- **Próxima microtarefa:** somente após autorização, definir a ponte mínima do Marco 1 usando estes contratos e verificar o binário fora da árvore do repositório.

## Marco 1 — Shell e build

**Estado:** concluído como build de desenvolvimento `onedir`, em 11/12/2026; não é o release do Marco 9.

**Alterações:** `desktop/main.py` abre o frontend local em pywebview/WebView2; `desktop/backend/api.py` expõe apenas `get_capabilities()` e localiza o `run_case`. `--probe-fortran` executa um passo real do caso 1 e confere o tamanho do binário; `--probe-gui` verifica título e resposta da ponte. `desktop/frontend/` contém o shell React/TypeScript/Vite, com dependências fixadas em `package-lock.json`; `desktop/app.spec` inclui frontend, `run_case.exe` e quatro DLLs GNU no bundle. `desktop/requirements.txt` fixa pywebview e PyInstaller. `.gitignore` ignora `node_modules/`.

**Comandos e resultados:**

- Node portátil 26.13.0 baixado para `build/` e conferido pelo SHA-256 oficial `dcc60d59a0746999f99064a01c020445d54d84228c691cdbf25b49ac3b59150a`; npm 11.20.0. Ambiente Python: pywebview 6.2.1 e PyInstaller 6.22.3 instalados no `.venv`.
- Em `desktop/frontend/`: `npm install --no-audit --no-fund` e `npm run build` passaram; Vite 8.4.2 gerou `dist/index.html` e assets locais. O `npm` foi chamado pelo Node portátil de `build/tools/node-v26.13.0-win-x64/`.
- Na raiz: `.\\.venv\\Scripts\\python.exe -B -X utf8 desktop/main.py --probe-fortran` retornou `stat=0` e `20816` bytes; `Api().get_capabilities()` retornou ponte pronta e executável encontrado.
- Na raiz: `.\\.venv\\Scripts\\pyinstaller.exe --noconfirm --distpath build/desktop-dist --workpath build/desktop-work desktop/app.spec` concluiu. O build fica em `build/desktop-dist/NS-Sim/`.
- Uma cópia do diretório `NS-Sim` foi executada em `%TEMP%`, fora da árvore do repositório, com `PATH` contendo apenas Windows: `--probe-fortran` e `--probe-gui` terminaram com código 0. O probe gráfico confirmou `document.title = NS-Sim` e o texto `Ponte local conectada`. Repetido com proxy HTTP/HTTPS externo inválido: `--probe-gui` terminou com código 0. A conectividade física da máquina não foi desligada.

**Pendências:** o teste de release em outra máquina Windows x64, sem Python/compilador e sem rede física, pertence ao Marco 9. O WebView2 Runtime estava presente neste computador; sua distribuição offline ainda não foi testada. Este shell não executa simulações pela interface nem mostra resultados científicos; isso pertence aos marcos seguintes.

**Próxima microtarefa:** Marco 2 — layout compartilhado e navegação das cinco telas, após autorização.

## Marco 2 — Design System

**Estado:** concluído em 11/12/2026, limitado a layout, navegação, tema e estados vazios.

**Alterações:** `desktop/frontend/src/components/AppLayout.tsx` centraliza sidebar, cabeçalho, painel contextual recolhível e status real da ponte/executável; `EmptyState.tsx` reutiliza a apresentação de dados indisponíveis. `src/pages/Pages.tsx` define as cinco telas. `src/style.css` reúne tokens do tema escuro e adaptação de largura; `vite.config.ts` integra Tailwind. `main.tsx` mantém a consulta real a `get_capabilities()` e gerencia a navegação. O probe gráfico em `desktop/main.py` passou a localizar o status compartilhado e aguardar a ponte. `package.json`/`package-lock.json` fixam Tailwind 4.3.5, `@tailwindcss/vite` 4.3.5 e Lucide React 1.90.0. Nenhum dado experimental ou solver foi alterado.

**Comandos e resultados:**

- `npm install` com versões exatas e `npm run build` em `desktop/frontend/`: TypeScript e Vite passaram. O build emitiu apenas avisos sobre diretivas `use client` do Lucide, sem erro.
- Teste no pywebview/WebView2: navegação das cinco telas 5/5, ponte conectada, estados vazios presentes e painel contextual fechando/reabrindo. Em janelas 1440×900 e 1280×720, a largura do documento e da área central não excedeu seus contêineres (sem rolagem horizontal); o conteúdo vertical rola dentro da área central.
- Inspeção visual isolada por Edge headless: `build/m2-headless-1440x900.png` e `build/m2-headless-1280x720.png` mostram sidebar, cabeçalho, cartões e painel dentro das duas resoluções. São imagens da interface, não resultados científicos; ficam em `build/`, ignorado pelo Git.
- `.\\.venv\\Scripts\\pyinstaller.exe --noconfirm --distpath build/desktop-dist --workpath build/desktop-work desktop/app.spec`: saída 0. Cópia `onedir` em `%TEMP%`, fora do repositório: `--probe-gui` e `--probe-fortran` terminaram com código 0; o probe gráfico passou com proxy externo inválido e `PATH` limitado ao Windows.

**Pendências:** controles de simulação, campos, catálogo de validações, histórico e conteúdo acadêmico completo seguem seus marcos próprios. Não há modo apresentação nesta entrega. O teste de release em outra máquina permanece no Marco 9.

**Próxima microtarefa:** Marco 3 — integração Fortran ao vivo, somente após autorização.

## Marco 3 — Fortran ao vivo

**Estado:** concluído em 11/12/2026, limitado a Taylor–Green pequeno em Fortran.

**Alterações:** `src/fortran/navier_stokes.f90` aceita um escritor opcional de snapshots, chamado após o diagnóstico validado de cada passo; o caminho padrão permanece sem escrita intermediária. `src/fortran/app/run_component.f90` recebe `snapshot_dir` e `snapshot_stride` opcionais no namelist e grava, em cada passo selecionado, `u,v,p,omega,diagnosticos(13)` em `float64`/ordem Fortran. O marcador `frame_XXXXXXXX.ready` só é criado após fechar o binário. O passo 0 e o último são sempre publicados. Erro de escrita retorna `stat=9`.

`desktop/backend/solver_adapter.py` reutiliza `solucao_analitica` para a entrada e os operadores existentes para a prévia de vorticidade discreta. `simulation_manager.py` valida a configuração, cria diretório exclusivo em `%LOCALAPPDATA%/NS-Sim/runs`, executa `run_component` em processo separado, lê apenas frames com marcador, registra metadados/logs, informa progresso confirmado e cancela o processo. `api.py` expõe as operações à ponte. O frontend apresenta formulário mínimo, prévia real, mapa Plotly local, passo/tempo, estado, progresso e cancelamento; consulta a cada 300 ms e solicita só o frame mais recente. `app.spec` inclui `run_component` e as dependências Python usadas; `main.py` inclui probes de integração. Dependência Plotly fixada em `package-lock.json`.

**Comandos e resultados:**

- `cmake --build build/release --target run_component -v` e `cmake --build build/debug --target run_component`: ambos passaram.
- `ctest --test-dir build/release -R 'test_navier_stokes|test_taylor_green' --output-on-failure`: 2/2 passaram. `.\.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_taylor_green -v`: 20/20 passaram.
- `.\.venv\Scripts\python.exe -B -X utf8 -m unittest desktop.tests.test_live_fortran -v`: 4/4 passaram. Em 64×64, Re=10, Δt=0,01, 500 passos, um snapshot foi lido enquanto o processo ainda estava ativo; o resultado final instrumentado conferiu com o mesmo executável sem snapshots sob tolerância `64 × 500 × eps` para todos os valores. Testes separados confirmaram prévia contra a solução analítica, falha de processo e cancelamento.
- `npm run build` no frontend: TypeScript e Vite passaram; apenas avisos de tamanho do bundle Plotly e diretivas do Lucide. `desktop/main.py --probe-gui-live`: prévia, execução e mapa final no passo 100 apareceram no WebView2. PyInstaller `onedir` passou, e o probe gráfico do `NS-Sim.exe` empacotado terminou com código 0.

**Limites:** o gráfico mostra a vorticidade do frame real mais recente; não há controle temporal de replay nem comparação Python × Fortran nesta etapa. O build foi testado nesta máquina com WebView2 instalado; o ensaio final em Windows x64 limpo e sem rede pertence ao Marco 9. Os diretórios locais de execução ainda não constituem o histórico navegável do Marco 6.

**Próxima microtarefa:** Marco 4 — comparar Python × Fortran em instantes alinhados, somente após autorização.

## Marco 4 — Python × Fortran

**Estado:** concluído em 11/12/2026 para Taylor–Green e três configurações físicas oficiais suportadas.

**Alterações:** `desktop/backend/python_runner.py` executa, em processo separado, as rotinas Python validadas e publica `u,v,p,omega` por passo selecionado, com marcador após fechar cada frame. `comparison_manager.py` inicia os dois solvers com os mesmos parâmetros efetivos, só oferece passos presentes em ambos e recusa diferenças quando tempo, forma ou campo são incompatíveis. Taylor–Green usa o stream Fortran ao vivo do Marco 3; os casos físicos usam `run_case` e só liberam frames Fortran após o processo concluir. `solver_adapter.py` lê as configurações oficiais de `caso1`, `caso3_001` e `caso4_001`. `api.py` expõe as operações de comparação; `main.py` executa o subprocesso Python também no bundle e encerra processos ativos ao fechar a janela. `app.spec` inclui os três JSON de configuração e a calibração de tolerâncias.

Na tela **Simular**, a aba Python × Fortran mostra seleção de caso, campo (`u`, `v`, `p`, `omega`), instante alinhado, mapas Python/Fortran na mesma escala e mapa da diferença. Pressão é comparada após retirar a média de cada campo. Taylor–Green usa `64·max(1,passo)·eps`; os casos físicos usam o limite relativo registrado na calibração da trajetória, com `64·eps` em t=0. O resultado exibe erro máximo, erro relativo, limite e origem do critério, sem calcular diferença para frames incompatíveis.

**Comandos e resultados:**

- `.\.venv\Scripts\python.exe -B -X utf8 -m unittest desktop.tests.test_comparison -v`: 4/4 passaram. Os testes cobrem os quatro campos em todos os instantes oficiais de Kelvin–Helmholtz (caso 1), dipolo (caso 3) e colisão de dipolos (caso 4), além de Taylor–Green, tempo incompatível, falha Python e cancelamento dos dois processos.
- Regressão conjunta `python -m unittest desktop.tests.test_live_fortran desktop.tests.test_comparison -v`: 8/8 passaram. `ctest --test-dir build/release -R 'test_navier_stokes|test_taylor_green' --output-on-failure`: 2/2 passaram.
- `npm run build` em `desktop/frontend/`: TypeScript/Vite passaram, com os avisos já observados sobre tamanho do Plotly e diretivas do Lucide. `desktop/main.py --probe-gui-compare`: os três mapas, o frame final alinhado e o seletor de pressão passaram no WebView2.
- PyInstaller `onedir` passou. No `NS-Sim.exe` empacotado, `--probe-compare-physical`, `--probe-gui-compare` e a regressão `--probe-gui-live` terminaram com código 0.

**Limites:** somente `caso1`, `caso3_001` e `caso4_001` têm comparação física integrada; usam os parâmetros e instantes dos registros oficiais. `run_case` não publica snapshots intermediários durante sua execução, portanto a comparação física aguarda a conclusão Fortran. O escalar passivo `chi`, o catálogo de evidências, replay e histórico navegável não fazem parte deste marco. O teste em Windows x64 limpo permanece para o Marco 9.

**Próxima microtarefa:** Marco 5 — manifestos das validações anteriores, após autorização.

## Marco 6 — Histórico e replay

**Estado:** concluído em 11/12/2026 para execuções do aplicativo. O catálogo de validações foi integrado posteriormente no Marco 5.

**Alterações:** `desktop/backend/history_repository.py` lista execuções locais em `%LOCALAPPDATA%/NS-Sim/runs`, reabre frames concluídos a partir dos arquivos gravados, recupera registros interrompidos sem declará-los sucesso, exporta ZIP em `%LOCALAPPDATA%/NS-Sim/exports` e exclui somente após confirmação. O ZIP contém arquivos originais e `export_manifest.json` com caminhos relativos, tamanho e SHA-256. IDs e diretórios são validados; links/redirecionamentos são recusados antes de exportar ou excluir. `comparison_manager.py` persiste o estado das comparações e compartilha com o replay a mesma verificação de tempo, malha, pressão e tolerância. `simulation_manager.py` registra o estado em execução; `run_identity.py` guarda hash dos executáveis e commit/estado da árvore quando disponíveis. `api.py` expõe listagem, abertura, frame, exportação e exclusão.

`desktop/frontend/src/pages/HistoryPage.tsx` substitui o estado vazio da tela Histórico por lista, detalhes, replay de snapshots reais, seleção de campo/solver, play/pause, controle temporal, exportação e exclusão com confirmação. Falha, cancelamento e interrupção aparecem com seu estado e não oferecem replay como execução concluída. `main.py` inclui um probe gráfico do fluxo.

**Comandos e resultados:**

- `.\.venv\Scripts\python.exe -B -X utf8 -m unittest desktop.tests.test_history -v`: 4/4 passaram. Inclui reabertura em outro processo, replay Fortran e comparação física, igualdade dos bytes exportados com os originais, hashes SHA-256, exclusão confirmada e estados falho/cancelado/interrompido.
- Regressão `python -m unittest desktop.tests.test_live_fortran desktop.tests.test_comparison desktop.tests.test_history -v`: 12/12 passaram. `ctest --test-dir build/release -R 'test_navier_stokes|test_taylor_green' --output-on-failure`: 2/2 passaram.
- `npm run build` em `desktop/frontend/`: TypeScript/Vite passaram, com os avisos anteriores de tamanho do Plotly e diretivas do Lucide. `desktop/main.py --probe-gui-history`: lista, replay, playback, scrub, exportação e exclusão passaram no WebView2.
- PyInstaller `onedir` passou; no `NS-Sim.exe` empacotado, `--probe-gui-history` e a regressão `--probe-gui-compare` terminaram com código 0.

**Limites:** o histórico cobre apenas execuções locais do aplicativo; evidências e exportações de validações anteriores dependem do Marco 5. Replay é oferecido para execuções concluídas. O teste em Windows x64 limpo permanece para o Marco 9.

**Próxima microtarefa:** Marco 7 — conteúdo de Início e Sobre, somente após autorização.

## Marco 5 — Validações anteriores

**Estado:** concluído em 11/12/2026, com catálogo baseado somente em artefatos experimentais existentes.

**Alterações:** `desktop/validation_manifest.json` define oito fichas no esquema versionado do plano, cobrindo núcleo numérico, validação analítica, casos físicos, convergência e reprodutibilidade. Cada ficha aponta para fonte JSON/CSV/Markdown ou figura real, registra objetivo, método, parâmetros, critérios, métricas, limitações e configuração de reprodução quando disponível. `validation_repository.py` valida caminhos dentro da raiz, existência dos artefatos e métricas presentes no documento de origem; estados sem evidência permanecem `not_verified`. A API expõe listagem, detalhe e exportação ZIP da ficha com os artefatos reais. O bundle inclui o manifesto e os arquivos referenciados.

`ValidationsPage.tsx` substitui o estado vazio por catálogo, detalhe da ficha, métricas com origem, critérios, limitações, figura real e exportação. Não há números gerados pela interface; a ficha de auditoria final permanece `not_verified` porque o artefato não contém o campo `aprovado` declarado pelo manifesto.

**Comandos e resultados:**

- `.\.venv\Scripts\python.exe -B -X utf8 -m unittest desktop.tests.test_validations -v`: 3/3 passaram. Foram verificados oito registros, existência dos artefatos, figura em data URI, exportação e tratamento explícito de métrica ausente.
- Regressão `python -m unittest desktop.tests.test_validations desktop.tests.test_history desktop.tests.test_live_fortran desktop.tests.test_comparison -v`: 15/15 passaram. `ctest --test-dir build/release -R 'test_navier_stokes|test_taylor_green' --output-on-failure`: 2/2 passaram.
- `npm run build` em `desktop/frontend/`: TypeScript/Vite passaram, com os avisos anteriores do Plotly/Lucide. `desktop/main.py --probe-gui-validations`: catálogo, detalhe, status verificado, figura e exportação passaram no WebView2.
- PyInstaller `onedir` passou; o `NS-Sim.exe` empacotado terminou `--probe-gui-validations` com código 0.

**Limites:** a ficha é uma visão rastreável dos registros já produzidos; não reexecuta experimentos nem inventa métricas. O catálogo não substitui a análise acadêmica dos documentos. O teste em Windows x64 limpo permanece para o Marco 9.

**Próxima microtarefa:** Marco 7 — Início e Sobre, somente após autorização.

## Marco 7 — Início e Sobre

**Estado:** concluído em 11/12/2026, com conteúdo acadêmico e integridade derivados do projeto.

**Alterações:** `desktop/backend/about_repository.py` reúne título, método, referência acadêmica, versões reais do ambiente, executáveis localizados, manifesto de validações e estado da auditoria final. Campos de autoria, orientação e instituição permanecem explicitamente indisponíveis porque não constam dos arquivos integrados. `api.py` expõe `get_about()`.

`HomePage.tsx` substitui o estado vazio por resumo do TCC, fluxo didático dos módulos existentes (condição inicial → preditor → Poisson → projeção → diagnósticos), atalhos para Simular, Validações e Sobre, e disponibilidade dos casos. `AboutPage.tsx` mostra contexto acadêmico, método, referência confirmada, versões, ambiente, integridade dinâmica e limitações. Nenhum indicador usa número ilustrativo; a contagem de fichas vem do manifesto do Marco 5.

**Comandos e resultados:**

- `.\.venv\Scripts\python.exe -B -X utf8 -m unittest desktop.tests.test_about desktop.tests.test_validations desktop.tests.test_history desktop.tests.test_live_fortran desktop.tests.test_comparison -v`: 16/16 passaram.
- `ctest --test-dir build/release -R 'test_navier_stokes|test_taylor_green' --output-on-failure`: 2/2 passaram.
- `npm run build` em `desktop/frontend/`: TypeScript/Vite passaram, com os avisos anteriores de tamanho do Plotly e diretivas do Lucide.
- `desktop/main.py --probe-gui-home`: fluxo, atalhos, versões e integridade passaram no WebView2. PyInstaller `onedir` passou; `NS-Sim.exe --probe-gui-home` terminou com código 0.

**Limites:** autoria, orientação e instituição precisam ser adicionadas aos documentos do projeto para aparecerem no aplicativo. O fluxo é explicativo e não executa cálculos próprios. Modo apresentação, tela cheia e navegação temporal pertencem ao Marco 8.

**Próxima microtarefa:** Marco 8 — modo apresentação, somente após autorização.

## Marco 8 — Modo apresentação

**Estado:** concluído em 11/12/2026, limitado à moldura, tela cheia, gráficos expandidos e navegação entre snapshots já publicados.

**Alterações:** `AppLayout.tsx` ganhou o botão **Modo apresentação**. No modo, sidebar, cabeçalho e painel contextual são ocultados, e uma barra mínima mantém o nome da tela e **Sair da apresentação (Esc)**. A árvore React conserva as mesmas posições, portanto as páginas não são remontadas: execução, consultas e parâmetros permanecem. `main.tsx` controla o estado, trata Esc e encadeia as chamadas à ponte, porque o pywebview atende cada chamada em thread própria e "entrar/sair" rápidos podiam ser processados fora de ordem. `api.py` expõe `set_fullscreen(enabled)`, que só alterna a tela cheia da janela (com lock) e não acessa os gerenciadores de execução. `components/TimeNavigator.tsx` oferece anterior/próximo, controle deslizante e **Acompanhar ao vivo** sobre os passos já publicados, além do selo `Ao vivo` / `Reprodução` / `Prévia t=0`. Ele é usado em Simular (Fortran ao vivo) e na comparação Python × Fortran (instantes alinhados); o Histórico exibe o selo `Reprodução`. A navegação lê frames com `get_frame`/`get_comparison_frame` e não interage com o processo do solver. `style.css` expande os mapas no modo. `main.py` inclui `--probe-gui-presentation`, e os seletores dos probes de comparação passaram a ignorar o selo. Nenhum solver, parâmetro padrão ou evidência foi alterado.

**Comandos e resultados:**

- `npm run build` em `desktop/frontend/`: TypeScript/Vite passaram, com os avisos anteriores do Lucide e do tamanho do Plotly.
- `.\.venv\Scripts\python.exe -B -X utf8 -m unittest desktop.tests.test_presentation desktop.tests.test_about desktop.tests.test_validations desktop.tests.test_history desktop.tests.test_live_fortran desktop.tests.test_comparison`: 18/18 passaram. `test_presentation` confirma que a tela cheia só alterna na mudança, falha explicitamente sem janela e não altera os registros de execução.
- `ctest --test-dir build/release -R 'test_navier_stokes|test_taylor_green' --output-on-failure`: 2/2 passaram.
- Ensaio `desktop/main.py --probe-gui-presentation`: Taylor–Green 64×64, Re=10, Δt=0,01, 500 passos, snapshot a cada 25. O modo foi ativado durante a execução, e o probe confirmou moldura oculta, tela cheia ativa, selo `Ao vivo` com o processo ainda em andamento, conclusão em 500/500, selo `Reprodução` após o término, navegação até o passo 0, saída por Esc e saída pelo botão com o estado da visualização preservado. Com a janela ainda aberta, uma execução de referência sem interface com a mesma configuração produziu os mesmos 21 passos de snapshot e vorticidade final idêntica (`==`, mesmo executável). Após a correção da ordem das chamadas, 5/5 ensaios que passaram da abertura inicial terminaram com sucesso.
- Regressão gráfica na árvore: `--probe-gui`, `--probe-gui-live`, `--probe-gui-compare`, `--probe-gui-history`, `--probe-gui-validations` e `--probe-gui-home` terminaram com código 0, este último na repetição (ver pendências).
- PyInstaller `onedir` passou. Cópia em `%TEMP%\ns-sim-m8`, com `PATH` limitado ao Windows: `--probe-gui-presentation` (mesmo resultado de equivalência), `--probe-gui-home`, `--probe-gui-live`, `--probe-gui-history` e `--probe-gui-compare` terminaram com código 0, este último na repetição.

**Limites e pendências:** o Esc foi verificado por evento de teclado despachado na página; a tecla física em tela cheia não foi acionada por automação. A física da comparação continua a liberar frames Fortran somente após o fim de `run_case`. Em cerca de 25 aberturas da janela, 4 falharam na checagem inicial comum a todos os probes: `bridge-status` não apareceu em 10 s. Uma delas travou ao fechar a janela e o processo foi encerrado manualmente. Repetições do mesmo probe passaram. A causa não foi isolada, e não há como afirmar se a falha antecede este marco. Isso deve ser investigado no Marco 9, porque afeta a robustez da abertura do aplicativo distribuído. O teste em Windows x64 limpo e sem rede permanece no Marco 9.

**Próxima microtarefa:** Marco 9 — release offline, começando por diagnosticar a falha intermitente de abertura, somente após autorização.

## Marco 9 — Release offline

**Estado:** pacote release gerado e verificado nesta máquina em 11/12/2026. O critério de teste em outro Windows x64, sem rede e sem Python/compilador, **ainda não foi cumprido**: não há máquina limpa nem Windows Sandbox disponível neste ambiente (o recurso não está instalado e exigiria administrador e reinicialização). O marco só deve ser dado como aceito após o ensaio descrito abaixo.

**Falha intermitente de abertura (pendência do Marco 8):** o diagnóstico acrescentado à checagem inicial dos probes registra estado do documento, raiz React e recursos carregados. Em 30 aberturas do código-fonte houve 2 falhas, com duas causas distintas:

1. Raiz React vazia, com JS/CSS carregados (HTTP 200). O pywebview cria `window.pywebview` com `api` vazio e só depois injeta os métodos e dispara `pywebviewready` (`webview/js/api.js` e `finish.js`). As seis páginas testavam apenas `window.pywebview`; se montassem nesse intervalo, `api.<método>` era `undefined`, o `TypeError` no efeito fazia o React 19 desmontar a árvore. Correção: `onBridgeReady` em `frontend/src/services/bridge.ts` testa a existência do método antes de chamar e, se faltar, aguarda `pywebviewready`. É usada em `main.tsx`, Início, Sobre, Validações, Histórico e na comparação.
2. Página de erro do Chromium (`chrome-error://chromewebdata/`). O servidor HTTP local do pywebview sorteia a porta, inicia `bottle.run` em uma thread e devolve o endereço sem aguardar o bind (`webview/http.py`); se o WebView2 navegar antes, a conexão é recusada. Correção em `main.py`: `ensure_local_page`, executada em toda abertura (não só nos probes), detecta a página de erro, aguarda o servidor responder (sem proxies do ambiente) e navega de novo, até três tentativas. O pywebview não foi modificado.

Verificação determinística (script descartável): janela apontada para uma porta cujo servidor só sobe 3 s depois começou em `chrome-error`, foi recarregada uma vez e terminou com título `NS-Sim` e raiz React montada, mesmo sem `js_api` registrada. Depois das correções: 0/30 falhas no código-fonte (antes, 2/30) e 0/30 no executável empacotado com `PATH` restrito ao Windows e proxy HTTP/HTTPS inválido.

**Alterações:** `bridge.ts` e as seis páginas (prontidão da ponte); `main.py` (`ensure_local_page`, diagnóstico da abertura nos probes); `app.spec` copia `LEIAME.md` e `LICENCAS-TERCEIROS.md` para a raiz do pacote. `LEIAME.md` traz requisitos, execução, autoverificação com `start /wait` e limites. `LICENCAS-TERCEIROS.md` lista versões e licenças declaradas nos metadados instalados; `clr_loader` e `libwinpthread-1.dll` ficaram como **não verificadas**, e `libquadmath` tem termos mistos a conferir no `COPYING.LIB` do GCC. Nenhum solver, parâmetro ou evidência foi alterado.

**Comandos e resultados:**

- `cmake --build build/release`: passou. `ctest --test-dir build/release --output-on-failure`: 14/14 passaram.
- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests`: 360/360 passaram em 111 s. Testes desktop (`test_presentation`, `test_about`, `test_validations`, `test_history`, `test_live_fortran`, `test_comparison`): 18/18 passaram. `git status` não mostrou alteração em `experiments/` nem `figures/` depois da regressão.
- `npm run build`: TypeScript/Vite passaram, com os avisos anteriores do Lucide e do tamanho do Plotly.
- PyInstaller `onedir`: passou; `run_case.exe` e `run_component.exe` do pacote têm o mesmo SHA-256 dos recém-compilados em `build/release`. Pacote de 102 MB; `build/release-package/NS-Sim-release.zip` com 44,6 MB e SHA-256 `594f2006887ddbcd5b1b9cf9742a59903d2ddb641f48bf46e48af22a0657d781` em `SHA256.txt` (artefatos em `build/`, fora do Git).
- O ZIP foi extraído com `Expand-Archive` em `%TEMP%\ns-sim-m9` e o hash conferido com `Get-FileHash`. Pelo `cmd`, com `start /wait`, `PATH` restrito ao Windows e proxy inválido: `--probe-fortran`, `--probe-compare-physical` (dipolo `caso3_001`, u, v, p e ω no instante final dentro da tolerância calibrada), `--probe-gui`, `--probe-gui-presentation`, `--probe-gui-live`, `--probe-gui-compare`, `--probe-gui-history`, `--probe-gui-validations` e `--probe-gui-home` terminaram com código 0. Argumento inválido retornou 1, confirmando que o procedimento do `LEIAME.md` denuncia falhas.
- Verificação estática de `frontend/dist`: não há script, folha de estilo ou fonte remota. As URLs presentes no bundle do Plotly pertencem a traços de mapa, topojson e mensagens de erro não usados pelos mapas de calor.

**Pendências:**

- **Ensaio em máquina limpa (critério de aceite):** em outro Windows x64 sem Python, Node e compilador, com a rede desligada fisicamente, conferir o SHA-256 do ZIP, extrair, abrir `NS-Sim.exe`, executar a sequência de autoverificação do `LEIAME.md` e um ensaio manual de demonstração (Simular → executar → modo apresentação → navegação temporal → Esc; comparação Python × Fortran; Histórico; Validações). Registrar versão do Windows, presença do WebView2 e resultados aqui.
- O WebView2 Runtime não está no pacote. A Microsoft o distribui como redistribuível, inclusive em instalador *standalone* offline; se a máquina da banca não o tiver, o instalador precisa ser obtido previamente.
- A rede física desta máquina não foi desligada; a ausência de dependência remota foi verificada por proxy inválido e inspeção estática.
- O executável não é assinado; o SmartScreen pode alertar.

**Próxima microtarefa:** ensaio em máquina Windows x64 limpa e registro do resultado, a cargo do usuário; depois, encerramento formal do Marco 9.

## Ajuste pós-Marco 9 — Tela Início (referência 1-inicio)

**Estado:** concluído em 11/12/2026, com execução local pelo código-fonte (`.\.venv\Scripts\python.exe -B -X utf8 desktop\main.py`, após `npm run build` em `desktop/frontend/`), sem PyInstaller.

**Alterações:** a tela Início segue a referência `ui-reference/1-inicio`, sem o painel lateral "Status & Resumo Técnico". `main.tsx` não passa contexto ao Início, e `AppLayout.tsx` oculta o painel e o botão de alternância nas telas sem contexto. O cabeçalho ganhou o selo "Tela — descrição"; no Início, ele mostra título, subtítulo, **Ir para Simular** e **Explorar Validações**, com **Modo apresentação** acima. `HomePage.tsx` traz o fluxograma em cinco etapas, fiel aos passos (A)–(E) da subseção 3.3 da monografia (malha escalonada em SVG esquemático; AB2; preditor CN/ADI; Poisson FFT2; projeção e pressão incremental), e três cartões de caso com miniaturas de **dados reais**, fornecidas por `solver_adapter.home_cases()` e `api.get_home_cases()`. As miniaturas são: Taylor–Green analítico em t = 0 (64²); Kelvin–Helmholtz caso 1 em t = 1,05; colisão de dipolos `caso4_001` (ψ₀ = 0,01) em t = 2,054, lidos dos `.npz` registrados. Cada cartão indica sua origem. **Carregar Caso** abre o Fortran ao vivo (Taylor–Green) ou a comparação Python × Fortran com o caso selecionado. Os números ilustrativos da imagem de referência (speedup, tolerância, Re = 2000, erro L₂) não foram reproduzidos. O rodapé lateral mostra "Offline · execução local", o estado da ponte e o indicador do executável Fortran.

**Correção de convenção de cores:** a escala `RdBu` embutida no Plotly vai de azul (mínimo) a vermelho, com centro cinza. Com `reversescale: true`, usado desde o Marco 3, ω positivo aparecia **azul**, o contrário das figuras do TCC. `components/colorscale.ts` define a RdBu do ColorBrewer (negativo azul, zero branco, positivo vermelho), usada por `VorticityPlot` e `FieldThumbnail`. Nenhum dado mudou; só a cor associada ao sinal.

**Comandos e resultados:**

- `npm run build`: TypeScript/Vite passaram, com os avisos anteriores.
- Testes desktop (`test_presentation`, `test_about`, `test_validations`, `test_history`, `test_live_fortran`, `test_comparison`): todos passaram; `test_about` ganhou a verificação das miniaturas reais.
- `desktop/main.py --probe-gui-home`: título, cinco etapas, ausência do painel, três miniaturas e **Carregar Caso** de Kelvin–Helmholtz abrindo a comparação com `caso1` passaram. Regressão `--probe-gui`, `--probe-gui-live`, `--probe-gui-compare`, `--probe-gui-history`, `--probe-gui-validations` e `--probe-gui-presentation`: código 0.
- Inspeção visual pelo Edge headless, com ponte simulada devolvendo os dados reais do backend, em 1440×900 e 1280×720: sem rolagem horizontal. Corrigido o encolhimento do cabeçalho em 1280×720 (`flex-shrink: 0`).

**Pendências:** o `app.spec` ainda não inclui os `.npz` usados nas miniaturas; um novo pacote mostraria "Evidência indisponível" nesses dois cartões até que sejam adicionados. Os demais painéis laterais (Simular, Validações, Histórico, Sobre) foram mantidos.

## Ajuste — Execução sem build (`--dev`)

**Estado:** concluído em 11/12/2026.

**Alterações:** `desktop/dev_server.py` reaproveita um Vite já ativo em `http://127.0.0.1:5173/` ou o inicia com o Node do PATH ou, na falta dele, com o Node portátil de `build/tools/node-v26.13.0-win-x64/`. Em seguida aguarda a resposta (sem proxies do ambiente) e o encerra ao sair. `main.py --dev` abre a janela do pywebview nesse endereço, com a mesma ponte `js_api`; a opção se combina com os probes (`--dev --probe-gui-home`) e é recusada no executável empacotado. `package.json` ganhou `npm run dev` com o mesmo host e porta. O pacote continua usando `frontend/dist`.

**Uso:** `.\.venv\Scripts\python.exe -B -X utf8 desktop\main.py --dev`. Alterações no React aparecem na janela ao salvar.

**Comandos e resultados:** `main.py --dev --probe-gui-home` e `main.py --dev --probe-gui-presentation` terminaram com código 0. O Vite 8.4.2 ficou pronto em cerca de 0,4 s, e nenhum processo `node` restou após o encerramento (0 antes, 0 depois). O HTML servido referencia `src/main.tsx` e `@vite/client`, e não `assets/index-*.js`.

## Ajuste — Fluxograma da referência e GIFs nos casos

**Estado:** concluído em 11/12/2026, a pedido do usuário.

**Alterações:** o fluxograma do Início reproduz as equações e legendas da referência `1-inicio`, na forma contínua e didática. Malha escalonada (u<sub>i+1/2,j</sub>, v<sub>i,j+1/2</sub>, p<sub>i,j</sub>; conservação de massa); ∂**u**/∂t + (**u**·∇)**u** = ν∇²**u** (Adams–Bashforth / Crank–Nicolson); preditor **u*** = **u**ⁿ + Δt[−(**u**·∇)**u** + ν∇²**u**]; ∇²p = (1/Δt)∇·**u*** ("Resolução por FFT / ADI"); **u**ⁿ⁺¹ = **u*** − Δt∇p. Frações empilhadas em HTML/CSS, sem nova dependência. Os cartões de Kelvin–Helmholtz e da colisão de dipolos exibem os GIFs de vorticidade gerados na etapa 9 (`caso1_kelvin_helmholtz/figuras/evolucao_vorticidade.gif` e `caso4_colisao/figuras/evolucao_vorticidade_psi001.gif`), enviados como data URI por `home_cases()` e guardados em cache na sessão do frontend. Não existe GIF de Taylor–Green nos experimentos; o cartão mantém a miniatura analítica real e o declara.

**Diferenças em relação à formulação implementada (seção 3.3 da monografia), mantidas por decisão do usuário:** o fluxograma da referência usa p na equação de Poisson e na correção, enquanto o código resolve o potencial φ e atualiza a pressão de forma incremental (p<sup>n+1</sup> = p<sup>n</sup> + φ − αΔ<sub>h</sub>φ). O preditor aparece explícito, mas o código usa Crank–Nicolson por ADI na difusão. A legenda "FFT / ADI" do Poisson mistura etapas: no solver integrado, o Poisson usa FFT2, e o ADI pertence ao preditor. A viscosidade aparece como ν, e não 1/Re na forma adimensional.

**Comandos e resultados:** `npm run build` passou. `test_about` passou, verificando os data URIs dos GIFs. `main.py --probe-gui-home` e `main.py --dev --probe-gui-home` terminaram com código 0, exigindo a miniatura de Taylor–Green e 2 GIFs decodificados (`naturalWidth > 0`). Inspeção no Edge headless em 1440×900 com os dados reais.

**Pendência:** o `app.spec` ainda não inclui os GIFs nem os `.npz`.

## Ajuste — GIF de Taylor–Green no Início

- [DECISÃO DE IMPLEMENTAÇÃO] Novo script `experiments/solver/simulacao/anima_taylor_green.py`: simula Taylor–Green com a configuração da evolução validada em `valida_taylor_green` (malha 64², Re = 10, Δt = 0,01, 1000 passos, quadro a cada 20 passos) e grava `experiments/solver/resultados/taylor_green/figuras/evolucao_vorticidade.gif` no estilo dos GIFs da etapa 9 (`jet`, 41 níveis, escala fixa, 10 fps, 150 dpi), além de `configuracao.json`.
- [RESULTADO EXPERIMENTAL] 51 quadros, t de 0 a 10; erro máximo de ω em relação à solução analítica 8,03×10⁻⁴; max|ω| de 1,9992 para 0,2710 (analítico 2e⁻² ≈ 0,2707). Execução em cerca de 27 s.
- `home_cases()` passa a usar esse GIF no cartão de Taylor–Green; sem o arquivo, volta à condição inicial analítica.
- Validação: `desktop.tests.test_about` (2/2) e `--dev --probe-gui-home`, que agora exige os 3 GIFs carregados, passaram.

## Ajuste — GIFs proporcionais e escalar passivo nos casos físicos

- Os cartões de Kelvin–Helmholtz e da colisão de dipolos usam `evolucao_escalar_passivo{sufixo}.gif`, a pedido do usuário, por ser a melhor leitura visual; sem esse arquivo, voltam ao GIF de vorticidade. Taylor–Green segue com a vorticidade, porque não tem escalar passivo.
- CSS: o quadro do cartão corta o excedente e o GIF tem altura fixa de 184 px com `object-fit: contain`, mantendo a proporção sem ultrapassar o texto.
- Validação: `desktop.tests.test_about` e `--dev --probe-gui-home` passaram; renderização conferida em 1440×900.

## Ajuste — Colisão ψ₀ = 0,1 e escalar passivo em Taylor–Green

- [DECISÃO DE IMPLEMENTAÇÃO] A pedido do usuário, o cartão da colisão de dipolos usa o caso 4B (`caso4_01`, ψ₀ = 0,1), com o rótulo "hipótese", como na monografia; o GIF é `evolucao_escalar_passivo_psi01.gif`. Para manter "Carregar Caso" coerente, `caso4_01` entrou em `PHYSICAL_CASES` e na lista da comparação; ele já tinha configuração oficial e limite calibrado em `calibracao_trajetoria.json`. O caso 4A continua disponível na comparação.
- `anima_taylor_green.py` passou a transportar o escalar passivo (AB2/CN-ADI de `passive_scalar.py`, Pe = 1000) a partir da faixa central de `vortex_dipole_scalar`, uma condição de visualização sem referência no livro, e grava `evolucao_escalar_passivo.gif` no desenho de `plot_evolution`. O cartão de Taylor–Green usa esse GIF.
- [RESULTADO EXPERIMENTAL] Deriva máxima de massa de χ igual a 3,6×10⁻¹⁵. No fim, χ fica entre −0,147 e 1,238, fora da faixa inicial [0, 1]. Os resultados hidrodinâmicos não mudaram (erro máximo de ω de 8,03×10⁻⁴).
- [INTERPRETAÇÃO] As ondulações e os excessos de χ são oscilações dispersivas do fluxo centrado aplicado a uma faixa descontínua com Pe = 1000 em 64², o mesmo esquema dos casos físicos. Nenhum valor foi cortado.
- Validação: 19/19 testes do desktop (inclui a comparação Python × Fortran de `caso4_01` dentro da tolerância) e `--dev --probe-gui-home`.
- Ajuste posterior: o GIF do escalar de Taylor–Green passou de 100 para 150 dpi (675×675 px, cerca de 7 MB), porque ficava borrado ao ser reduzido no cartão. Os números da simulação não mudaram.
- Ajuste posterior: a pedido do usuário ("melhor resolução"), o GIF do escalar de Taylor–Green passou para 300 dpi (1350×1350 px, 21 MB). O teste do Início passou em cerca de 15 s, contra cerca de 10 s antes. A simulação tem 64² pontos, então resolução maior só deixa contornos e texto mais nítidos, sem acrescentar informação.

## Ajuste — Péclet do escalar em Taylor–Green

- [DERIVAÇÃO] Os casos físicos usam Pe = 1000 com 64 células em domínios de comprimento 1 (dipolos) ou altura 1 (Kelvin–Helmholtz). O Péclet de malha U·Δx·Pe fica em ≈ 15,6. O domínio de Taylor–Green mede 2π: com Pe = 1000, esse número subia para ≈ 98, e o fluxo centrado deixava ondulações dispersivas em todo o campo (χ entre −0,147 e 1,238 no fim).
- [DECISÃO DE IMPLEMENTAÇÃO] `anima_taylor_green.py` usa Pe = 1000/(2π) ≈ 159, que preserva o Péclet de malha dos casos físicos. A condição inicial, a malha e o esquema não mudaram.
- [RESULTADO EXPERIMENTAL] A deriva máxima de massa de χ foi zero. No fim, χ fica em [9,4×10⁻⁵; 0,986]. Há excesso transitório no início (mínimo −0,253 e máximo 1,271 na faixa abrupta), da mesma ordem do caso 4B (−0,244 e 1,151). O erro de ω não mudou (8,03×10⁻⁴).
- Conferi os quadros t = 0; 1,2; 3; 6 e 10: restam ondulações leves só no início, e o campo fica limpo a partir de t ≈ 3. O teste `--dev --probe-gui-home` passou.

## Ajuste — Passo 1 do fluxograma: célula escalonada e divergência discreta

- A pedido do usuário, a legenda do passo 1 trocou a continuidade contínua por div_h(u, v)_{i,j} = (u_{i+1,j} − u_{i,j})/Δx + (v_{i,j+1} − v_{i,j})/Δy = 0. É a mesma expressão de `eq:operadores-escalonados` (seção 3.3) e de `operators.divergence`.
- O desenho da malha passou a ser uma célula (i, j) rotulada, com y para cima: p_{i,j} no centro, u_{i,j} e u_{i+1,j} nas faces oeste e leste, v_{i,j} e v_{i,j+1} nas faces sul e norte, como em `grid.py` (u em (x_i, y_{j+1/2}), v em (x_{i+1/2}, y_j)).
- Validação: build Vite e renderização do Início conferida.
