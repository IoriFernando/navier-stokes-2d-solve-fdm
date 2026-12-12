# Microetapa 10.1 — auditoria da referência Python e planejamento da migração para Fortran

Registro técnico. Nenhum código Fortran foi escrito nesta microetapa e nenhum
algoritmo Python foi alterado. Nenhuma das seis simulações físicas da etapa 9
foi repetida.

## 1. Baseline Python

[RESULTADO EXPERIMENTAL] Estado do repositório em 09/12/2026:

- ramo `monografia`; último commit `3af9082e73c8599317d45086144eeacc65e4fb37`
  (`feat: conclui a etapa 8 do solver de Navier-Stokes`);
- a árvore de trabalho não está limpa: 25 arquivos modificados, 8 removidos e
  28 caminhos não rastreados. Toda a etapa 9 está fora do Git, incluindo
  `src/python/initial_conditions.py`, `src/python/passive_scalar.py`, 13
  arquivos de teste novos e `experiments/solver/` reorganizado;
- Python 3.10.11, NumPy 2.2.6, Matplotlib 3.10.9.

[DECISÃO DE IMPLEMENTAÇÃO] Como o commit não identifica a referência validada,
a baseline fica identificada pelo SHA-256 dos 15 módulos de `src/python/`
(1532 linhas no total):

| Módulo | SHA-256 |
| --- | --- |
| adi.py | c8b3764664ac59a8d404ddaef2b1b1c1d00160cc4be2f62d895e51db10f317a2 |
| convection.py | 153cb23c4f7e6c6f72885751813a2f88103322164c6adb426071d328540d4c7a |
| grid.py | 13478dd50f6d20bc678785c663ccc1222bc8d3eed7e17e533cd0721d52205b30 |
| heat_explicit.py | 71dfa77cafbb9e6468b55ec728e7a44516755c0cac7707369e40dea7028e7297 |
| heat_implicit.py | f8f34711e031100398a6e2206a20f6da2359f5bfe2f1bb1a23cbd8530310a8a3 |
| initial_conditions.py | b78123b9221702ed99c802441bc9cb679c892fbce795f1bfc32c6553f6dd7086 |
| navier_stokes.py | 7a52b522b07eb5739ad9db6933a5a752223c7939d7222e4bca3368c021119974 |
| operators.py | 923576bbf8143177095e27d6e4ec8430a837c97384d4bc742755e22935d6b749 |
| passive_scalar.py | 52aa56834e00eb0311ff5bf6c9199d3aaed361575302620ff397c0e5a869cd8e |
| poisson.py | 502247fe06636c55bad5a6e59d4289c14ab5b9e6d17d69c074712d21d36eedac |
| poisson_fft.py | 23222ecae403a1d83fd4ff9aa63618f260af45ff9a022ca6b34354fbccfbf0cc |
| predictor.py | 8bf817802fecb91db919e5eba0d0aca0631a302b363241b2ed57a6f5a7dc3a76 |
| projection.py | c45617bcca03a0a92957dec1e63f178f7c805f4273b51fc7c466cce50e628233 |
| thomas.py | bb2900dde5e5c04545e4eb22424e9b7443d1362aafd364005cd0118bc4197516 |
| time_integration.py | de120fd862fd3fc7d4e5649471a4018af923424e74be78a2e937f71fe705c0ec |

[RESULTADO EXPERIMENTAL] Regressão executada com
`.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v`:
`Ran 248 tests in 46.214s — OK`. Os 248 testes terminaram com `ok`; não
houve falha, erro nem teste ignorado.

[RESULTADO EXPERIMENTAL] Evidências da etapa 9 conferidas sem alteração:

- `resumo_validacao.json`: 6 configurações, `validacao_numerica: true`,
  divergência máxima $1{,}7053\times10^{-13}$, deriva máxima das médias
  $4{,}135\times10^{-18}$ e deriva máxima de massa $2{,}2205\times10^{-16}$;
- `inventario_evidencias.csv`: 101 linhas (100 após apagar o zip) (`arquivo`, `bytes`, `sha256`);
- `consolidacao_etapa09/figuras/`: 4 figuras comparativas e 6 painéis de quatro
  instantes;
- `resultados_anteriores_etapa09.zip`: arquivo do material anterior, conferido aqui e apagado depois por decisão do autor (09/12/2026). Os 18 GIFs permanecem em `resultados/caso*/figuras/`.

[INTERPRETAÇÃO] Não há regressão. Pelo critério do roteiro, a migração pode
ser planejada.

[RESULTADO EXPERIMENTAL] Fechamento da pendência: a etapa 9 foi registrada no
commit `b2ed867f28e09fe9cf9341244d9cfb3e0698bf64`
(`feat: conclui a etapa 9 dos casos físicos e consolidação`), com 162 arquivos (sem o zip apagado):
`src/python`, `tests`, `experiments/solver`, notas `09-*` e capítulos `.md`.
Ficaram fora os `.tex` da monografia e os PDFs novos de `docs/referencias`. Os
SHA-256 da tabela acima correspondem aos arquivos desse commit.

## 2. Ambiente para Fortran

[RESULTADO EXPERIMENTAL] Ferramentas encontradas no `PATH` (nada foi
instalado):

| Ferramenta | Situação |
| --- | --- |
| gfortran | GNU Fortran 13.2.0 (MinGW-W64 x86_64-ucrt-posix-seh), em `C:\Strawberry\c\bin` |
| CMake, Ninja, `gmake`/`mingw32-make` | presentes no mesmo diretório |
| `make`, `fpm`, `ifx`, `ifort`, `flang` | ausentes |
| FFTW3 (bibliotecas ou cabeçalhos) | não encontrada em `C:\Strawberry\c\lib` nem em `include` |
| SciPy, f2py com Meson | ausentes no `.venv` |

### 2.1 Verificação da cadeia de compilação

[RESULTADO EXPERIMENTAL] Um programa mínimo foi compilado e executado **fora do
repositório** (no diretório temporário da sessão), sem criar arquivos `.f90` no
projeto. Ferramentas: CMake 3.29.2 com o gerador Ninja 1.12.0 e gfortran
13.2.0. Flags do perfil de validação:
`-std=f2018 -O0 -g -fcheck=all -ffpe-trap=invalid,zero,overflow -Wall -Wextra`.

> Nota da 10.15: o padrão foi revisto na 10.2 para Fortran 2008 (`-std=f2008`), e os
> perfis adotados estão no registro da 10.2.

O programa:

- leu `nx`, `ny` e `lx` de um `namelist`;
- leu um campo $5\times4$ gravado pelo NumPy em ordem Fortran
  (`ravel(order='F').tofile`) por acesso *stream*;
- calculou $\delta_{2x}f$ com as tabelas `ip` e `im`;
- verificou a finitude com `ieee_is_finite`;
- gravou o resultado.

Resultados:

- a configuração, a compilação e a ligação terminaram sem erro;
- `epsilon(1.0_real64)` $=2{,}2204460492503131\times10^{-16}$;
- o elemento `f(1,2)` lido pelo Fortran é igual a `f[0,1]` do NumPy;
- a derivada Fortran coincidiu **bit a bit** com
  `(np.roll(f,-1,0)-np.roll(f,1,0))/(2*dx)` (diferença máxima 0,0).

[INTERPRETAÇÃO] Isso confirma, no ambiente atual, a correspondência de índices
`[i,j]` → `(i+1,j+1)`, o intercâmbio por *stream* em ordem Fortran e a
viabilidade de CMake e Ninja. A igualdade bit a bit vale para esse operador de
poucas operações. Ela não é exigida em geral.

## 3. Arquitetura Python auditada

### 3.1 Convenções comuns

- [RESULTADO EXPERIMENTAL] Todos os campos têm forma `(Nx, Ny)`, com `x` no
  eixo 0 e `y` no eixo 1, em `float64`. Nenhum campo é estendido por células
  fantasma.
- [RESULTADO EXPERIMENTAL] Malha escalonada de `grid.py`. Para `i, j = 0..N-1`:
  - $p$ e $\chi$ ficam nos centros: `(x_secondary[i], y_secondary[j])`, com
    $x=(i+\tfrac12)\Delta x$;
  - $u$ fica na face oeste: `(x_primary[i], y_secondary[j])`, com $x=i\Delta x$;
  - $v$ fica na face sul: `(x_secondary[i], y_primary[j])`;
  - $\omega$ fica no vértice sudoeste: `(x_primary[i], y_primary[j])`.
- [RESULTADO EXPERIMENTAL] A periodicidade é dupla e implementada por
  `np.roll`: `np.roll(f, -1, axis=0)[i] = f[(i+1) mod Nx]`. A malha exige
  $N_x, N_y\ge3$.
- [RESULTADO EXPERIMENTAL] As preparações reutilizáveis são `dataclass`
  imutáveis (`PreparedAdi`, `PreparedPoissonFFT`, `PreparedPoisson`) ou
  tuplas de fatorações do Thomas. O estado do solver é um `dict`.
- [RESULTADO EXPERIMENTAL] Erros:
  - entrada inválida gera `ValueError`;
  - resultado não finito gera `FloatingPointError`;
  - pivô ou denominador cíclico com $|d|<10^{-12}$ gera `ZeroDivisionError`;
  - os blocos `np.errstate(over/invalid/divide="raise")` transformam exceções
    IEEE em erro.
- [RESULTADO EXPERIMENTAL] Dependências externas do núcleo: apenas NumPy,
  incluindo `numpy.fft` (pocketfft). Matplotlib só aparece em `experiments/`.

### 3.2 Grafo de dependências internas

```text
thomas ─┬─> adi ─┬─> heat_implicit
        │        ├─> predictor ──┐
        │        └─> passive_scalar
        └─> poisson ──────────┐  │
grid ─> operators ─┬─> convection ─> predictor
                   ├─> heat_explicit
                   ├─> projection <── poisson, poisson_fft
                   └─> initial_conditions <── poisson_fft
time_integration ─> predictor, passive_scalar
navier_stokes <── adi, operators, poisson_fft, predictor, projection
```

[RESULTADO EXPERIMENTAL] O solver integrado (`navier_stokes.py`) usa
`poisson_fft`. O Poisson híbrido (`poisson.py`: FFT em $x$ e Thomas cíclico em
$y$, como no livro) é aceito por `project_velocity`, mas não pelo solver de
produção.

### 3.3 Algoritmo de um passo (`advance_step`)

1. **A:** $H^n=$ `convective_terms(u,v)` (eqs. 12.31–12.32); AB2 por
   `adams_bashforth`, com Euler no primeiro passo.
2. **B:** $\mathrm{RHS}=\Delta t\,[-G_hp^n+H_{AB2}+L_hu^n/Re]$;
   $\delta u=$ `solve_adi` (dois Thomas cíclicos com $\beta=\Delta t/(Re\,h^2)$,
   eqs. 12.33–12.36); $u^*=u^n+\delta u$.
3. **C:** $L_h\phi=D_hu^*/\Delta t$ por FFT2. A média do RHS é ajustada
   somente dentro do limite de arredondamento.
4. **D–E:** $u^{n+1}=u^*-\Delta t\,G_h\phi$ e
   $p^{n+1}=p^n+\phi-\tfrac{\Delta t}{2Re}L_h\phi$ (eq. 12.55); depois a média
   da pressão é zerada.
5. Diagnósticos por passo: divergência máxima e normalizada, energia cinética,
   momentos, CFL $=\Delta t(\max|u|/\Delta x+\max|v|/\Delta y)$,
   pressão média e $\max|u|$, $\max|v|$.

O escalar passivo (`advance_scalar`) é avançado depois, com as velocidades
novas: AB2 em $H_\chi=D_h(\chi u)$ e Crank–Nicolson/ADI com $\kappa=1/Pe$.

## 4. Mapeamento Python → Fortran

[DECISÃO DE IMPLEMENTAÇÃO] Proposta preliminar:

- **Arquivos:** o arquivo `.f90` mantém o nome do módulo Python.
- **Módulos:** o módulo Fortran recebe o sufixo `_mod`. Em Fortran, um módulo
  não pode ter o mesmo nome de um procedimento que ele contém, como `thomas`.
- **Procedimentos:** preservam os nomes Python sempre que possível.

Assim, `poisson_fft.py` corresponde a `poisson_fft.f90` (módulo
`poisson_fft_mod`). O roteiro cita `poisson_solver.f90` apenas como exemplo.

Abreviações das colunas: E/S = entradas e saídas; T = tradução; V =
equivalência; R = riscos.

### 4.1 Núcleo numérico (será traduzido)

| Arquivo Python | Função Python | Responsabilidade matemática | Módulo Fortran | Procedimento Fortran | E/S | Dependências | Estratégia de tradução | Testes de equivalência | Riscos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| thomas.py | `thomas`, `prepare_thomas`, `solve_thomas`, `_factor_tridiagonal`, `_solve_tridiagonal` | Eliminação de Gauss tridiagonal sem pivotamento | `thomas_mod` | `thomas`, `prepare_thomas`, `solve_thomas` | diagonais `a(n-1)`, `b(n)`, `c(n-1)`; RHS real; saída `x(n)`; fatores em tipo derivado `tridiagonal_factors` | — | Subrotinas com `intent`, fatores `allocatable` e `stat` para pivô nulo | Solução conhecida, resíduo, comparação com `numpy.linalg.solve` e com a saída Python para o mesmo RHS | Pivô pequeno e limite $10^{-12}$ |
| thomas.py | `cyclic_thomas`, `prepare_cyclic_thomas`, `solve_cyclic_thomas`, `solve_cyclic_thomas_batch` | Tridiagonal periódica por correção de posto um (Sherman–Morrison) | `thomas_mod` | `prepare_cyclic_thomas`, `solve_cyclic_thomas`, `solve_cyclic_thomas_batch` | `a, b, c, d` de tamanho $n\ge3$, com `a(1)` e `c(n)` nos cantos; lote `(n, m)` | `thomas` | Mesma ordem de operações de `_prepare_cyclic_thomas`; o lote varre colunas contíguas | Os 14 casos de `test_cyclic_thomas.py`, resíduo e diferença Python × Fortran | Denominador $1+z_1+z_n$ próximo de zero; o lado direito complexo só é necessário se o Poisson híbrido for traduzido |
| grid.py | `create_grid`, `periodic_index` | Malha uniforme escalonada e índice periódico | `grid_mod` | `create_grid`, `periodic_index` | $L_x, L_y, N_x, N_y$; tipo `grid_type` com $\Delta x$, $\Delta y$, coordenadas e tabelas de vizinhos | — | O `dict` vira tipo derivado; índices de 1 a $N$; `periodic_index` = `modulo(i-1,n)+1` | Coordenadas idênticas a `np.arange(n)*dx` | Diferença entre índices de base 0 e base 1 |
| operators.py | `derivative_x`, `derivative_y`, `laplacian`, `pressure_gradient`, `divergence`, `vorticity` | $\delta_{2x}$, $\delta_{2y}$, $L_h$, $G_h$, $D_h$ e $\omega_h$ escalonados | `operators_mod` | mesmos nomes | campos `(nx,ny)`; saída na posição de cada operador | `grid_mod` | Laços `do j` externo e `do i` interno, com vizinhos `ip(i)`, `im(i)`. Preservar `/dx/dx` no Laplaciano | Campos trigonométricos de `test_operators.py`, identidade $D_hG_h=L_h$ e $\|F-P\|_\infty$ | Mudar a ordem da divisão altera o último bit |
| time_integration.py | `adams_bashforth` | $\tfrac32H^n-\tfrac12H^{n-1}$, com partida por Euler | `time_integration_mod` | `adams_bashforth` | `H_atual`, `H_anterior` opcional | — | `present()` substitui `None`. Preservar `atual+(0.5*atual-0.5*anterior)` | Casos de `test_time_integration.py` | Mudança da forma algébrica |
| convection.py | `convective_terms` | $H_u$, $H_v$ conservativos (12.31–12.32) | `convection_mod` | `convective_terms` | $u$, $v$ → $H_u$, $H_v$ nas faces | `grid_mod` | Fluxos $f_{xx}$, $f_{yy}$ nos centros e $f_{xy}$ nos vértices, como no Python | Campos de `valida_conveccao` e diferença elemento a elemento | Ordem das médias |
| adi.py | `prepare_adi`, `_prepare_direction`, `solve_adi` | $(I-\beta_x\delta_{xx})(I-\beta_y\delta_{yy})\delta u=\mathrm{RHS}$ | `adi_mod` | `prepare_adi`, `solve_adi` | malha, $\Delta t$, $\kappa$ → `adi_type`; RHS `(nx,ny)` → $\delta u$ | `thomas_mod`, `grid_mod` | $\beta$ por `fraction`/`exponent`/`scale` (equivalentes a `frexp`/`ldexp`); varredura em $x$ por colunas e em $y$ sem transpor | `test_adi.py` e caso analítico do calor | Transposição custosa; $\beta$ diferente no último bit |
| heat_implicit.py | `heat_step`, `solve_heat` | Calor por CN/ADI incremental | `heat_implicit_mod` | `heat_step`, `solve_heat` | $u$, fonte, $\Delta t$, $\kappa$ → $u^{n+1}$ e histórico | `adi_mod`, `operators_mod` | Tradução direta | Caso periódico analítico (`caso_periodico`) | Baixo |
| heat_explicit.py | `stable_time_step`, `heat_step` | Euler explícito e limite de estabilidade difusivo | `heat_explicit_mod` | mesmos nomes | idem | `operators_mod` | Opcional; baixo custo; valida $L_h$ em evolução temporal | `valida_calor_explicit` | Baixo |
| poisson_fft.py | `prepare_poisson_fft`, `_direction_eigenvalues`, `solve_poisson_fft` | $L_h\phi=Q$ periódico; autovalores $-(2\sin(\pi k/N)/h)^2$; média nula | `poisson_fft_mod` | `prepare_poisson_fft`, `solve_poisson_fft` | $N_x, N_y, \Delta x, \Delta y$ → `poisson_fft_type`; RHS → $\phi$ | biblioteca FFT (seção 5.4) | Checar a compatibilidade com $64\varepsilon$; zerar o modo $(0,0)$; dividir pelos autovalores; descartar a parte imaginária | `test_poisson_fft.py`, resíduo $\le10^{-12}\max|Q|$ e diferença Python × Fortran | Arredondamento distinto da FFT; ordem dos modos (`fftfreq`); normalização da inversa |
| poisson.py | `prepare_poisson`, `solve_poisson`, `_solve_mean_split` | Poisson híbrido do livro: FFT em $x$ e Thomas cíclico em $y$ | `poisson_mod` | `prepare_poisson`, `solve_poisson` | idem | `thomas_mod` (RHS complexo), FFT 1D | **Condicional:** traduzir só se a FFT escolhida favorecer o método do livro. Fortaleceria a fidelidade ao cap. 12 | `test_poisson.py` e concordância com FFT2 | Separação da média no modo singular |
| projection.py | `project_velocity`, `_projection_rhs`, `_positive_scalar` | Passos C–E do Algoritmo 12.1; eqs. 12.44–12.55 | `projection_mod` | `project_velocity` | $u^*$, $v^*$, $p$, $\Delta t$, $Re$ → $u$, $v$, $p$, $\phi$ | `operators_mod`, `poisson_fft_mod` | Preservar o ajuste de média dentro de $64\varepsilon$ e o ramo `re <= 1` do fator da pressão | `experiments/projection/validation.py` e `test_projection.py` | Ajuste de média acionado de forma diferente |
| predictor.py | `predictor` | Passos A–B: AB2 + CN/ADI incremental | `predictor_mod` | `predictor` | $u$, $v$, $p$, $H$ anteriores (opcionais) → $u^*$, $v^*$, $H_u$, $H_v$ | `convection_mod`, `adi_mod`, `operators_mod`, `time_integration_mod` | Histórico opcional; preparação ADI obrigatória | `test_predictor.py` e `valida_preditor` | Partida por Euler |
| navier_stokes.py | `prepare_navier_stokes`, `advance_step`, `_diagnostics`, `_zero_mean`, `solve_navier_stokes` | Integração a passo constante, pressão de média nula e diagnósticos | `navier_stokes_mod` | mesmos nomes | estado `ns_state` (u, v, p, Hu/Hv anteriores, tempo, iteração, divergência intermediária, resíduo) | todos os anteriores | O `dict` vira tipo derivado; diagnósticos gravados por passo; divergência inicial $\le10^{-12}$ | Taylor–Green (`valida_taylor_green`) e integração (`valida_integracao`) | Soma de NumPy (pairwise) × soma sequencial nos diagnósticos |
| passive_scalar.py | `convective_flux`, `prepare_passive_scalar`, `initial_scalar_state`, `advance_scalar`, `scalar_diagnostics` | Eq. 12.61: AB2 + CN/ADI com $\kappa=1/Pe$ | `passive_scalar_mod` | mesmos nomes | $\chi$, $u$, $v$ → $\chi^{n+1}$, $H_\chi$; massa, média, variância, extremos | `adi_mod`, `operators_mod`, `time_integration_mod` | $H_\chi^{n+1}$ formado com as velocidades novas, sem clipping | `valida_passive_scalar` e conservação de massa | Oscilações do esquema centrado não são erro |
| initial_conditions.py | `jet_profile`, `jet_perturbation`, `kelvin_helmholtz`, `kelvin_helmholtz_scalar`, `vortex_length`, `vortex_streamfunction`, `vortex_velocity`, `superpose_vortices`, `vortex_dipole`, `vortex_dipole_scalar`, `project_initial_velocity` | Eqs. 12.62–12.66 e projeção inicial | `initial_conditions_mod` | mesmos nomes | malha e parâmetros → $u_0$, $v_0$, $\chi_0$ | `grid_mod`, `operators_mod`, `poisson_fft_mod` | Fórmulas analíticas diretas; a faixa do escalar usa colunas Python 21–41 (Fortran 22–42) para $N_x=64$ | Igualdade a $64\varepsilon$ com `test_initial_conditions.py` e `test_vortex_initial_conditions.py` | Funções `tanh`/`exp` de bibliotecas diferentes (`libm` × NumPy); deslocamento de índice na faixa |

### 4.2 Execução de casos (driver mínimo em Fortran)

| Arquivo Python | Função Python | Responsabilidade | Proposta Fortran | Estratégia |
| --- | --- | --- | --- | --- |
| experiments/solver/comum/kelvin_helmholtz_common.py | `choose_time_step`, `simulate_case`, `run_case` | $\Delta t$ pelo CFL inicial, número de passos e repetição se o CFL crescer | programa `app/run_case.f90` | Na primeira fase, $\Delta t$, passos e tempos de saída vêm do `configuracao*.json` já salvo, convertido para `namelist`. Assim a trajetória temporal é a mesma da referência. Recalcular o CFL em Fortran fica para depois da equivalência |
| experiments/solver/comum/passive_scalar_common.py | `prepare_case`, `time_schedule`, `simulate_case` | Montagem dos casos 1–4 com escalar | mesmo programa | Idem |

### 4.3 Permanecem exclusivamente em Python

[DECISÃO DE IMPLEMENTAÇÃO] Não serão traduzidos, porque não pertencem ao núcleo
numérico:

- `experiments/solver/validacao/visualiza_*.py`;
- `comum/*:plot_*`, `export_results`, `plot_book_figure` e `plot_evolution`
  (figuras e GIFs);
- `four_cores`, `layer_vortices` e trajetórias vorticais (análise);
- `analise/consolida_etapa09.py` e `investiga_*`;
- medição das figuras do livro;
- cálculo das ordens de convergência e dos erros;
- exportação JSON/CSV/NPZ.

Esses scripts passarão a ler também as saídas Fortran.

## 5. Decisões técnicas preliminares

| Tema | Decisão preliminar | Justificativa |
| --- | --- | --- |
| Padrão | Fortran 2018 (`-std=f2018`), sem recursos de 2023. **Revisto na 10.2: `-std=f2008`** | Suportado pelo gfortran 13.2. Metcalf, Reid e Cohen, *Modern Fortran Explained* (2023), cap. 1 |
| Precisão | `use, intrinsic :: iso_fortran_env, only: real64, int32`; `real(real64)` e `complex(real64)` | Corresponde a `float64` e `complex128`. Ibid., seções 9.23–9.24 (pp. 222–223) |
| Módulo de *kinds* | Não criar; cada módulo importa `real64`. **Revisto na 10.2: `precision_mod` com `dp`** | Evita uma camada adicional (AGENTS.md) |
| Indexação | Índices de 1 a $N$. O ponto Python `[i, j]` corresponde ao ponto Fortran `(i+1, j+1)`, na mesma posição física | Convenção natural da linguagem. A correspondência é documentada em cada módulo |
| Armazenamento | `real(real64), allocatable :: f(:,:)` com forma `(nx, ny)` | Ibid., cap. 6 (seção 6.2, p. 106). O tamanho só é conhecido em tempo de execução |
| Ordem dos laços | `do j = 1, ny` externo e `do i = 1, nx` interno | Column-major: $x$ varia mais rápido na memória. A varredura em $x$ do ADI fica contígua; a varredura em $y$ processa todos os `i` a cada `j`, sem transposição |
| Periodicidade | Tabelas `ip(i) = modulo(i, nx) + 1` e `im(i) = modulo(i-2, nx) + 1` (idem em $y$), criadas em `create_grid` | Reproduz `np.roll` sem células fantasma nem `if` dentro dos laços |
| Interfaces | Módulos com `implicit none`, `private` por padrão e `public` explícito; argumentos com `intent`; sem `common` nem estado global | Ibid., seção 5.5 (p. 73) |
| Preparações | Tipos derivados `tridiagonal_factors`, `cyclic_factors`, `adi_type` e `poisson_fft_type`, com componentes `allocatable` | Substituem `dataclass` e tuplas. Ibid., seção 6.11 (p. 114). Sem orientação a objetos |
| Erros | Argumento opcional `integer, intent(out) :: stat` (e `errmsg`) nas rotinas com precondição matemática (pivô, compatibilidade do Poisson, dimensões). O programa principal encerra com `error stop` | Não há exceções em Fortran. `stat` permite testar entradas inválidas, como fazem os testes Python |
| Valores não finitos | `ieee_is_finite` (`ieee_arithmetic`) onde o Python levanta `FloatingPointError`; compilação de validação com `-ffpe-trap=invalid,zero,overflow` | Ibid., cap. 19 (seções 19.6–19.7, pp. 377–379) |
| Compilação | CMake + Ninja (ambos disponíveis), com o perfil de validação (**revisto na 10.2: `-std=f2008`**) `-std=f2018 -O0 -g -fcheck=all -ffpe-trap=invalid,zero,overflow -Wall -Wextra` e um perfil `-O2` posterior, **sem** `-ffast-math` | O CMake resolve a ordem dos `.mod`. `-ffast-math` viola o IEEE e invalidaria a equivalência. Alternativa: `gmake` com regras explícitas |
| Interoperabilidade | Processos separados: Python gera entradas, executa o programa Fortran por `subprocess` e compara as saídas. Sem f2py nem `bind(c)` nesta fase | Preserva a separação `src/python`/`src/fortran` e não exige SciPy/Meson. `bind(c)` (ibid., cap. 20) fica como opção para a etapa 13 |
| Intercâmbio de campos | Binário `access='stream'`, `float64` little-endian, ordem Fortran. No Python: `np.ndarray.tofile` de `f.ravel(order='F')` e `np.fromfile(...).reshape((nx, ny), order='F')`. Parâmetros em `namelist` | O stream preserva os bits (texto exigiria 17 dígitos e conversões). `namelist` é nativo. Ibid., seções 10.10 (p. 242) e 10.16 (p. 250) |
| FFT | fftpack (fortran-lang), v4.0.0, MIT. Ver seção 5.4. **Revisto na 10.8: a tag v4.0.0 é o FORTRAN 77 de domínio público; adotado o commit `0fffe7c`, MIT** | — |

### 5.4 Biblioteca FFT: critérios e candidatos

[DERIVAÇÃO] O Poisson só precisa da diagonalização exata do Laplaciano
discreto periódico pelos modos de Fourier. Qualquer transformada discreta
exata leva à mesma solução discreta, a menos de arredondamento. A escolha
afeta portanto custo, dependências e arredondamento, não a formulação.

| Opção | Adequação matemática | Computacional | Metodológica |
| --- | --- | --- | --- |
| FFTW3 (interface `fftw3.f03` via `iso_c_binding`) | DFT exata, qualquer $N$ | $O(N\log N)$, referência de desempenho | Não está instalada; licença GPL; acrescenta C. Adequada à etapa 13 |
| fftpack moderno (fortran-lang) | DFT real/complexa de raiz mista | $O(N\log N)$ | Fortran puro; precisa ser baixado e incluído; menor dependência |
| DFT direta por matriz de modos (implementação própria) | Exata | $O(N^2)$ por linha: para $64^2$, custo pequeno; inadequada para $256^2$ na etapa 11 | Zero dependências e fácil de explicar; serviria como referência de equivalência |
| Poisson híbrido (`poisson.py`): DFT só em $x$, Thomas cíclico em $y$ | Idêntica ao livro (cap. 12) | Reaproveita `thomas_mod` | Maior fidelidade a Danaila et al. Exige RHS complexo no Thomas |

[DECISÃO DE IMPLEMENTAÇÃO] Escolha: **fftpack da fortran-lang**
(<https://github.com/fortran-lang/fftpack>, tag v4.0.0, licença MIT; o código
original da netlib é de domínio público). Justificativa:

- **Matemática:** DFT exata de raiz mista. Rotinas `zffti`/`zfftf`/`zfftb`
  para dados complexos e `dffti`/`dfftf`/`dfftb` para dados reais, com passos
  de raiz 2 a 5 e passo genérico para outros fatores primos. Aceita qualquer
  $N\ge3$, como os testes Python. Isso foi inferido dos nomes dos arquivos e
  será conferido no código-fonte.
- **Computacional:** custo $O(N\log N)$ para as malhas de 16² a 256² da
  etapa 11, ao contrário da DFT direta. É Fortran puro, sem `iso_c_binding`, e
  tem `CMakeLists.txt` próprio (exige CMake ≥ 3.24; o ambiente tem 3.29.2).
- **Metodológica:** a referência Python usa `numpy.fft`, implementado pelo
  pocketfft. O pocketfft descende do mesmo FFTPACK de Swarztrauber, o que
  aproxima a estrutura de arredondamento das duas implementações. A licença
  MIT é compatível com o TCC. A FFTW3 fica como opção apenas para a etapa 13
  (desempenho).

Verificações obrigatórias na microetapa do Poisson Fortran, antes de usar a
biblioteca no solver:

1. obter o código fixado no commit ou na tag e registrar o hash;
2. conferir no código a normalização da transformada inversa (espera-se
   $\mathrm{zfftb}(\mathrm{zfftf}(x))=N\,x$, a confirmar);
3. conferir a ordem dos modos em relação a `numpy.fft.fftfreq`;
4. verificar a concordância com `numpy.fft.fft2` pelo critério 2 da seção 6.

A biblioteca ainda não foi baixada nem instalada.

## 6. Critérios de equivalência Python × Fortran

[DECISÃO DE IMPLEMENTAÇÃO] Não se exige igualdade bit a bit. Os critérios
reutilizam limites já adotados no projeto:

1. **Operadores e fórmulas explícitas, com entrada idêntica lida do mesmo
   arquivo binário:** $\|F-P\|_\infty\le64\,\varepsilon\,S$, em que
   $\varepsilon$ é o épsilon de máquina de `real64` e $S$ é a escala natural do
   resultado ($\max|f|/h$ nas derivadas e $\max|f|/h^2$ no Laplaciano). O
   fator $64\varepsilon$ é o limite de arredondamento já usado em
   `poisson_fft.py` e `projection.py`. Reportar também os erros L2, relativo e
   absoluto.
2. **Sistemas lineares (Thomas, ADI e Poisson):** resíduo Fortran com os mesmos
   limites dos testes Python ($10^{-12}\max|Q|$ no Poisson, como em
   `test_navier_stokes.py`) e diferença $\|F-P\|_\infty/\|P\|_\infty$
   reportada. O limite de aceitação deve ser medido, não arbitrado: perturbar o
   RHS do Python em 1 ulp e medir a variação natural da solução. A diferença
   Fortran deve ter a mesma ordem.
3. **Um passo completo (preditor e projeção):** critério 1 aplicado a $u^*$,
   $\phi$, $u^{n+1}$ e $p^{n+1}$, com divergência $\le10^{-10}$ (critério da
   etapa 9).
4. **Trajetórias (Taylor–Green e casos 1–4):** critérios absolutos da etapa 9
   satisfeitos independentemente:
   - divergência $<10^{-10}$;
   - deriva das médias $<10^{-10}$;
   - deriva de massa de $\chi$ $<10^{-10}$;
   - CFL dentro da referência.

   Taylor–Green: erros contra a solução analítica e ordem espacial próxima de 2,
   como no Python. Casos 1–4: diferença dos campos nos quatro instantes contra
   `campos*.npz`, sem repetir as simulações Python. O limite de aceitação foi
   calibrado na seção 6.1.
5. **Estabilidade:** nenhum valor não finito; CFL igual ao do Python passo a
   passo dentro do critério 1.

[INTERPRETAÇÃO] Fontes previstas de diferença não nula:

- somas de redução (NumPy usa soma pairwise; Fortran, em geral, sequencial);
- FFT de bibliotecas diferentes;
- `exp`/`tanh` da `libm` × NumPy;
- reassociação feita pelo compilador.

As três primeiras justificam o uso de tolerância. A última é evitada pelos
perfis de compilação.

### 6.1 Calibração dos limites de trajetória

[DECISÃO DE IMPLEMENTAÇÃO] O script
`experiments/fortran/validacao/calibra_tolerancias_trajetoria.py`:

- integra novamente cada configuração com
  $u_0, v_0 \leftarrow u_0, v_0 + arepsilon\max(|u_0|,|v_0|)\,r$, com $r$
  uniforme em $[-1,1]$ e sementes 20261209 e 20261210;
- usa o mesmo $\Delta t$ e o mesmo número de passos da referência, conferidos
  contra os `configuracao*.json`;
- compara os campos nos quatro instantes com os `campos*.npz` salvos.

As trajetórias de referência não foram refeitas e nenhum arquivo da etapa 9 foi
alterado.

[RESULTADO EXPERIMENTAL] Comando:
`.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.calibra_tolerancias_trajetoria`
(cerca de 25 s para 12 trajetórias). Saídas:

- `experiments/fortran/resultados/calibracao_trajetoria/calibracao_trajetoria.csv`
  (240 linhas);
- `calibracao_trajetoria.json`.

Fator de amplificação $G$: maior diferença relativa
$\|\cdot\|_\infty/\max|\text{ref}|$, em unidades de $\varepsilon$, entre
$u, v, p, \omega, \chi$, os quatro instantes e as duas sementes:

| Configuração | $N$ passos | $G$ | Campo dominante | Limite $64\,N\,G\,\varepsilon$ |
| --- | --- | --- | --- | --- |
| caso1 | 420 | 46,41 | $\omega$ | $2{,}77\times10^{-10}$ |
| caso2 | 595 | 75,39 | $p$ | $6{,}37\times10^{-10}$ |
| caso3_001 | 40 | 14,88 | $p$ | $8{,}46\times10^{-12}$ |
| caso3_01 | 400 | 17,03 | $p$ | $9{,}68\times10^{-11}$ |
| caso4_001 | 40 | 20,18 | $p$ | $1{,}15\times10^{-11}$ |
| caso4_01 | 400 | 14,28 | $\omega$ | $8{,}11\times10^{-11}$ |

[RESULTADO EXPERIMENTAL] Em todas as trajetórias perturbadas:

- divergência máxima $\le1{,}821\times10^{-13}$;
- o CFL máximo de caso1 coincide com o da referência (0,19636) até o 16º
  dígito.

[DERIVAÇÃO] Suponha que cada passo do Fortran introduza um desvio relativo de
até $64\varepsilon$ em relação ao Python. Esse é o limite de arredondamento já
usado em `poisson_fft.py` e `projection.py`. Suponha ainda que um desvio
introduzido em qualquer passo seja amplificado no máximo por $G$ até o fim,
pois horizontes mais curtos não amplificam mais que o horizonte completo
medido. Somando linearmente sobre os $N$ passos, o desvio final fica limitado
por $64\,N\,G\,\varepsilon$.

[DECISÃO DE IMPLEMENTAÇÃO] O critério 4 de equivalência de campos fica assim:

- **Aceitação:** $\|F-P\|_\infty/\max|P|\le64\,N\,G\,\varepsilon$ por
  configuração e campo, nos quatro instantes, com os valores da tabela.
- **Diagnóstico de ordem:** o desvio esperado é de ordem $G\varepsilon$, a
  amplificação de um único desvio. Um resultado acima disso, mas dentro do
  limite, será registrado e investigado, sem reprovação automática.

[INTERPRETAÇÃO] Nos horizontes simulados, a amplificação de perturbações de
arredondamento é moderada ($G\le76$). Por isso, é possível comparar
trajetórias completas entre Python e Fortran, e não apenas diagnósticos
globais. A hipótese de soma linear é conservadora e deixa de valer se a
diferença crescer de forma não linear. Esse caso seria detectado pelo próprio
critério.

[DECISÃO DE IMPLEMENTAÇÃO] Para Taylor–Green, o critério de trajetória continua
sendo o erro contra a solução analítica e as ordens de convergência, como no
Python.

## 7. Estrutura proposta

```text
src/fortran/
  CMakeLists.txt
  thomas.f90  grid.f90  operators.f90  time_integration.f90  convection.f90
  adi.f90  heat_implicit.f90  [heat_explicit.f90]  poisson_fft.f90  [poisson.f90]
  projection.f90  predictor.f90  navier_stokes.f90  passive_scalar.f90
  initial_conditions.f90  field_io.f90        (leitura/escrita stream e namelist)
  app/                                         (programas executáveis)
    run_component.f90   run_case.f90
tests/fortran/        test_<módulo>.f90 (autoverificação; error stop se falhar)
tests/test_fortran_equivalencia_*.py   (unittest Python; ignorado sem executável)
experiments/fortran/
  README.md
  comum/        geração de entradas, chamada do executável e leitura das saídas
  validacao/    comparações por componente e calibra_tolerancias_trajetoria.py
  registros/    resultado-*.md (este arquivo)
  resultados/   campos e tabelas de equivalência (inclui calibracao_trajetoria/)
build/                                         (fora do Git)
```

[DECISÃO DE IMPLEMENTAÇÃO] Os novos testes Python de equivalência serão
somados aos 248 existentes. Nenhum teste existente será alterado.

### Ordem de implementação (por dependência)

1. `thomas` (convencional e cíclico) e `grid`;
2. `field_io` e a ponte de comparação em Python;
3. `operators`, `time_integration` e `convection`;
4. `adi` e `heat_implicit` (validado pelo caso analítico); `heat_explicit` é
   opcional;
5. decisão da FFT, `poisson_fft` e, condicionalmente, `poisson`;
6. `projection`, depois `predictor`;
7. `navier_stokes` com Taylor–Green;
8. `initial_conditions` e `passive_scalar`;
9. `run_case` e os casos 1–4 contra `campos*.npz`.

## 8. Pseudocódigo da auditoria executada

```text
registrar commit, estado da árvore e versões
executar a regressão completa → exigir 248/248
ler resumo_validacao.json e inventário (101 linhas (100 após apagar o zip)) sem modificar
para cada módulo de src/python:
    extrair funções, argumentos, exceções e imports (ast)
    ler as convenções de forma, posição na malha e periodicidade
    associar aos testes que o importam
calcular SHA-256 dos módulos
verificar compiladores, ferramentas de build e FFT disponíveis
montar mapeamento, critérios e ordem de implementação
```

## 9. Pendências de validação

Todas as pendências da 10.1 foram fechadas:

| Pendência | Situação | Evidência |
| --- | --- | --- |
| Escolha da FFT | Fechada: fftpack (fortran-lang) v4.0.0, MIT | Seção 5.4. As verificações de normalização e ordem dos modos fazem parte da microetapa do Poisson |
| Calibração dos limites de trajetória | Fechada | Seção 6.1 e `experiments/fortran/resultados/calibracao_trajetoria/` |
| Cadeia de compilação | Fechada | Seção 2.1 |
| Commit da baseline | Fechada: `b2ed867` | Seção 1 |

Ficam para as microetapas seguintes, por dependerem de código Fortran:

- o ensaio de 1 ulp dos sistemas lineares (critério 2), feito em cada
  microetapa de solver;
- a obtenção do fftpack.
