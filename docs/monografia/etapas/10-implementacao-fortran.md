# Etapa 10 — Implementação em Fortran

[FONTE] O método numérico permanece o de Danaila et al., *An Introduction to
Scientific Computing: Twelve Computational Projects Solved with MATLAB* (2006),
cap. 12:

- Algoritmo 12.1;
- equações 12.31–12.36 (convecção e ADI);
- equações 12.44–12.55 (Poisson e correção da pressão);
- equação 12.58 (CFL);
- equação 12.61 (escalar passivo);
- equações 12.62–12.66 (condições iniciais).

Para a linguagem, a referência é Metcalf, Reid e Cohen, *Modern Fortran
Explained: Incorporating Fortran 2023* (2023):

- seção 5.5 (módulos, p. 73);
- cap. 6 (dados `allocatable`, pp. 106–114);
- seções 9.23–9.24 (módulos intrínsecos e `iso_fortran_env`, pp. 222–223);
- seções 10.10 e 10.16 (`namelist` e acesso *stream*, pp. 242 e 250);
- cap. 19 (exceções IEEE, pp. 371–379);
- cap. 20 (interoperabilidade com C).

[DECISÃO DE IMPLEMENTAÇÃO] A etapa traduz módulo a módulo a referência Python
validada na etapa 9. Não altera a formulação, a discretização, os parâmetros
nem a ordem do algoritmo. A referência é o commit `b2ed867` (etapa 9) e os
SHA-256 dos 15 módulos de `src/python/`, registrados na microetapa 10.1.

[DERIVAÇÃO] A discretização preservada é a seguinte:

- malha escalonada periódica: $p$ e $\chi$ nos centros, $u$ na face oeste, $v$
  na face sul e $\omega$ no vértice sudoeste;
- operadores $D_h$, $G_h$ e $L_h$, com $D_hG_h=L_h$;
- convecção conservativa com AB2 e partida por Euler;
- difusão por Crank–Nicolson fatorado em ADI, com dois sistemas tridiagonais
  cíclicos;
- Poisson periódico de média nula;
- correção $p^{n+1}=p^n+\phi-\tfrac{\Delta t}{2Re}L_h\phi$.

O índice Python `[i, j]` corresponde ao índice Fortran `(i+1, j+1)` na mesma
posição física. Os vizinhos periódicos são `modulo(i, n) + 1` e
`modulo(i-2, n) + 1`.

## Código e evidências

| Microetapa | Evidência |
| --- | --- |
| 10.1 — Auditoria e planejamento | [Baseline, mapeamento Python → Fortran e critérios](../../../experiments/fortran/registros/resultado-auditoria-planejamento-10-1.md) |
| 10.2 — Ambiente, compilação e precisão | [Ambiente, perfis Debug/Release e tipos Fortran × NumPy](../../../experiments/fortran/registros/resultado-ambiente-precisao-10-2.md) |
| 10.3 — Thomas convencional e periódico | [Testes nativos e equivalência Python × Fortran](../../../experiments/fortran/registros/resultado-thomas-10-3.md) |
| 10.4 — Malha e índices periódicos | [Malha escalonada bit a bit e infraestrutura de validação](../../../experiments/fortran/registros/resultado-grid-10-4.md) |
| 10.5 — Operadores de diferenças finitas | [Operadores bit a bit e testes nativos](../../../experiments/fortran/registros/resultado-operadores-10-5.md) |
| 10.6 — Calor explícito | [Euler explícito bit a bit e limite de estabilidade](../../../experiments/fortran/registros/resultado-calor-explicito-10-6.md) |
| 10.7 — ADI e Helmholtz | [ADI, calor implícito e solve_heat bit a bit](../../../experiments/fortran/registros/resultado-adi-calor-implicito-10-7.md) |
| 10.8 — Poisson e FFT | [fftpack fixado, Poisson FFT2 e soma pairwise](../../../experiments/fortran/registros/resultado-poisson-fft-10-8.md) |
| 10.9 — Projeção | [Passos C–E, RHS bit a bit e campos dentro de 64 max(ε, s_ulp)](../../../experiments/fortran/registros/resultado-projecao-10-9.md) |
| 10.10 — Convecção, AB2 e preditor | [Passos A–B idênticos bit a bit ao Python; CFL validado com os diagnósticos da 10.11](../../../experiments/fortran/registros/resultado-conveccao-preditor-10-10.md) |
| 10.11 — Solver completo | [Algoritmo 12.1 completo; campos dentro de 64 N G ε e diagnósticos até 2,9e-16](../../../experiments/fortran/registros/resultado-solver-navier-stokes-10-11.md) |
| 10.12 — Escalar passivo e diagnósticos | [Transporte de χ e `measure`; 46/46, bit a bit com as mesmas velocidades](../../../experiments/fortran/registros/resultado-escalar-passivo-10-12.md) |
| 10.13 — Taylor–Green | [Critérios da etapa 9 atendidos com o solver Fortran; ordens iguais às do Python até 1e-7](../../../experiments/fortran/registros/resultado-taylor-green-10-13.md) |
| 10.14 — Casos físicos | [Seis configurações da etapa 9; 12/12 dentro de 64 N G ε, diferenças finais até 1,6e-14](../../../experiments/fortran/registros/resultado-casos-fisicos-10-14.md) |
| 10.15 — Auditoria final | [Compilação limpa, CTest 14/14 nos dois perfis, validações cruzadas aprovadas e regressão 315/315](../../../experiments/fortran/registros/resultado-auditoria-final-10-15.md) |

## Rascunho metodológico (seção 3.5)

[DECISÃO DE IMPLEMENTAÇÃO] Texto revisto na 10.15, depois da validação de
todos os módulos. A versão inicial citava o Fortran 2018; o padrão adotado
desde a 10.2 é o Fortran 2008:

> A implementação em Fortran 2008 reproduz, módulo a módulo, a referência em
> Python. Cada arquivo `.f90` corresponde a um módulo Python de mesmo nome;
> o Poisson híbrido, que não integra o solver principal, não foi migrado.
> Os campos são matrizes `real(dp)` alocáveis de forma $(N_x,N_y)$,
> percorridas com o índice $x$ no laço interno, de acordo com o armazenamento
> por colunas. A periodicidade é tratada por tabelas de índices vizinhos, sem
> células fantasma. As preparações reutilizáveis (fatorações do Thomas
> cíclico, sistemas do ADI e autovalores do Poisson) são guardadas em tipos
> derivados. A equivalência com a referência é verificada lendo as mesmas
> entradas binárias e comparando as saídas com tolerâncias derivadas do
> arredondamento em precisão dupla. Sem a FFT, os componentes repetem as
> operações do NumPy na mesma ordem e coincidem bit a bit; com a FFT
> (fftpack, commit `0fffe7c`, licença MIT), a equivalência é verificada
> dentro dessas tolerâncias.

## Critérios definidos para a etapa

[DECISÃO DE IMPLEMENTAÇÃO] Os critérios de equivalência estão detalhados no
registro da 10.1:

- operadores e fórmulas: $\|F-P\|_\infty\le64\,\varepsilon\,S$;
- sistemas lineares: resíduo com os limites dos testes Python e diferença
  calibrada por perturbação de 1 ulp;
- trajetórias: divergência, deriva das médias e deriva de massa $<10^{-10}$ e
  CFL dentro da referência. O desvio relativo de campo deve ficar abaixo de
  $64\,N\,G\,\varepsilon$, com o fator de amplificação $G$ medido por
  perturbação de ordem $\varepsilon$:
  - $G\le75{,}4$;
  - limites entre $8{,}5\times10^{-12}$ (caso3_001) e $6{,}4\times10^{-10}$
    (caso2).

Não se exige igualdade bit a bit. A distinção entre os dois tipos de
equivalência é a seguinte:

- **igualdade bit a bit:** foi observada nos componentes sem FFT (10.3–10.7,
  10.10 e 10.12). A exceção é o caso complexo do Thomas periódico, que
  difere em 1 ulp porque o NumPy faz a divisão complexa pelo recíproco
  (10.3);
- **equivalência dentro das tolerâncias:** vale onde a FFT entra (10.8,
  10.9, 10.11, 10.13 e 10.14).

Ver a seção 6 da 10.15.

## Pendências de validação

[DECISÃO DE IMPLEMENTAÇÃO] As pendências da 10.1 foram fechadas:

- **FFT:** fftpack da fortran-lang, commit `0fffe7c`, licença MIT (registro
  da 10.8; a tag `v4.0.0`, citada inicialmente, é de domínio público e não
  foi a versão adotada). É Fortran puro, de raiz mista e $O(N\log N)$, e vem
  da mesma linhagem FFTPACK do pocketfft usado pelo NumPy. A FFTW3 fica
  reservada à etapa 13.
- **Limites de trajetória:** calibrados por
  `experiments/fortran/validacao/calibra_tolerancias_trajetoria.py`.
- **Cadeia de compilação:** CMake 3.29.2, Ninja 1.12.0 e gfortran 13.2.0
  verificados com um programa mínimo fora do repositório. A leitura
  *stream*/`namelist` e uma derivada central coincidiram bit a bit com o
  NumPy.
- **Baseline:** registrada no commit `b2ed867`.

As pendências que dependiam de código Fortran também foram resolvidas
(conferido na 10.15):

- obter o fftpack e conferir a normalização e a ordem dos modos: feito na
  10.8, com o commit `0fffe7c`;
- ensaio de 1 ulp de cada solver linear: feito na 10.3 (Thomas), na 10.7
  (ADI) e na 10.8 (Poisson).

## Relação com a metodologia

- **3.4** — Arquitetura Python auditada e baseline identificada por SHA-256.
- **3.5** — Correspondência de módulos, indexação, armazenamento, interfaces,
  tratamento de erros e intercâmbio de campos.
- **3.6** — Critérios de equivalência Python × Fortran, aplicados de 10.3 a
  10.14 e reauditados na 10.15.
- **3.8** — Validação das trajetórias e dos casos físicos: Taylor–Green
  (10.13) e as seis configurações da etapa 9 (10.14).
- **3.9** — Compilador e ferramentas (gfortran 13.2.0, CMake 3.29.2, Ninja
  1.12.0), hardware e flags dos perfis Debug e Release (microetapa 10.2);
  compilação limpa e reprodutibilidade Debug × Release (10.15).

## Checkpoint da microetapa 10.1

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA (auditoria e planejamento; sem código Fortran).
- **IMPLEMENTADO:** registro técnico da baseline e do mapeamento Python →
  Fortran; script de calibração das tolerâncias de trajetória; esta nota.
- **VALIDADO:** regressão de 248/248 testes em 46,214 s; evidências da
  etapa 9 conferidas sem alteração (6 configurações aprovadas e 101 linhas (100 após apagar o zip) no
  inventário); cadeia de compilação verificada; 12 trajetórias perturbadas
  com $G\le75{,}4$.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-auditoria-planejamento-10-1.md`;
  `experiments/fortran/resultados/calibracao_trajetoria/`; commit `b2ed867`.
- **METODOLOGIA:** 3.4, 3.5, 3.6, 3.8 e 3.9.
- **DECISÕES:**
  - Fortran 2018 com `real64` (revisto na 10.2: Fortran 2008);
  - índices de 1 a $N$ e tabelas periódicas;
  - tipos derivados para as preparações;
  - `stat` com `error stop`;
  - intercâmbio por *stream* binário e `namelist`;
  - processos separados em vez de f2py;
  - CMake e Ninja;
  - FFT fftpack (fortran-lang);
  - limite de trajetória $64\,N\,G\,\varepsilon$.
- **PENDÊNCIAS:** nenhuma da 10.1. A obtenção do fftpack e o ensaio de 1 ulp
  ficam para as microetapas de cada solver (resolvidas nas 10.3, 10.7 e
  10.8).
- **PRÓXIMO PASSO:** microetapa 10.2 — estrutura de compilação e Thomas
  convencional e periódico em Fortran; não iniciada.

## Microetapa 10.2 — ambiente, compilação e precisão

[FONTE] O Fortran representa um número real pelo modelo
$x=s\,b^{e}\sum_{k=1}^{p}f_k\,b^{-k}$, consultado pelas funções `radix`,
`digits`, `epsilon`, `tiny` e `huge`. O módulo `ieee_arithmetic` informa o
suporte a infinitos, NaN, subnormais e modos de arredondamento (Metcalf, Reid
e Cohen, 2023, cap. 9 e cap. 19). O formato binary64 da IEEE 754 tem base 2 e
53 bits de significando, o que dá $\varepsilon=2^{-52}$.

[DECISÃO DE IMPLEMENTAÇÃO]

- O módulo `precision_mod` (`src/fortran/precision.f90`) define
  `dp = real64` e reexporta `int32` e `int64` de `iso_fortran_env`. O código
  futuro usará `real(dp)`, `complex(dp)` e constantes com o sufixo `_dp`, sem
  `real*8`, `double precision`, kinds numéricos fixos nem flags de promoção.
- A compilação usa CMake + Ninja, com diretórios separados
  `build/debug` e `build/release`. Os `.mod` ficam em `build/<perfil>/mod`.
- Debug: `-std=f2008 -O0 -g -Wall -Wextra -Wimplicit-interface -fcheck=all
  -fbacktrace -ffpe-trap=invalid,zero,overflow`.
- Release: `-std=f2008 -O3`, sem `-ffast-math` nem `-Ofast`.
- O roteiro da 10.2 revisou três decisões da 10.1: Fortran 2008 em vez de
  2018, a criação do módulo de precisão e `-O3` em vez de `-O2`.

[RESULTADO EXPERIMENTAL] Os resultados foram observados no Windows 11 Pro
10.0.26200, em um Intel Xeon E3-1225 v5 com 31,93 GiB de RAM, com Python 3.10.11
e NumPy 2.2.6:

- os dois perfis compilaram a partir de diretórios limpos, sem avisos;
- `test_precision` passou nos dois perfis, com código de saída 0;
- as 31 propriedades de `real(dp)`, `complex(dp)`, `int32` e `int64`
  coincidiram com o NumPy (os reais, bit a bit): 64 e 128 bits, base 2,
  53 dígitos binários, precisão 15,
  $\varepsilon=2{,}22044604925031308\times10^{-16}$,
  `tiny` $=2{,}22507385850720138\times10^{-308}$,
  `huge` $=1{,}79769313486231571\times10^{308}$ e suporte IEEE;
- a regressão Python aprovou 253/253 testes (248 anteriores e 5 novos), sem
  testes ignorados.

### Rascunho metodológico provisório (seções 3.5 e 3.9)

> Os tipos numéricos da implementação Fortran estão centralizados em um
> módulo de precisão, com `real(dp)` e `complex(dp)` derivados de `real64`.
> A correspondência com `float64` e `complex128` do NumPy foi verificada
> comparando, bit a bit, as constantes do formato (épsilon de máquina, menor
> normal, maior finito e menor subnormal) e as propriedades do modelo
> numérico. Há dois perfis de compilação: Debug, com verificação de limites,
> interrupção em operações inválidas e avisos, e Release, otimizado sem
> relaxar a aritmética IEEE.

### Limitações

- A equivalência confirmada é a dos tipos. Nenhum algoritmo Fortran foi
  implementado nem validado.
- Sem compilar `build/`, os dois testes de execução são ignorados. Isso não
  conta como validação.
- Os tempos registrados incluem configuração e compilação e não medem o
  desempenho do solver.

## Checkpoint da microetapa 10.2

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA (infraestrutura e precisão; sem algoritmos do solver).
- **IMPLEMENTADO:** `src/fortran/precision.f90`,
  `src/fortran/CMakeLists.txt`, `tests/fortran/test_precision.f90`,
  `experiments/fortran/validacao/valida_precisao.py`,
  `tests/test_fortran_precision.py` e regras `*.a`/`*.lib` no `.gitignore`.
- **VALIDADO:**
  - Debug e Release compilados do zero, com 0 avisos e CTest 1/1 em cada um;
  - 31/31 propriedades iguais ao NumPy nos dois perfis;
  - regressão de 253/253 testes em 50,847 s.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-ambiente-precisao-10-2.md`;
  `experiments/fortran/resultados/precisao/validacao_precisao.json`.
- **METODOLOGIA:** 3.5, 3.6 e 3.9.
- **DECISÕES:**
  - `precision_mod` com `dp`;
  - Fortran 2008;
  - CMake + Ninja com Debug e Release separados;
  - comparação de constantes por padrão de bits.
- **PENDÊNCIAS:** obter o fftpack na microetapa do Poisson; fazer o commit
  das microetapas 10.1 e 10.2, que é decisão do autor (resolvidas: fftpack na
  10.8; commit `888cd4d`).
- **PRÓXIMO PASSO:** microetapa 10.3 — Thomas convencional e periódico em
  Fortran, com equivalência contra `thomas.py`; não iniciada.

## Microetapa 10.3 — Thomas convencional e periódico

[FONTE] Danaila et al. (2006), cap. 12:

- Algoritmo 12.5 (pp. 268–269): eliminação direta e substituição regressiva
  para o sistema tridiagonal;
- Algoritmo 12.6 (pp. 269–270, eq. 12.68): a matriz periódica, com cantos
  $a_1$ em $M_{1n}$ e $c_n$ em $M_{n1}$, é escrita como $M=M^*+v\,w^T$, de
  modo análogo à fórmula de Sherman–Morrison.

[DERIVAÇÃO] Com $v=(a_1,0,\dots,0,c_n)^T$ e $w=(1,0,\dots,0,1)^T$, resolvem-se
$M^*y=d$ e $M^*z=v$ e calcula-se
$x=y-\dfrac{y_1+y_n}{1+z_1+z_n}\,z$. A matriz $M^*$ difere de $M$ apenas em
$b_1-a_1$ e $b_n-c_n$. O custo é $O(n)$ em tempo e em memória auxiliar.

[DECISÃO DE IMPLEMENTAÇÃO]

- O módulo `linear_solvers_mod` (`src/fortran/linear_solvers.f90`) traduz
  `thomas.py` com os mesmos nomes de procedimentos e as mesmas convenções de
  diagonais e cantos ($n\ge1$ no convencional e $n\ge3$ no periódico).
- Os mesmos critérios de pivô ($|p_i|\le10^{-12}s_i$) e de denominador
  ($|1+z_1+z_n|<10^{-12}$) foram mantidos.
- As diagonais são `real(dp)`. O lado direito é `real(dp)` ou `complex(dp)`,
  por interfaces genéricas, e um RHS complexo é resolvido como duas colunas
  reais com os mesmos fatores, como no Python.
- Os erros são devolvidos por `stat`, com códigos nomeados, sem `error stop`
  no núcleo. Uma preparação que falhou não pode ser usada.
- Há também uma versão em lote $(n,m)$ do Thomas periódico, para o ADI.

[RESULTADO EXPERIMENTAL]

- Debug e Release compilaram do zero sem avisos, com CTest 3/3 em cada um.
- Os testes nativos (32 verificações no convencional e 31 no periódico)
  reproduzem os 26 testes Python e acrescentam sistemas maiores e o formato
  do ADI.
- Na validação cruzada (32 casos, 28 válidos e 4 inválidos, nos dois perfis),
  64/64 linhas foram aprovadas:
  - maior erro relativo $5{,}33\times10^{-15}$;
  - maior resíduo normalizado $1{,}16\times10^{-15}$;
  - 54 de 56 resultados idênticos bit a bit ao Python;
  - nos outros dois, diferença relativa de $1{,}84\times10^{-17}$, causada
    pela divisão complexa do NumPy (multiplicação pelo recíproco) na correção
    periódica, contra a divisão das partes no Fortran.
- Os casos inválidos deram a mesma classe de erro nos dois códigos.
- A regressão aprovou 258/258 testes.

### Rascunho metodológico provisório (seções 3.3, 3.5 e 3.6)

> Os sistemas tridiagonais, convencionais e periódicos, são resolvidos em
> Fortran pelos Algoritmos 12.5 e 12.6 de Danaila et al. (2006), sem
> pivotamento e com custo linear. A matriz periódica é decomposta em uma
> parte tridiagonal e uma correção de posto um. As preparações (fatores, vetor
> de correção e denominador) são calculadas uma vez e reaproveitadas para
> vários lados direitos. Os lados direitos complexos, necessários ao Poisson,
> são tratados como pares de vetores reais. A implementação foi comparada à
> referência em Python e a `numpy.linalg.solve` em sistemas com solução
> conhecida, inclusive em escalas extremas e com coeficientes subnormais. A
> tolerância entre as duas linguagens foi calibrada pela sensibilidade da
> solução a uma perturbação de 1 ulp no lado direito.

### Limitações

- Em Debug, a interrupção por estouro (`-ffpe-trap`) ocorre antes de
  `THOMAS_ERR_OVERFLOW` ser devolvido. Não há teste de estouro, como no
  Python.
- O Algoritmo 12.6 exige $M^*$ fatorável sem pivotamento e
  $1+z_1+z_n\ne0$, o que não vale para qualquer matriz periódica invertível.

## Checkpoint da microetapa 10.3

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/linear_solvers.f90`,
  `src/fortran/app/run_thomas.f90`, `tests/fortran/test_thomas.f90`,
  `tests/fortran/test_cyclic_thomas.f90`,
  `experiments/fortran/validacao/valida_thomas.py`,
  `tests/test_fortran_thomas.py` e CMake atualizado.
- **VALIDADO:**
  - convencional e periódico, reais e complexos, com lote;
  - CTest 3/3 em Debug e Release, sem avisos;
  - validação cruzada 64/64;
  - regressão 258/258, sem testes ignorados.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-thomas-10-3.md`;
  `experiments/fortran/resultados/thomas/` (JSON, CSV e NPZ).
- **METODOLOGIA:** 3.3, 3.5 e 3.6.
- **DECISÕES:**
  - módulo `linear_solvers_mod`;
  - `stat` com códigos nomeados;
  - RHS complexo como duas colunas reais;
  - limite Python × Fortran $64\max(\varepsilon,s_{ulp})$.
- **PENDÊNCIAS:** nenhuma desta microetapa; fazer o commit das microetapas
  10.1–10.3 (decisão do autor; resolvida no commit `888cd4d`).
- **PRÓXIMO PASSO:** microetapa 10.4 — malha e índices periódicos (`grid`) em
  Fortran; não iniciada.

## Microetapa 10.4 — malha e índices periódicos

[DECISÃO DE IMPLEMENTAÇÃO] `grid_mod` (`src/fortran/grid.f90`) traduz
`grid.py`: tipo `grid_type` com $L$, $N$, $\Delta$, coordenadas primárias e
secundárias e tabelas de vizinhos `ip`/`im`, que substituem `np.roll`. A
validação cruzada passa a usar um único programa, `app/run_component.f90`
(namelist + *stream*), e a ponte `experiments/fortran/comum/ponte.py`.

[RESULTADO EXPERIMENTAL] `test_grid` (30 verificações) aprovado em Debug e
Release, sem avisos; validação cruzada 36/36, com coordenadas, espaçamentos e
vizinhos idênticos bit a bit ao Python; entradas inválidas com a mesma classe
de erro; `tests.test_fortran_grid` 4/4.

## Checkpoint da microetapa 10.4

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/grid.f90`, `src/fortran/app/run_component.f90`,
  `tests/fortran/test_grid.f90`, `experiments/fortran/comum/ponte.py`,
  `experiments/fortran/validacao/valida_grid.py`, `tests/test_fortran_grid.py`
  e CMake atualizado.
- **VALIDADO:** CTest `test_grid` nos dois perfis; 36/36 bit a bit.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-grid-10-4.md`;
  `experiments/fortran/resultados/grid/validacao_grid.json`.
- **METODOLOGIA:** 3.2 e 3.5.
- **DECISÕES:** tabelas de vizinhos em vez de `cshift`; sem `field_io`.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.5 — operadores de diferenças finitas.

## Microetapa 10.5 — operadores de diferenças finitas

[DECISÃO DE IMPLEMENTAÇÃO] `operators_mod` (`src/fortran/operators.f90`)
traduz $\delta_{2x}$, $\delta_{2y}$, $L_h$, $G_h$, $D_h$ e $\omega_h$ com a
mesma ordem de operações do Python (inclusive `/dx/dx` no Laplaciano) e as
tabelas `ip`/`im` no lugar de `np.roll`.

[RESULTADO EXPERIMENTAL] `test_operators` (25 verificações) aprovado em Debug
e Release, sem avisos; validação cruzada 124/124, com as 120 comparações de
campos idênticas bit a bit ao Python; `tests.test_fortran_operators` 4/4.

## Checkpoint da microetapa 10.5

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/operators.f90`, ramos em `run_component`,
  `tests/fortran/test_operators.f90`,
  `experiments/fortran/validacao/valida_operadores.py`,
  `tests/test_fortran_operators.py`.
- **VALIDADO:** CTest nos dois perfis; 120/120 bit a bit; NaN rejeitado nos
  dois códigos.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-operadores-10-5.md`;
  `experiments/fortran/resultados/operadores/validacao_operadores.json`.
- **METODOLOGIA:** 3.3 e 3.5.
- **DECISÕES:** `check_scalar_field` público para reuso.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.6 — equação do calor explícita.

## Microetapa 10.6 — equação do calor explícita

[DECISÃO DE IMPLEMENTAÇÃO] `heat_explicit_mod` (`src/fortran/heat_explicit.f90`)
traduz `stable_time_step` e `heat_step` com as mesmas expressões do Python.

[RESULTADO EXPERIMENTAL] `test_heat_explicit` (14 verificações) aprovado em
Debug e Release, sem avisos; validação cruzada 34/34: passos temporais e
trajetórias do Exercício 12.2 (1, 10, 100 e 404 passos) idênticos bit a bit;
`tests.test_fortran_heat_explicit` 3/3.

## Checkpoint da microetapa 10.6

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/heat_explicit.f90`, ramos em `run_component`,
  `tests/fortran/test_heat_explicit.f90`,
  `experiments/fortran/validacao/valida_calor_explicito.py`,
  `tests/test_fortran_heat_explicit.py`.
- **VALIDADO:** CTest nos dois perfis; 34/34, todas as comparações bit a bit.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-calor-explicito-10-6.md`;
  `experiments/fortran/resultados/calor_explicito/validacao_calor_explicito.json`.
- **METODOLOGIA:** 3.3 e 3.5.
- **DECISÕES:** nenhuma nova.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.7 — ADI e Helmholtz.

## Microetapa 10.7 — ADI e Helmholtz

[DECISÃO DE IMPLEMENTAÇÃO] `adi_mod` (`src/fortran/adi.f90`) e
`heat_implicit_mod` (`src/fortran/heat_implicit.f90`) traduzem `adi.py` e
`heat_implicit.py`. $\beta=\kappa\Delta t/(2h^2)$ é calculado por
`fraction`/`exponent`/`scale`, equivalentes a `frexp`/`ldexp`. A varredura em
$y$ usa `transpose` (revisão da 10.1: sem otimização prematura).

[RESULTADO EXPERIMENTAL] `test_adi` (34 verificações) aprovado em Debug e
Release, sem avisos; validação cruzada 34/34, com as 28 comparações de campos
e históricos idênticas bit a bit; resíduo do operador fatorado
$\le1{,}28\times10^{-14}$; `tests.test_fortran_adi` 3/3.

## Checkpoint da microetapa 10.7

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/adi.f90`, `src/fortran/heat_implicit.f90`,
  ramos em `run_component`, `tests/fortran/test_adi.f90`,
  `experiments/fortran/validacao/valida_adi.py`, `tests/test_fortran_adi.py`.
- **VALIDADO:** CTest nos dois perfis; 34/34; parada de `solve_heat` igual.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-adi-calor-implicito-10-7.md`;
  `experiments/fortran/resultados/adi/validacao_adi.json`.
- **METODOLOGIA:** 3.3, 3.5 e 3.6.
- **DECISÕES:** teste de estouro por metades exatas; `transpose` em $y$.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.8 — Poisson e FFT.

## Microetapa 10.8 — Poisson e FFT

[DECISÃO DE IMPLEMENTAÇÃO]

- `poisson_fft_mod` (`src/fortran/poisson_fft.f90`) traduz `poisson_fft.py`.
- A FFT é o subconjunto complexo do fftpack da fortran-lang, copiado em
  `src/fortran/third_party/fftpack/` (commit `0fffe7c`, MIT) e compilado como
  biblioteca própria.
- **Correção da 10.1:** a tag `v4.0.0` é o FORTRAN 77 de domínio público; a
  licença MIT só vale para a versão modernizada adotada.
- Normalização (`zfftb(zfftf(x)) = n x`) e ordem dos modos (`fftfreq`)
  verificadas.
- `reductions_mod` reproduz a soma *pairwise* do NumPy (bit a bit), usada nas
  médias que entram na trajetória.
- O Poisson híbrido `poisson.py` não foi traduzido: o solver não o usa.

[RESULTADO EXPERIMENTAL] `test_poisson_fft` (23 verificações) aprovado em
Debug e Release, sem avisos; validação cruzada 84/84:

- somas idênticas bit a bit;
- autovalores até 2 ulp;
- FFT2/IFFT2 até $5{,}8\times10^{-16}$ relativo;
- Poisson até $2{,}15\times10^{-15}$ relativo, com resíduo
  $\le1{,}3\times10^{-13}\max|Q|$;
- `tests.test_fortran_poisson` 3/3.

## Checkpoint da microetapa 10.8

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/poisson_fft.f90`, `src/fortran/reductions.f90`,
  `src/fortran/third_party/fftpack/` (17 arquivos, `LICENSE`, `README.md`),
  CMake (`fftpack_third_party`), ramos em `run_component`,
  `tests/fortran/test_poisson_fft.f90`,
  `experiments/fortran/validacao/valida_poisson.py`,
  `tests/test_fortran_poisson.py`.
- **VALIDADO:** CTest nos dois perfis; 84/84 dentro de
  $64\max(\varepsilon,s_{ulp})$.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-poisson-fft-10-8.md`;
  `experiments/fortran/resultados/poisson/validacao_poisson.json`.
- **METODOLOGIA:** 3.3, 3.5 e 3.6.
- **DECISÕES:** fftpack `0fffe7c`; soma pairwise do NumPy; sem Poisson híbrido.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.9 — projeção.

## Microetapa 10.9 — projeção

[DECISÃO DE IMPLEMENTAÇÃO] `projection_mod` (`src/fortran/projection.f90`)
traduz `project_velocity` e `_projection_rhs`, com o ajuste da média dentro do
arredondamento (soma *pairwise*), os dois ramos do fator da pressão e apenas o
Poisson FFT2.

[RESULTADO EXPERIMENTAL] `test_projection` (26 verificações) aprovado em
Debug e Release, sem avisos; validação cruzada 34/34 nos 13 casos da 7.5 e em
dois campos aleatórios $64^2$:

- RHS idêntico bit a bit;
- campos até $1{,}98\times10^{-15}$ relativo;
- divergência final dentro do limite;
- `tests.test_fortran_projection` 4/4.

## Checkpoint da microetapa 10.9

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/projection.f90`, ramos em `run_component`,
  `tests/fortran/test_projection.f90`,
  `experiments/fortran/validacao/valida_projecao.py`,
  `tests/test_fortran_projection.py`.
- **VALIDADO:** CTest nos dois perfis; 34/34.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-projecao-10-9.md`;
  `experiments/fortran/resultados/projecao/validacao_projecao.json`.
- **METODOLOGIA:** 3.3 e 3.5.
- **DECISÕES:** escala natural das velocidades de entrada no critério.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.10 — termos convectivos, CFL e integração
  temporal.

## Microetapa 10.10 — termos convectivos, CFL e integração temporal

[DECISÃO DE IMPLEMENTAÇÃO] `convection_mod`, `time_integration_mod` e
`predictor_mod` traduzem `convective_terms`, `adams_bashforth` e
`predictor`, com históricos opcionais e ADI preparado opcional
($\kappa=1/Re$). O CFL só existe nos diagnósticos do solver Python e é
traduzido na 10.11.

[RESULTADO EXPERIMENTAL] `test_predictor` (17 verificações) aprovado em
Debug e Release, sem avisos. A validação cruzada passou em 24/24: as 22
comparações de campos (convecção, AB2 e preditor, inclusive malhas $64^2$ com
$Re=1000$) são idênticas bit a bit, e `tests.test_fortran_predictor` passou
em 3/3.

## Checkpoint da microetapa 10.10

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/convection.f90`,
  `src/fortran/time_integration.f90`, `src/fortran/predictor.f90`, ramos em
  `run_component`, `tests/fortran/test_predictor.f90`,
  `experiments/fortran/validacao/valida_preditor.py`,
  `tests/test_fortran_predictor.py`.
- **VALIDADO:** CTest nos dois perfis; 24/24.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-conveccao-preditor-10-10.md`;
  `experiments/fortran/resultados/preditor/validacao_preditor.json`.
- **METODOLOGIA:** 3.3 e 3.5.
- **DECISÕES:** CFL validado com os diagnósticos do solver (10.11).
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.11 — solver completo.

## Microetapa 10.11 — solver completo

[DECISÃO DE IMPLEMENTAÇÃO] `navier_stokes_mod` traduz
`prepare_navier_stokes`, `_zero_mean`, `advance_step`, `_diagnostics` e
`solve_navier_stokes`, com o estado em um tipo derivado e os diagnósticos em
uma tabela $13\times(N+1)$. Os blocos `np.errstate(raise)` viram regiões IEEE
sem interrupção, com os sinalizadores consultados ao final. Assim, overflow
é informado por stat nos dois perfis.

[RESULTADO EXPERIMENTAL] `test_navier_stokes` (32 verificações) aprovado em
Debug e Release, sem avisos. A validação cruzada passou em 16/16: casos
acoplados $8\times6$ e $32\times24$ com até 50 passos e configurações KH e
dipolo $64^2$ com 20 passos. Os campos ficaram até $3{,}08\times10^{-13}$
relativo, abaixo de $G\varepsilon$ e de $L=64NG\varepsilon$. Os diagnósticos
ficaram até $2{,}9\times10^{-16}$, com o CFL dentro de $64\varepsilon$ em todos
os passos. `tests.test_fortran_navier_stokes` passou em 4/4.

## Checkpoint da microetapa 10.11

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/navier_stokes.f90`, ramo
  `solve_navier_stokes` em `run_component`,
  `tests/fortran/test_navier_stokes.f90`,
  `experiments/fortran/validacao/valida_navier_stokes.py`,
  `tests/test_fortran_navier_stokes.py`.
- **VALIDADO:** CTest nos dois perfis; 16/16.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-solver-navier-stokes-10-11.md`;
  `experiments/fortran/resultados/navier_stokes/validacao_navier_stokes.json`.
- **METODOLOGIA:** 3.3 e 3.5.
- **DECISÕES:** regiões IEEE equivalentes a `np.errstate(raise)`; NaN no lugar
  de `None`; $G$ medido no horizonte de cada caso pelo método da 10.1.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.12 — escalar passivo e diagnósticos.

## Microetapa 10.12 — escalar passivo e diagnósticos

[DECISÃO DE IMPLEMENTAÇÃO] `passive_scalar_mod` traduz `convective_flux`,
`prepare_passive_scalar`, `initial_scalar_state`, `advance_scalar` e
`scalar_diagnostics` (eq. 12.61; AB2 e Crank–Nicolson/ADI com
$\kappa=1/Pe$). `case_diagnostics_mod` traduz `measure`, os 13 diagnósticos
por passo dos casos físicos. As regiões IEEE da 10.11 passaram a ser
públicas e são reutilizadas. Nenhuma outra linha de `navier_stokes_mod`
mudou.

[RESULTADO EXPERIMENTAL] `test_passive_scalar` (47 verificações) passou em
Debug e Release, sem avisos. A validação cruzada passou em 46/46. Com as
mesmas velocidades de entrada, fluxo, diagnósticos, `measure` e 20 passos de
`advance_scalar` nos casos KH e dipolo $64^2$ ficaram idênticos bit a bit, e
a deriva de massa foi nula. `tests.test_fortran_passive_scalar` passou em
4/4.

## Checkpoint da microetapa 10.12

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/passive_scalar.f90`,
  `src/fortran/case_diagnostics.f90`, ramos `convective_flux`,
  `advance_scalar`, `scalar_diagnostics` e `measure` em `run_component`,
  `tests/fortran/test_passive_scalar.f90`,
  `experiments/fortran/validacao/valida_passive_scalar.py`,
  `tests/test_fortran_passive_scalar.py`.
- **VALIDADO:** CTest nos dois perfis; 46/46.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-escalar-passivo-10-12.md`;
  `experiments/fortran/resultados/escalar_passivo/validacao_passive_scalar.json`.
- **METODOLOGIA:** 3.3 e 3.5.
- **DECISÕES:** velocidades do solver Python como entrada comum, para isolar o
  escalar; posições dos núcleos mantidas no pós-processamento Python.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.13 — Taylor–Green.

## Microetapa 10.13 — Taylor–Green

[DECISÃO DE IMPLEMENTAÇÃO] Não houve código Fortran novo de produção. O
script `experiments/fortran/validacao/valida_taylor_green.py` reutiliza o
script da etapa 9 e substitui, só durante a execução, a função `_resolver`
por uma versão que integra no Fortran (`solve_navier_stokes` da 10.11). Os
blocos `_espacial`, `_temporal` e `_evolucao` rodam sem alteração e aplicam
os critérios do Python. `main` não é chamado, e o CSV e as figuras da etapa 9
ficam intactos. O critério de trajetória é o da seção 6.1 da 10.1: erro
contra a solução analítica e ordens de convergência.

[RESULTADO EXPERIMENTAL] Os critérios da etapa 9 foram atendidos nos dois
perfis. As ordens espaciais ficaram entre 1,9908 e 2,0039 para
$u,v,p,\omega$, e as temporais das velocidades entre 2,0001 e 2,0042. Os
24 388 registros de diagnósticos são idênticos byte a byte em Debug e
Release. Em relação ao CSV da etapa 9, as ordens espaciais diferem até
$1{,}7\times10^{-12}$, as temporais até $9{,}8\times10^{-8}$ e os erros L2
contínuos até $7{,}7\times10^{-13}$ relativos. `test_taylor_green`
(23 verificações) passou nos dois perfis, sem avisos, e
`tests.test_fortran_taylor_green` passou em 20/20.

[INTERPRETAÇÃO] A diferença maior nas ordens temporais vem de cancelamento.
O erro temporal é a diferença entre duas soluções numéricas, de até
$4\times10^{-9}$, e a discrepância da FFT entre os códigos é de
$\approx4\times10^{-16}$. A ordem temporal próxima de 1 da pressão bruta
aparece também no Python e vem da defasagem de meio passo.

## Checkpoint da microetapa 10.13

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `experiments/fortran/validacao/valida_taylor_green.py`,
  `tests/fortran/test_taylor_green.f90` (incluído no CMake),
  `tests/test_fortran_taylor_green.py`.
- **VALIDADO:** CTest `test_taylor_green` nos dois perfis; critérios de
  `valida_taylor_green.py` com o Fortran; 20/20 nos testes Python.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-taylor-green-10-13.md`;
  `experiments/fortran/resultados/taylor_green/`.
- **METODOLOGIA:** 3.5 e 3.6.
- **DECISÕES:** substituição temporária de `_resolver` em vez de duplicar o
  script; estados intermediários por execuções independentes, conferidas
  contra o prefixo da execução longa.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.14 — casos físicos.

## Microetapa 10.14 — casos físicos

[DECISÃO DE IMPLEMENTAÇÃO] `initial_conditions_mod` traduz as condições
iniciais de Kelvin–Helmholtz e dos dipolos (eqs. 12.62–12.66) e a projeção
inicial. O programa `app/run_case.f90` repete o laço de `simulate_case`. O
estado inicial é construído em Fortran. $\Delta t$, o número de passos e os
passos dos instantes armazenados vêm do `configuracao*.json` da etapa 9
(seção 4.2 da 10.1). A referência são os resultados Python salvos, sem nova
simulação.

[RESULTADO EXPERIMENTAL] As seis configurações foram aprovadas nos dois
perfis (12/12), com registros e campos idênticos byte a byte entre Debug e
Release. As diferenças relativas dos campos ficaram entre
$2{,}2\times10^{-15}$ e $1{,}6\times10^{-14}$, com $L=64NG\varepsilon$ entre
$8{,}5\times10^{-12}$ e $6{,}4\times10^{-10}$. A condição inicial ficou
abaixo de $64\varepsilon$. No Fortran, a divergência máxima foi
$1{,}8\times10^{-13}$, a deriva de massa de $\chi$ $2{,}2\times10^{-16}$ e o
CFL ficou abaixo do alvo. As posições dos núcleos coincidiram.
`test_initial_conditions` (26 verificações) passou nos dois perfis, e
`tests.test_fortran_casos_fisicos` passou em 5/5.

[INTERPRETAÇÃO] A equivalência é numérica e vale dentro da tolerância, não
bit a bit, por causa da FFT. A reprodução física das Figuras 12.5–12.8 não foi
reavaliada e continua sendo a da etapa 9. $\psi_0=\pm0{,}1$ permanece
hipótese experimental.

## Checkpoint da microetapa 10.14

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `src/fortran/initial_conditions.f90`,
  `src/fortran/app/run_case.f90`, `tests/fortran/test_initial_conditions.f90`,
  `experiments/fortran/validacao/valida_casos_fisicos.py`,
  `experiments/fortran/validacao/visualiza_casos_fisicos.py`,
  `tests/test_fortran_casos_fisicos.py`.
- **VALIDADO:** CTest `test_initial_conditions` nos dois perfis; 12/12; 5/5.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-casos-fisicos-10-14.md`;
  `experiments/fortran/resultados/casos_fisicos/`.
- **METODOLOGIA:** 3.5, 3.6 e 3.8.
- **DECISÕES:** parâmetros temporais herdados da etapa 9; núcleos, figuras e
  exportação no pós-processamento Python.
- **PENDÊNCIAS:** nenhuma.
- **PRÓXIMO PASSO:** microetapa 10.15 — auditoria final e regressão completa.

## Microetapa 10.15 — auditoria final e regressão completa

[RESULTADO EXPERIMENTAL] Resultados da auditoria (registro
`resultado-auditoria-final-10-15.md`; evidências em
`experiments/fortran/resultados/auditoria_final/`):

- **Integridade da referência:** os 15 módulos Python têm SHA-256 iguais à
  baseline da 10.1 e ao commit `b2ed867`, e os 29 arquivos de teste
  anteriores estão inalterados.
- **Evidências da etapa 9:** 99 dos 100 arquivos do inventário são
  idênticos. O `README.md` de resultados difere por uma nota documental
  escrita na 10.1, que já está em `b2ed867`.
- **Compilação limpa:** Debug e Release compilaram com 0 avisos e 0 erros, e
  o CTest aprovou 14/14 em cada perfil (360 verificações nativas, mais as 31
  propriedades de `test_precision`).
- **Validações cruzadas:** as 13 foram aprovadas nos dois perfis. A
  calibração de trajetórias da 10.1 foi reutilizada, sem nova simulação. As
  evidências regeneradas diferiram só em metadados e foram restauradas.
- **Regressão Python:** `-W error` executou 315 testes, todos aprovados, sem
  falhas, erros nem testes ignorados. São os 258 da baseline anterior,
  preservados, mais 57 novos de 10.4–10.14.

[DECISÃO DE IMPLEMENTAÇÃO] Auditoria documental:

- as referências ao Fortran 2018 foram corrigidas para Fortran 2008. Só o
  fftpack de terceiros é compilado com `-std=f2018 -w`;
- o FFTPACK adotado é o commit `0fffe7c`, licença MIT;
- o Poisson híbrido não foi migrado, por não integrar o solver principal;
- as pendências resolvidas foram marcadas nos checkpoints.

## Checkpoint da microetapa 10.15

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** `experiments/fortran/validacao/audita_integridade.py`;
  revisão documental desta nota e do registro da 10.1.
- **VALIDADO:** compilação limpa nos dois perfis; CTest 14/14 × 2; 13
  validações cruzadas; regressão 315/315; integridade da baseline.
- **EVIDÊNCIAS:** `experiments/fortran/registros/resultado-auditoria-final-10-15.md`;
  `experiments/fortran/resultados/auditoria_final/`.
- **METODOLOGIA:** 3.5, 3.6, 3.8 e 3.9.
- **PENDÊNCIAS:** nenhuma.

## Checkpoint final da etapa 10

**🟢 CHECKPOINT — ETAPA 10 CONCLUÍDA**
- **STATUS:** as 15 microetapas (10.1–10.15) estão concluídas, sem teste
  falhando, teste ignorado ou erro não explicado.
- **IMPLEMENTADO:** 17 módulos Fortran:
  - 14 correspondem aos 15 módulos Python, todos exceto `poisson.py`;
  - 3 são auxiliares: `precision_mod`, `reductions_mod` (somas *pairwise*)
    e `case_diagnostics_mod` (`measure`).

  Há também os programas `run_component` e `run_case`, 14 programas de teste
  nativos, 13 validações cruzadas e 13 módulos `test_fortran_*`.
- **EQUIVALÊNCIA:**
  - bit a bit nos componentes sem FFT, exceto 1 ulp no Thomas periódico
    complexo;
  - dentro das tolerâncias da 10.1 onde a FFT entra;
  - Taylor–Green dentro dos critérios analíticos e de ordem da etapa 9;
  - seis casos físicos dentro de $64NG\varepsilon$, com diferenças até
    $1{,}6\times10^{-14}$.
- **LIMITES:** a reprodução física das figuras do livro continua sendo a da
  etapa 9, e $\psi_0=\pm0{,}1$ permanece hipótese experimental. O desempenho
  não foi medido.
- **PRÓXIMO PASSO:** etapa 11 (refinamento, convergência e desempenho),
  quando o autor decidir iniciá-la. Não foi iniciada.
