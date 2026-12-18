# Experimentos

Este diretório reúne as configurações, os scripts e os resultados da
verificação das implementações, da simulação dos casos físicos e da avaliação
de desempenho. O levantamento relaciona os arquivos à redação do
[capítulo 4 da monografia](https://github.com/IoriFernando/navier-stokes-2d-solve-fdm/blob/904d20c08529ccc331af34e203bd60952ea82653/monografia-latex/Textuais/04-Resultados.tex).

## Arquivos presentes em 14 de dezembro de 2026

Foram encontrados 552 arquivos em `experiments/`, contando os dois CSVs do
inventário e este README. As 176 figuras e animações correspondem a 121 PNGs,
35 PDFs e 20 GIFs. Algumas figuras têm versões em PNG e PDF ou cópias na
consolidação de um experimento.

| Diretório | Arquivos | Conteúdo |
| --- | ---: | --- |
| [tomas](tomas/) | 7 | Validação de Thomas regular, periódico, preparado e com lado direito complexo. |
| [operadores](operadores/) | 33 | Registros de malha, operadores discretos, convecção, Adams–Bashforth e preditor, com gráficos. |
| [calor](calor/) | 9 | Ensaios explícito e implícito, refinamento, comparação de custo e código de visualização. |
| [poisson](poisson/) | 7 | Verificação do solucionador híbrido, do modo singular, da FFT2 e comparação entre variantes. |
| [projection](projection/) | 24 | Registro, CSV, scripts de validação e visualização e dez figuras em dois formatos. |
| [solver](solver/) | 168 | Ensaios integrados, Taylor–Green, escalar passivo e seis configurações físicas, com dados e figuras. |
| [fortran](fortran/) | 97 | Validações modulares e integradas, comparação com Python, campos, diagnósticos e logs. |
| [refinamento](refinamento/) | 118 | Execuções armazenadas por malha e passo, métricas, diferenças entre malhas e figuras. |
| [convergencia](convergencia/) | 41 | Erros, ordens observadas, regressões, auditoria e gráficos. |
| [desempenho](desempenho/) | 33 | Medições brutas, estatísticas, memória, perfil, equivalência e escalabilidade. |
| [consolidacao](consolidacao/) | 14 | Inventários, auditoria final, logs e verificação da reprodução a partir dos dados gravados. |
| Raiz de `experiments/` | 1 | Este README. |

O [catálogo da auditoria](consolidacao/resultados/inventario_evidencias.csv)
enumera 544 dos caminhos atuais, com tipo, tamanho e SHA-256 da versão
inventariada. Oito caminhos presentes ficam fora desse catálogo.

- O próprio catálogo, o [resumo da auditoria](consolidacao/resultados/inventario_resumo.csv)
  e o [inventário dos casos físicos](solver/resultados/consolidacao_etapa09/inventario_evidencias.csv).
- O [script de figuras do calor](calor/visualiza_calor_explicit.py).
- O [script de animação Taylor–Green](solver/simulacao/anima_taylor_green.py),
  sua [configuração](solver/resultados/taylor_green/configuracao.json) e os
  GIFs de [vorticidade](solver/resultados/taylor_green/figuras/evolucao_vorticidade.gif)
  e [escalar](solver/resultados/taylor_green/figuras/evolucao_escalar_passivo.gif).

O inventariador exclui os nomes `inventario_evidencias.csv` e
`inventario_resumo.csv` em qualquer subpasta, inclusive o inventário dos casos
físicos.

## Evidências para o capítulo 4

As seções seguem a estrutura atual do capítulo. Os códigos E1–E15 são os da
tabela de rastreabilidade do apêndice da monografia
([`Apendices.tex`](https://github.com/IoriFernando/navier-stokes-2d-solve-fdm/blob/904d20c08529ccc331af34e203bd60952ea82653/monografia-latex/PosTextuais/Apendices.tex)).

### 4.1 — Verificação numérica (E1–E8, E10)

- **4.1.1 Sistemas tridiagonais e operadores.** Obter erros, resíduos e testes
  de referência nos registros de [Thomas regular](tomas/resultado-validacao.md),
  [Thomas periódico](tomas/resultado-validacao-periodico.md),
  [Thomas periódico preparado](tomas/resultado-validacao-periodico-preparado.md)
  e [operadores escalonados](operadores/resultado-validacao-escalonados.md).
  O [registro de malha e operadores](operadores/resultado-validacao.md) reúne a
  verificação da malha e dos operadores.
- **4.1.2 Calor e ADI.** Consultar [calor explícito](calor/resultado-calor-explicito.md)
  e [calor implícito](calor/resultado-calor-implicito.md) para as referências,
  os critérios de parada e os erros. O [script térmico](calor/visualiza_calor_explicit.py)
  grava os contornos e o histórico do incremento no diretório local `figures/`.
  O histórico do incremento está no texto; os contornos da solução analítica
  e a tabela das varreduras ADI estão no apêndice de diagnósticos complementares.
- **4.1.3 Poisson e projeção.** Usar a [comparação híbrido–FFT2](poisson/resultado-validacao-poisson.md)
  para erros e resíduos de Poisson. O [ensaio do modo singular](poisson/resultado-modo-singular.md)
  sustenta a discussão do potencial que varia apenas em $y$, da média nula e
  do ajuste de compatibilidade. Para a projeção, consultar o
  [registro](projection/resultado-validacao.md) e o [CSV](projection/resultado-validacao.csv).
  O texto usa os PDFs de [velocidades](projection/figures/pdf/01-velocidades.pdf),
  [divergência](projection/figures/pdf/02-divergentes.pdf),
  [pressão](projection/figures/pdf/03-pressao.pdf),
  [potencial](projection/figures/pdf/04-potencial.pdf) e
  [linhas de corrente](projection/figures/pdf/05-linhas-corrente.pdf). A
  [identidade residual](projection/figures/pdf/08-identidade-residual.pdf) está
  no apêndice. Permanecem apenas no repositório a
  [redução da divergência nos diferentes ensaios](projection/figures/pdf/06-reducao-divergente.pdf),
  a [concordância entre solucionadores](projection/figures/pdf/07-comparacao-solvers.pdf),
  o [modo $k_x=0$](projection/figures/pdf/09-modo-kx-zero.pdf) e a
  [reaplicação da projeção](projection/figures/pdf/10-idempotencia.pdf).
- **4.1.4 Solver integrado e escalar passivo.** O
  [registro funcional](solver/registros/resultado-validacao-integracao.md) e
  seu [CSV](solver/registros/resultado-validacao-integracao.csv) sustentam os
  resultados de preservação do campo uniforme, dissipação viscosa e redução
  da divergência no ensaio acoplado. As figuras de
  [energia](solver/figures/pdf/integracao_energia.pdf) e
  [divergência](solver/figures/pdf/integracao_divergencia.pdf) estão no
  apêndice. A [verificação do escalar](solver/registros/resultado-validacao-passive-scalar.md)
  tem [dados em JSON](solver/resultados/consolidacao_etapa09/validacao_escalar_passivo.json).
  Os resultados correspondentes em Fortran estão na
  [auditoria da migração](fortran/registros/resultado-auditoria-final.md).

### 4.2 — Simulação dos casos físicos (E9, E10)

- O [registro comparativo](solver/registros/comparacao-casos-completos.md),
  a [consolidação dos casos físicos](solver/registros/resultado-consolidacao.md)
  e a [tabela das seis configurações](solver/resultados/consolidacao_etapa09/comparacao_casos.csv)
  permitem descrever Kelvin–Helmholtz, a propagação e a colisão dos dipolos.
  O [índice dos casos](solver/resultados/README.md) localiza os painéis em
  quatro instantes. As pastas de cada caso guardam `configuracao*.json`,
  `diagnosticos*.csv` com todos os passos e `campos*.npz` com campos salvos.
- A comparação com Danaila et al. sustenta a leitura qualitativa dos campos
  e a comparação parcial das posições dos núcleos, estimadas das figuras
  publicadas. Nos dipolos, vincular 3A e 4A à intensidade publicada
  $|\psi_0|=0{,}01$ e 3B e 4B à hipótese $|\psi_0|=0{,}1$ testada no
  projeto. Conferir os diagnósticos cruzados na
  [validação dos casos em Fortran](fortran/registros/resultado-casos-fisicos-10-14.md).
  A seção 4.2 usa as figuras `figura_12_5.png` e `figura_12_6.png` das
  pastas de [KH 1](solver/resultados/caso1_kelvin_helmholtz/figuras/) e
  [KH 2](solver/resultados/caso2_kelvin_helmholtz/figuras/), e os painéis
  `painel_4_instantes_caso3_*.png` e `painel_4_instantes_caso4_*.png` de
  [`consolidacao_etapa09/figuras/`](solver/resultados/consolidacao_etapa09/figuras/).

### 4.3 — Precisão, convergência e estabilidade numérica (E4, E5, E9, E11, E12, E15)

| Subseção | Registros, dados e figuras | Uso na redação |
| --- | --- | --- |
| **4.3.1 Convergência espacial e temporal** | [Validação de Taylor–Green](solver/registros/resultado-validacao-taylor-green.md), [análise de erro e convergência](convergencia/registros/resultado-erro-convergencia.md), [tabelas consolidadas](convergencia/resultados/tabelas_resultados.md), [ordens espaciais](convergencia/resultados/tg_ordens_espaciais.csv), [ordens temporais](convergencia/resultados/tg_ordens_temporais.csv), [autoconvergência temporal](convergencia/resultados/tg_temporal_autoconvergencia.csv) e as figuras [espacial](solver/figures/pdf/taylor_green_convergencia_espacial.pdf) e [temporal](solver/figures/pdf/taylor_green_convergencia_temporal.pdf). | Identificar o campo, a norma e a referência de cada erro. Distinguir a pressão bruta da pressão alinhada e a referência com passo menor da autoconvergência. |
| **4.3.2 Influência do refinamento nos casos físicos** | [Registro de refinamento](refinamento/registros/resultado-refinamento.md), [ordens aparentes](convergencia/resultados/casos_ordens_aparentes.csv), [contribuição temporal](convergencia/resultados/figuras/contribuicao_temporal.png) e [vorticidade de KH 1 por malha](refinamento/resultados/figuras/caso1_omega_malhas.png). | Relatar ordens aparentes e diferenças entre malhas, com os limites do refinamento ensaiado. Não há solução exata nem GCI. |
| **4.3.3 Comportamento e limitações numéricas** | [Registro de calor explícito](calor/resultado-calor-explicito.md), [vorticidade de Taylor–Green](solver/figures/pdf/taylor_green_vorticidade.pdf), [diagnósticos dos casos físicos](solver/resultados/consolidacao_etapa09/comparacao_casos.csv), [mínimo do escalar em Kelvin–Helmholtz](convergencia/resultados/figuras/kh_minimo_escalar.png) e [auditoria final](consolidacao/registros/resultado-auditoria-final.md). | Tratar a estabilidade como monitoramento por CFL, divergência, finitude, conservação e extremos do escalar, sem limite geral. A conservação de massa e os extremos locais são diagnósticos distintos. |

### 4.4 — Equivalência numérica entre Python e Fortran (E10–E13)

| Registros, dados e figuras | Uso na redação |
| --- | --- |
| [Comparação de campos nos casos físicos](fortran/resultados/casos_fisicos/comparacao_campos.csv), [Taylor–Green em Fortran](fortran/registros/resultado-taylor-green-10-13.md), [calibração da tolerância](fortran/resultados/calibracao_trajetoria/calibracao_trajetoria.json), [erros e ordens cruzados](convergencia/resultados/python_fortran_erros_ordens.csv) e [equivalência dos benchmarks](desempenho/resultados/equivalencia.csv). | Apresentar as diferenças com a tolerância, a escala e a configuração de cada ensaio. |

### 4.5 — Desempenho computacional (E13, E14)

| Subseção | Registros, dados e figuras | Uso na redação |
| --- | --- | --- |
| **4.5.1 Tempo de execução e *speedup*** | [Análise de desempenho](desempenho/registros/resultado-desempenho.md), [medições brutas](desempenho/resultados/medicoes_brutas.csv), [estatísticas](desempenho/resultados/estatisticas.csv), [ambiente](desempenho/resultados/ambiente.json) e [speedup](desempenho/resultados/figuras/speedup.png). | Informar o protocolo e o ambiente. A tabela de *speedup* está no apêndice de diagnósticos complementares. |
| **4.5.2 Consumo de memória** | [Estatísticas](desempenho/resultados/estatisticas.csv) e [memória](desempenho/resultados/figuras/memoria.png). | Identificar pico residente e memória incremental pelo diagnóstico correspondente. |
| **4.5.3 Custo com refinamento de malha** | [Escalabilidade em CSV](desempenho/resultados/escalabilidade.csv), [tabelas de desempenho](desempenho/resultados/tabelas_desempenho.md) e [figura de escalabilidade](desempenho/resultados/figuras/escalabilidade.png). | Informar as malhas de cada ajuste e o cenário de passos fixos ou de tempo físico fixo ao discutir os expoentes medidos. |

As figuras de *speedup*, memória e escalabilidade incluem também as séries de
Taylor–Green, que não são discutidas na seção 4.5.

## Conferência dos valores

Antes de transcrever um valor, conferir a configuração, a malha, o passo,
o instante, a referência, a norma e a tolerância no registro e no dado
tabular correspondente. A
[matriz de evidências da monografia](https://github.com/IoriFernando/navier-stokes-2d-solve-fdm/blob/904d20c08529ccc331af34e203bd60952ea82653/docs/monografia/matriz-de-evidencias.md#capítulo-4--resultados-e-discussão)
relaciona essas fontes ao restante do trabalho. Os comandos de geração e
auditoria estão no [guia de reprodução](https://github.com/IoriFernando/navier-stokes-2d-solve-fdm/blob/904d20c08529ccc331af34e203bd60952ea82653/docs/guia-de-reproducao.md).
