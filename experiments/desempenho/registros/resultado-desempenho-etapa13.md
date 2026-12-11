# Resultado da etapa 13 — Desempenho computacional

Registro técnico das microetapas 13.1 a 13.8. Os valores vêm de
`experiments/desempenho/resultados/` (`medicoes_brutas.csv`,
`estatisticas.csv`, `comparacao.csv`, `escalabilidade.csv`,
`equivalencia.csv`, `desempenho.json`, `tabelas_desempenho.md` e `perfil/`).
As tabelas completas estão em
[tabelas_desempenho.md](../resultados/tabelas_desempenho.md); aqui ficam o
protocolo, as decisões e os resultados que sustentam a interpretação.

## 13.1 — Auditoria e planejamento

[RESULTADO EXPERIMENTAL] Situação encontrada:

- as etapas 10–12 já tinham executado todas as configurações pedidas, com
  parâmetros gravados em `experiments/refinamento/resultados/execucoes/`;
- os tempos da etapa 11 eram preliminares: incluíam trabalhos diferentes nas
  duas linguagens (cálculo dos erros e amostragem inicial no processo Python,
  posição dos núcleos e 80 quadros de animação só no Python) e parte das
  execuções correu em dois processos simultâneos. A memória não fora medida;
- o Fortran não tinha medida interna de tempo. `run_case` (KH e dipolo) e
  `run_component`, no ramo `solve_navier_stokes` (Taylor–Green), só imprimiam
  `stat`;
- o solver Python não usa BLAS/LAPACK: só operações elementares do NumPy e
  `numpy.fft` (pocketfft). O Fortran usa o fftpack de terceiros e é serial.

[DECISÃO DE IMPLEMENTAÇÃO] Plano: medir processos novos e independentes nas
duas linguagens, com as mesmas configurações da etapa 11, uma fronteira de
"tempo do solver" idêntica e medição externa do tempo total, da CPU e da
memória. A equivalência numérica de cada configuração medida é verificada
contra a outra linguagem e contra a etapa 11.

## 13.2 — Protocolo e ambiente computacional

[DECISÃO DE IMPLEMENTAÇÃO] Configurações (`comum/protocolo.py`):

| Caso | Malhas | $\delta t$ | Passos (tempo físico) |
| --- | --- | --- | --- |
| Taylor–Green, $Re=10$ | 16–256 | $1/160$ (16–128), $1/320$ (256) | 160 (320 em $256^2$), até $t=1$ |
| Kelvin–Helmholtz, caso 1 | 16–64 | $1{,}25\times10^{-3}$ | 840 (instantes armazenados da etapa 11) |
| Dipolo, $\psi_0=0{,}1$ | 32–256 | $1{,}278\times10^{-3}$ | 1607 |

- Dois cenários: **tempo físico** (a integração completa da etapa 11) e
  **passos fixos** (100 passos com o mesmo $\delta t$, um instante armazenado).
- O KH fica em 16–64 porque o Python recusa a condição inicial a partir de
  $128^2$ pelo critério de divergência da etapa 9, que não foi alterado.
- Os parâmetros são lidos dos registros JSON da etapa 11. Assim, a saída do
  cenário de tempo físico pode ser comparada bit a bit com a gravada.
- 3 aquecimentos e 10 medições por linguagem e configuração. A ordem dos pares
  alterna: Python–Fortran nas repetições pares e Fortran–Python nas ímpares.
  As execuções são sequenciais e não houve redução de repetições.
- Execução serial: `OMP_NUM_THREADS = OPENBLAS_NUM_THREADS = MKL_NUM_THREADS = 1`
  e `PYTHONHASHSEED=0`.
- Um caso **base** mede o custo fixo de cada processo. No Python, ele importa os
  módulos dos casos físicos e termina. No Fortran, `run_case` recebe um namelist
  recusado logo após a leitura (`stat 1`).

[RESULTADO EXPERIMENTAL] Ambiente (`resultados/ambiente.json`, sessão
`20261210T112006`):

- Intel Xeon E3-1225 v5 a 3,30 GHz, 4 núcleos e 4 threads, L2 de 1 MiB e L3 de
  8 MiB; 31,93 GiB de RAM;
- Windows 11 Pro 10.0.26200, plano de energia "Equilibrado";
- Python 3.10.11 e NumPy 2.2.6 (FFT pocketfft embutida). O OpenBLAS do NumPy
  não é usado pelo solver;
- GNU Fortran 13.2.0 (MinGW-W64 UCRT, Strawberry), CMake 3.29.2, Ninja 1.12.0;
  perfil Release com `-std=f2008 -O3`. O fftpack (commit 0fffe7c) é compilado
  com `-std=f2018 -w -O3`. Sem `-ffast-math`, OpenMP ou FFTW;
- `libgfortran-5.dll` e UCRT são dinâmicas;
- código: commit `b0270f9` mais as alterações não commitadas em `src/fortran/`
  (`CMakeLists.txt`, `app/run_case.f90`, `app/run_component.f90` e
  `initial_conditions.f90`), registradas em `ambiente.json`.

[DECISÃO DE IMPLEMENTAÇÃO] Interpretador medido: no Windows, o `python.exe` do
venv é um lançador que inicia o interpretador base como processo filho. Medir
o lançador daria cerca de 5 MiB e 0,03 s de CPU. Os processos medidos chamam
o interpretador base (`sys._base_executable`) com `__PYVENV_LAUNCHER__`
apontando para o venv, como faz o próprio lançador. Os dois interpretadores
listam os mesmos pacotes e versões (NumPy 2.2.6 de `.venv\lib\site-packages`).

[RESULTADO EXPERIMENTAL] Todas as 650 linhas de `medicoes_brutas.csv` são da
sessão `20261210T112006`. Ela começou às 11:20:05, depois da correção
(`protocolo.py` gravado às 11:19:53). Os valores afetados pelo lançador só
apareceram no teste preliminar em diretório temporário e nunca foram gravados.
Nenhuma medição foi invalidada ou repetida. O menor pico residente do Python
registrado é 24,5 MiB.

## 13.3 — Automatização

[DECISÃO DE IMPLEMENTAÇÃO] Componentes:

- `execucao/executa_python.py` — processo Python medido:
  - Taylor–Green: lê $u_0$, $v_0$, $p_0$ gravados pelo orquestrador e cronometra
    `solve_navier_stokes`, como o `run_component`;
  - casos físicos: constrói a condição inicial com `psc.prepare_case` e
    cronometra preparação e laço de `psc.simulate_case`, sem o rastreamento dos
    núcleos e sem os quadros de animação, que o `run_case` não faz;
  - as saídas têm o mesmo leiaute binário das saídas Fortran.
- `comum/medicao.py` — medição externa:
  - `perf_counter` em torno de `Popen`/`communicate`;
  - após o término, `GetProcessMemoryInfo` (PeakWorkingSetSize,
    PeakPagefileUsage, PageFaultCount) e `GetProcessTimes`;
  - nenhuma amostragem durante a execução.
- `benchmarks/executa_benchmarks.py` — orquestrador:
  - grava cada execução, de aquecimento ou de medição, em
    `medicoes_brutas.csv` assim que ela termina;
  - na retomada, refaz os aquecimentos e só as medições que faltam;
  - compara as saídas do último aquecimento entre as linguagens e com a
    etapa 11 (`equivalencia.csv`).

[DECISÃO DE IMPLEMENTAÇÃO] Instrumentação dos executáveis Fortran. Os drivers
`run_case.f90` e `run_component.f90` (ramo `solve_navier_stokes`) receberam
duas chamadas a `system_clock` (contador `int64`) e uma linha
`tempo_solver_s T` na saída padrão. Nenhum módulo numérico foi alterado.

- Fronteira do solver:
  - `run_case` (e o Python): de `solve_navier_stokes(..., 0)` até o fim do
    laço, o que inclui a preparação do ADI e do Poisson, o avanço do escalar e
    os diagnósticos por passo, sem a condição inicial e sem a escrita;
  - Taylor–Green: a chamada `solve_navier_stokes(..., n)`;
  - o Python usa `time.perf_counter` nos mesmos pontos.
- Só os dois executáveis foram religados. `libns_fortran.a` não foi recompilada:
  o arquivo é de 09:39, anterior à etapa, e os `.f90` do núcleo não foram
  modificados.
- No tempo físico, as saídas Fortran e Python das 12 configurações são
  idênticas bit a bit às da etapa 11: campos e registros, 50 de 50
  comparações de campo.

## 13.4 — Tempo

[RESULTADO EXPERIMENTAL] Medianas de 10 repetições (T em s; S = speedup do
solver; mín–máx das razões por par):

| Caso | N | Tempo físico: T_py / T_f solver | S solver | Passos fixos: ms/passo py / f | S solver |
| --- | --- | --- | --- | --- | --- |
| TG | 16 | 0,265 / 0,0090 | 29,4 (27,0–42,9) | 1,97 / 0,059 | 33,5 |
| TG | 32 | 0,358 / 0,033 | 11,0 (10,3–11,7) | 2,92 / 0,23 | 12,5 |
| TG | 64 | 0,594 / 0,264 | 2,25 (2,14–2,39) | 4,50 / 1,90 | 2,37 |
| TG | 128 | 1,566 / 0,919 | 1,70 (1,67–1,84) | 12,3 / 6,6 | 1,85 |
| TG | 256 | 10,61 / 7,94 | 1,34 (0,98–1,51) | 35,3 / 25,6 | 1,38 |
| KH | 16 | 2,022 / 0,067 | 30,0 (10,0–32,7) | 2,60 / 0,088 | 29,4 |
| KH | 32 | 3,062 / 0,272 | 11,3 (9,6–13,7) | 3,49 / 0,33 | 10,6 |
| KH | 64 | 4,746 / 1,195 | 3,97 (3,65–4,77) | 5,40 / 2,25 | 2,41 |
| Dipolo | 32 | 6,589 / 0,607 | 10,9 (9,9–12,7) | 3,19 / 0,31 | 10,3 |
| Dipolo | 64 | 10,58 / 2,479 | 4,27 (3,68–4,88) | 5,42 / 2,25 | 2,41 |
| Dipolo | 128 | 26,93 / 12,85 | 2,10 (1,66–2,46) | 15,5 / 9,0 | 1,72 |
| Dipolo | 256 | 72,60 / 50,79 | 1,43 (1,32–1,51) | 41,4 / 31,0 | 1,34 |

[RESULTADO EXPERIMENTAL] Tempo total do processo:

- custo fixo (caso base): 0,370 s no Python e 0,028 s no Fortran;
- fração do tempo total fora do solver: no Python, de 0,55 (TG $16^2$) a
  0,011 (dipolo $256^2$); no Fortran, de 0,75 a 0,0013;
- speedup do tempo total no tempo físico: 16,5 (TG $16^2$) e 24,7 (KH $16^2$),
  caindo para 1,37 (TG $256^2$) e 1,44 (dipolo $256^2$).

[RESULTADO EXPERIMENTAL] Redução percentual do tempo do solver (tempo
físico), $1-1/S$:

- 96,6 % (TG $16^2$) e 96,7 % (KH $16^2$);
- 25,1 % (TG $256^2$) e 30,0 % (dipolo $256^2$).

[RESULTADO EXPERIMENTAL] Vazão, em milhões de células·passo por segundo
(tempo físico):

- Python: de 0,11 (KH $16^2$) a 1,98 (TG $256^2$);
- Fortran: de 2,05 (dipolo $128^2$) a 5,04 (TG $32^2$).

[RESULTADO EXPERIMENTAL] Variabilidade:

- CV do tempo do solver: mediana 0,062; acima de 0,10 em 12 dos 48 grupos;
- máximo 0,57 no KH $16^2$ Fortran. Uma repetição levou 0,21 s contra
  0,061–0,070 s nas demais; a mediana não é afetada, e a razão mínima por par
  (10,0) vem dessa repetição;
- TG $256^2$ (tempo físico): os tempos crescem ao longo das repetições nas duas
  linguagens (Fortran de 6,8 para 8,1–8,6 s; Python de 8,5 para 11,3 s). O par
  da repetição 2 teve razão 0,98;
- o pareamento alternado distribui essa deriva entre as linguagens, mas não a
  elimina.

[RESULTADO EXPERIMENTAL] Diferença entre cenários no Fortran: o tempo por
passo do cenário de 100 passos é maior que o do tempo físico em $64^2$ e
$128^2$:

| Caso | N | 100 passos (ms/passo) | Tempo físico (ms/passo) |
| --- | --- | --- | --- |
| KH | 64 | 2,25 | 1,42 |
| Dipolo | 64 | 2,25 | 1,54 |
| TG | 128 | 6,63 | 5,74 |

[INTERPRETAÇÃO] A preparação incluída na fronteira do solver se dilui em
mais passos no tempo físico. Uma rampa de frequência da CPU no plano
"Equilibrado" em execuções de menos de 0,3 s é uma hipótese compatível, não
verificada.

## 13.5 — Memória

[RESULTADO EXPERIMENTAL] Pico de memória residente (PeakWorkingSetSize, MiB,
mediana; tempo físico):

| Caso | N | Python | Fortran | Redução |
| --- | --- | --- | --- | --- |
| Base (sem simulação) | — | 26,4 | 6,2 | — |
| TG | 16 / 64 / 256 | 24,7 / 25,6 / 40,7 | 6,6 / 7,1 / 21,4 | 73 % / 72 % / 47 % |
| KH | 16 / 64 | 28,3 / 30,6 | 6,8 / 8,8 | 76 % / 71 % |
| Dipolo | 32 / 128 / 256 | 30,7 / 40,6 / 68,2 | 7,2 / 13,8 / 34,8 | 77 % / 66 % / 49 % |

[RESULTADO EXPERIMENTAL] Memória incremental (pico menos a base da mesma
linguagem), em $256^2$:

- dipolo: 41,8 MiB no Python e 28,6 MiB no Fortran (tempo físico, quatro
  instantes armazenados);
- TG: 14,3 e 15,2 MiB.

Um campo $256^2$ em float64 ocupa 0,5 MiB.

[LIMITAÇÃO] A base Python importa os módulos dos casos físicos. O processo de
Taylor–Green importa menos módulos e tem pico menor que a base em
$16^2$–$64^2$ (incremental de −1,9 a −0,8 MiB). Para o Taylor–Green Python,
vale o pico absoluto, não o incremental.

## 13.6 — Speedup e escalabilidade

[RESULTADO EXPERIMENTAL] Expoente $\alpha$ de tempo por passo $\propto$
células$^\alpha$ (regressão log-log; `escalabilidade.csv`):

| Cenário | Caso | Python ($\alpha$, $R^2$) | Fortran ($\alpha$, $R^2$) |
| --- | --- | --- | --- |
| tempo físico | TG 16–256 | 0,539 (0,936) | 1,120 (0,994) |
| tempo físico | KH 16–64 | 0,308 (1,000) | 1,037 (1,000) |
| tempo físico | Dipolo 32–256 | 0,587 (0,978) | 1,077 (0,999) |
| passos fixos | TG 16–256 | 0,520 (0,950) | 1,119 (0,992) |
| passos fixos | Dipolo 32–256 | 0,630 (0,982) | 1,098 (0,987) |

[RESULTADO EXPERIMENTAL] Expoentes locais:

- Python: crescem com a malha, de 0,22–0,38 entre as menores para 0,71–0,88
  entre $128^2$ e $256^2$;
- Fortran: ficam entre 0,89 e 1,51.

Custo por célula·passo no tempo físico:

| Linguagem | TG $16^2$ | TG $256^2$ |
| --- | --- | --- |
| Python | 6468 ns | 506 ns |
| Fortran | 220 ns | 379 ns |

[INTERPRETAÇÃO] O tempo por passo do Python tem uma parcela fixa por chamada
(interpretador e despacho do NumPy) que domina nas malhas pequenas. Por isso
$\alpha<1$, e o custo por célula cai com o refinamento. O Fortran não tem
essa parcela, e seu custo cresce aproximadamente com o número de células
($\alpha\approx1{,}04$–$1{,}12$). O excesso sobre 1 é compatível com o termo
$N\log N$ das FFTs e com a saída dos campos da cache L2/L3. Assim, o speedup
cai de 10–34 em $16^2$–$32^2$ para 1,3–1,4 em $256^2$. Ele é uma propriedade
da implementação e da malha, não só da linguagem.

## 13.7 — Gargalos

[DECISÃO DE IMPLEMENTAÇÃO] Profiling separado das medições
(`perfil/perfila.py`), nas configurações de passos fixos TG 64 e 256, KH 64 e
dipolo 64 e 256:

- Python: cProfile no mesmo processo medido;
- Fortran: gprof, com os mesmos fontes e flags Release mais `-pg`, em
  `build/perfil`. O build Release dos benchmarks não foi alterado;
- ajustes necessários no Fortran:
  - a ligação do perfil desliga o ASLR (`--disable-dynamicbase`). Com ele
    ligado, o `gmon.out` do MinGW-w64 saiu sem amostras;
  - o gprof do PE só conhece símbolos globais. Rotinas privadas otimizadas
    (por exemplo, `substitute` e `cyclic_correction`) aparecem sob o símbolo
    global anterior do mesmo objeto, no exemplo o finalizador de
    `cyclic_factors`, com 153 604 "chamadas" em $256^2$. A atribuição por
    módulo se preserva; contagens de chamadas de rotinas individuais podem
    estar deslocadas.

[RESULTADO EXPERIMENTAL] Python (cProfile, tempo inclusivo como fração do
solver):

| Rotina | TG $64^2$ | TG $256^2$ | Dipolo $256^2$ |
| --- | --- | --- | --- |
| Preditor (convecção + AB2 + ADI) | 58 % | 50 % | 35 % |
| `solve_adi` | 37 % | 24 % | 27 % |
| `project_velocity` | 23 % | 29 % | 23 % |
| `solve_poisson_fft` | 10 % | 18 % | 13 % |
| Convecção | 10 % | 10 % | 4 % |
| Diagnósticos (`measure`, `_diagnostics`) | 5 % | 5 % | 7 % |
| Escalar passivo | — | — | 21 % |

- No tempo exclusivo, as funções auxiliares do NumPy (`numpy.roll`, reduções,
  cópias) somam 13–23 %. A importação e a inicialização do interpretador
  somam 20–25 % do processo em $64^2$ e 4–5 % em $256^2$.

[RESULTADO EXPERIMENTAL] Fortran (gprof, tempo exclusivo):

- 58–74 % do tempo do processo fica fora do executável, sem amostras;
- com `libgfortran` estática (teste de diagnóstico, dipolo $256^2$), só
  `_gfortran_reshape_r8` aparece (0,14 s de 1,76 s amostrados). O restante
  está nas DLLs do UCRT (heap e string: malloc, free, memcpy, memset) e no
  núcleo do sistema;
- dentro do executável, em $256^2$: operadores 10–11 %, ADI e Thomas 10 %,
  Poisson FFT (fftpack e `poisson_fft_mod`) 8–9 %, preditor e AB2 2–5 %.

[RESULTADO EXPERIMENTAL] Falhas de página e CPU de núcleo por passo
(`perfil/falhas_de_pagina.csv`; medianas de 3 execuções; diferença entre 100
passos e 1 passo; executáveis Release, sem perfilador):

| Configuração | Falhas/passo Python | Falhas/passo Fortran | CPU de núcleo/passo Python | CPU de núcleo/passo Fortran |
| --- | --- | --- | --- | --- |
| TG $32^2$ | 0,7 | 0,8 | ~0 | ~0 |
| TG $64^2$ | 103 | 285 | 0,9 ms | 0,8 ms |
| TG $128^2$ | 1190 | 1362 | 2,4 ms | 2,5 ms |
| TG $256^2$ | 7350 | 5972 | 9,0 ms | 6,5 ms |
| Dipolo $256^2$ | 8168 | 7822 | 9,5 ms | 9,2 ms |

A resolução do tempo de CPU é de 15,6 ms, ou cerca de 0,16 ms por passo nesta
diferença; valores pequenos são ruído.

[INTERPRETAÇÃO] Os gargalos são de três tipos:

- **Python, malhas pequenas:** custo fixo por chamada (interpretador,
  verificações de entrada, despacho do NumPy).
- **Python, malhas grandes:** ADI (Thomas periódico em lote), operadores com
  `numpy.roll` e temporários, e FFT.
- **Fortran:** gestão de memória. Até $32^2$ não há falhas de página por passo,
  porque o heap reaproveita os blocos. A partir de $64^2$, as falhas crescem
  com a área do campo: cerca de 6000–7800 por passo em $256^2$, o equivalente
  a dezenas de campos de 0,5 MiB comprometidos de novo a cada passo. Elas
  custam 25–30 % da CPU em tempo de núcleo. São coerentes com o código:
  - `advance_step` aloca 11 campos por passo;
  - `hydro = hydro_novo` e `scalar = scalar_novo` copiam componentes
    alocáveis;
  - `solve_adi` cria temporários (`transpose`) e o Poisson copia blocos
    (`reshape`).

  O Python paga um custo da mesma ordem pelos temporários do NumPy. Por isso,
  nas malhas grandes, as duas implementações ficam limitadas por memória
  (alocação, cópia e largura de banda), e não pela aritmética, o que explica
  parte do speedup de 1,3–1,4.
- **FFT:** pesa 8–18 % nas duas linguagens. As bibliotecas são diferentes
  (pocketfft no Python, fftpack no Fortran), mas não há evidência de que ela
  seja o gargalo dominante.

## 13.8 — Equivalência e consolidação

[RESULTADO EXPERIMENTAL] Equivalência das 24 configurações medidas
(`equivalencia.csv`, 100 comparações de campo):

- diferença relativa máxima Python × Fortran de $3{,}6\times10^{-14}$;
- nenhum campo bit a bit igual entre as linguagens, como na etapa 12;
- no tempo físico, as 12 configurações são idênticas bit a bit à etapa 11 nas
  duas linguagens.

[RESULTADO EXPERIMENTAL] Produtos:

- `estatisticas.csv`, com média, mediana, desvio, mínimo, máximo e CV de
  tempo total, tempo do solver, CPU e memória;
- `comparacao.csv` (speedups, razões por par, reduções) e `escalabilidade.csv`;
- `desempenho.json` e `tabelas_desempenho.md`;
- 7 figuras em `resultados/figuras/`: tempo por passo, tempo físico, speedup,
  memória, escalabilidade, variabilidade e gargalos;
- `perfil/`, com os relatórios do gprof, os perfis por função, `gargalos.csv`
  e `falhas_de_pagina.csv`.

## Limitações

[LIMITAÇÃO] Limites desta etapa:

- uma única máquina, com Windows e o plano de energia "Equilibrado"; sem
  fixação de frequência ou afinidade. Processos ociosos do usuário continuaram
  ativos durante a campanha (por exemplo, o servidor do PlatformIO);
- o speedup compara implementações concretas: NumPy com pocketfft contra
  gfortran `-O3` com fftpack, alocações por passo e cópias de tipos derivados.
  Não mede um limite das linguagens. Nenhuma otimização foi introduzida;
- gprof sem amostras dentro das DLLs e com atribuição por símbolo global; o
  cProfile acrescenta sobrecarga por chamada ao Python;
- tempo de CPU com resolução de 15,6 ms;
- memória incremental do Taylor–Green Python negativa (base com mais
  importações);
- KH limitado a 16–64; as limitações das etapas 9–12 continuam (critério de
  divergência inicial, $\psi_0=0{,}1$ como hipótese);
- deriva de tempo ao longo das repetições do TG $256^2$ e uma repetição
  discrepante no KH $16^2$ Fortran, preservadas nos dados brutos.
