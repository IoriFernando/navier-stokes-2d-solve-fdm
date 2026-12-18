# Resumo da implementação

O resumo reúne os métodos implementados, suas verificações e os resultados
da comparação entre Python e Fortran. Os valores vêm dos
[registros de implementação](monografia/etapas/) e dos registros em
`experiments/`. Os comandos estão no [guia de reprodução](guia-de-reproducao.md).

## Visão geral

[DECISÃO DE IMPLEMENTAÇÃO] O projeto resolve as equações de Navier–Stokes
incompressíveis 2D em domínio periódico, com malha escalonada uniforme e
diferenças finitas centradas de segunda ordem. O passo de tempo segue o
Algoritmo 12.1 de Danaila et al. (2006, cap. 12):

1. convecção conservativa $H^n$ com Adams–Bashforth de 2ª ordem (partida por
   Euler no primeiro passo);
2. difusão por Crank–Nicolson, fatorada por ADI em sistemas de Helmholtz
   tridiagonais periódicos (Thomas cíclico);
3. Poisson periódico para o incremento de pressão $\phi$ (FFT2 no solver);
4. projeção $\mathbf u^{n+1}=\mathbf u^*-\delta t\,G_h\phi$ e atualização
   incremental da pressão.

A implementação de referência em Python/NumPy orientou a tradução dos
módulos para Fortran 2008. Os estudos de refinamento, convergência e desempenho
compararam as duas implementações.

## Situação final

[RESULTADO EXPERIMENTAL] A auditoria de 10 de dezembro de 2026 registrou os
seguintes resultados.

- compilação do zero em Debug e Release, sem avisos;
- CTest 14/14 nos dois perfis;
- regressão Python 360/360, nenhum teste ignorado;
- 22/22 arquivos consolidados de convergência e desempenho regenerados
  idênticos byte a byte a partir das execuções gravadas.

## Código produzido

| Componente | Python (`src/python/`) | Fortran (`src/fortran/`) |
| --- | --- | --- |
| Thomas e Thomas periódico | `thomas.py` | `linear_solvers.f90` |
| Malha e índices periódicos | `grid.py` | `grid.f90` |
| Operadores ($D_h$, $G_h$, $\Delta_h$, vorticidade) | `operators.py` | `operators.f90` |
| Calor explícito e implícito | `heat_explicit.py`, `heat_implicit.py` | `heat_explicit.f90`, `heat_implicit.f90` |
| ADI/Helmholtz | `adi.py` | `adi.f90` |
| Poisson híbrido (FFT em $x$ + Thomas em $y$) | `poisson.py` | não migrado |
| Poisson FFT2 | `poisson_fft.py` | `poisson_fft.f90` (com fftpack) |
| Projeção | `projection.py` | `projection.f90` |
| Convecção e CFL | `convection.py` | `convection.f90` |
| Adams–Bashforth | `time_integration.py` | `time_integration.f90` |
| Preditor ADI | `predictor.py` | `predictor.f90` |
| Laço do solver | `navier_stokes.py` | `navier_stokes.f90` |
| Condições iniciais (TG, KH, dipolos) | `initial_conditions.py` | `initial_conditions.f90` |
| Escalar passivo | `passive_scalar.py` | `passive_scalar.f90` |
| Auxiliares | — | `precision.f90`, `reductions.f90`, `case_diagnostics.f90` |
| Executáveis | — | `app/run_thomas.f90`, `app/run_component.f90`, `app/run_case.f90` |

Os testes ficam em `tests/` (Python, incluindo os `test_fortran_*` de
equivalência) e `tests/fortran/` (14 programas nativos do CTest).

## Implementações e verificações

### Algoritmo de Thomas regular e periódico

- **Implementado:** eliminação tridiagonal $O(n)$; sistema cíclico por duas
  resoluções de Thomas e correção de posto um (Sherman–Morrison).
- **Validado:** caso de quatro incógnitas com solução conhecida, comparação
  com `numpy.linalg.solve` e resíduo, tolerância `1e-12`. Erro `4,44e-16`
  (convencional) e diferença para NumPy `6,38e-16` (periódico); 11 testes.
- **Evidência:** `experiments/tomas/`.

### Malha escalonada e operadores discretos

- **Implementado:** malha escalonada periódica sem pontos duplicados;
  derivadas, Laplaciano, gradiente, divergência e vorticidade.
- **Validado:** menor ordem observada `1,987`; identidade $D_hG_h=\Delta_h$
  com desvio máximo `9,09e-13`; 26 testes.
- **Evidência:** `experiments/operadores/resultado-validacao.md`.

### Solução explícita da equação do calor

- **Implementado:** Euler explícito com limite de estabilidade e solução
  analítica de referência.
- **Validado:** ordens $L_2$ `2,0048` e `2,0012` nos refinamentos; parada em
  404 passos no caso de referência.
- **Evidência:** `experiments/calor/resultado-calor-explicito.md`;
  `figures/heat_contours.png`, `figures/heat_convergence.png`.

### Fatoração ADI e sistemas de Helmholtz

- **Implementado:** fatoração ADI incremental com Thomas periódico preparado e
  resolução em lote.
- **Validado:** ordens próximas de 2 no espaço e no tempo; lote igual à
  resolução por sistema; 61 testes. Ao mesmo resíduo estacionário, 637 passos
  explícitos contra 4 passos ADI.
- **Evidência:** `experiments/calor/resultado-calor-implicito.md`,
  `resultado-desempenho-calor.md`.

### Solvers de Poisson periódico

- **Implementado:** solver híbrido (FFT em $x$, diferenças finitas em $y$) e
  referência FFT2 para o mesmo Laplaciano discreto; compatibilidade e média
  nula do potencial.
- **Validado:** diferença entre métodos `1,33e-15` (RHS discreto); ordens
  `1,973–2,012` no refinamento; 100 testes após a revisão pós-auditoria.
- **Evidência:** `experiments/poisson/`.

### Método de projeção

- **Implementado:** projeção da velocidade, Poisson e atualização incremental
  da pressão.
- **Validado:** campos manufaturados T01–T11; divergência final normalizada
  máxima `2,18e-15`; menor redução de divergência `1,18e13`; idempotência e
  comparação híbrido × FFT2; 113 testes.
- **Evidência:** `experiments/projection/`.

### Solver de Navier–Stokes 2D

- **Implementado:** integração de convecção, AB2, preditor ADI, Poisson e
  projeção.
- **Validado:** escoamento constante preservado em 100 passos; Taylor–Green
  com ordens espacial e temporal das velocidades acima de 1,9; divergência
  máxima `3,44e-15` em 28 ensaios; 173 testes.
- **Evidência:** `experiments/solver/registros/resultado-validacao-*.md`.

### Simulação dos casos físicos

- **Implementado:** Kelvin–Helmholtz (casos 1 e 2), dipolo de vórtices
  (caso 3) e colisão de dipolos (caso 4), com escalar passivo ($Pe=1000$), em
  $64^2$; seis configurações, 18 GIFs.
- **Validado:** divergência $\le1{,}7\times10^{-13}$ (KH), massa do escalar
  conservada até $\le2{,}2\times10^{-16}$, CFL dentro do alvo; 248 testes.
- **Interpretação:** concordância apenas qualitativa com as Figuras 12.5–12.8
  do livro. A Figura 12.7 só é reproduzida com $\psi_0=0{,}1$, mantido como
  hipótese experimental; o parâmetro publicado $\psi_0=0{,}01$ continua padrão.
- **Evidência:** `experiments/solver/resultados/`.

### Implementação em Fortran

- **Implementado:** 17 módulos Fortran 2008 em `real64`, build com CMake e
  Ninja, troca de dados com Python por arquivos binários e `namelist` (sem
  f2py), FFT pelo fftpack (fortran-lang, commit `0fffe7c`).
- **Validado:** igualdade bit a bit nos componentes sem FFT (exceto 1 ulp no
  Thomas periódico complexo); com FFT, dentro da tolerância de trajetória
  $64\,N\,G\,\varepsilon$; seis casos físicos com diferença até
  $1{,}6\times10^{-14}$; 13 validações cruzadas; regressão 315/315.
- **Evidência:** `experiments/fortran/`.

### Refinamento de malha

- **Implementado:** protocolo retomável de $16^2$ a $256^2$, transferência
  entre malhas escalonadas, 47 execuções.
- **Resultados:** Taylor–Green com razões `1,9958–2,0038`; dipolo com razões
  `1,955–1,974`; KH só se aproxima da 2ª ordem entre $64^2$ e $128^2$.
  Python × Fortran $\le3{,}43\times10^{-14}$ nas malhas comuns.
- **Evidência:** `experiments/refinamento/`.

### Erro e convergência

- **Resultados:** Taylor–Green com regressão espacial 16–256 entre `1,998` e
  `2,001` ($R^2\ge0{,}99999$) e ordem temporal `2,0000` nas velocidades;
  pressão bruta com ordem temporal ≈ 1 (defasagem de meio passo); dipolo
  `1,955–1,975`; KH sem regime assintótico. Auditoria 224/224.
- **Evidência:** `experiments/convergencia/`.

### Desempenho computacional

- **Resultados:** 650 execuções. Fortran 10–34 vezes mais rápido em
  $16^2$–$32^2$, caindo para 1,3–1,4 vez em $256^2$. Pico de memória ~47–49 %
  menor em $256^2$. Gargalos: ADI e projeção no Python; alocação, cópias e
  falhas de página nas duas linguagens em malhas grandes.
- **Interpretação:** o resultado descreve estas implementações, não um limite
  das linguagens.
- **Evidência:** `experiments/desempenho/`.

### Ambiente experimental e reprodutibilidade

- **Implementado:** guia de reprodução, verificação de reprodutibilidade sem
  simulação e inventário SHA-256 das evidências.
- **Ambiente:** Windows 11, Python 3.10.11, NumPy 2.2.6, GNU Fortran 13.2.0,
  CMake 3.29.2, Ninja 1.12.0.
- **Evidência:** `experiments/consolidacao/`.

## Limitações registradas

- Ordem analítica verificada apenas em Taylor–Green.
- Kelvin–Helmholtz sem regime assintótico demonstrado; acima de $128^2$
  depende de revisão do critério de divergência inicial.
- $\psi_0=0{,}1$ no dipolo é hipótese, não parâmetro publicado.
- Limite de estabilidade do solver completo não determinado (CFL, divergência
  e conservação apenas monitorados).
- Tolerância de trajetória calibrada em $64^2$; sem GCI.
- Poisson híbrido não migrado para Fortran.
- Desempenho medido em uma única máquina.
