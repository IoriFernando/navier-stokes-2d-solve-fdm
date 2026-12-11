# Microetapa 10.14 — Casos físicos em Fortran

Registro técnico. Traduz `src/python/initial_conditions.py` e o laço de
`simulate_case` (`experiments/solver/comum/passive_scalar_common.py`) e
compara as seis configurações da etapa 9 com os resultados Python salvos.
O código Python, seus testes e `experiments/solver/` não foram alterados.
As simulações Python não foram repetidas.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Kelvin–Helmholtz (casos 1 e 2) e dipolos (casos 3 e 4, $\psi_0=\pm0{,}01$ e $\pm0{,}1$) com escalar passivo, integrados em Fortran e comparados com a etapa 9 |
| Data | 10/12/2026 |
| Versão do código | ramo `monografia`, commit `b0270f9`; arquivos de 10.13 e 10.14 fora de commit |
| Ambiente | o da 10.2 |
| Referência | `experiments/solver/resultados/*/configuracao*.json`, `campos*.npz` e `diagnosticos*.csv` (commit `b2ed867`); limites em `experiments/fortran/resultados/calibracao_trajetoria/calibracao_trajetoria.json` (10.1) |
| Resultados | [`validacao_casos_fisicos.json`](../resultados/casos_fisicos/validacao_casos_fisicos.json), [`comparacao_campos.csv`](../resultados/casos_fisicos/comparacao_campos.csv), [`fortran/`](../resultados/casos_fisicos/fortran/), [`figuras/`](../resultados/casos_fisicos/figuras/) |

## 2. Fundamentação

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12:
condição inicial do jato nas eqs. 12.62–12.64 (p. 266), vórtice gaussiano nas
eqs. 12.65–12.66 (p. 267), Exercício 12.6 (pp. 275–276) e Figuras 12.5–12.8
(pp. 280–283), conforme citados em
`docs/monografia/etapas/09-kelvin-helmholtz.md` e
`docs/monografia/etapas/09-dipolo-vortices.md`.

[DECISÃO DE IMPLEMENTAÇÃO] Critério de trajetória (seções 6 e 6.1 da 10.1).
Em cada instante armazenado e para cada campo $q\in\{u,v,p,\omega,\chi\}$:

$$\frac{\lVert q_F-q_P\rVert_\infty}{\max|q_P|}\le L=64\,N\,G\,\varepsilon .$$

$N$ é o número de passos e $G$ é a amplificação medida na calibração da 10.1,
sem recalibrar. Em $t=0$ vale o critério 1, $64\varepsilon$ relativo.

[INTERPRETAÇÃO] Equivalência numérica e reprodução física são questões
distintas. Esta microetapa mostra que o Fortran reproduz as trajetórias do
Python. A comparação com as figuras do livro continua sendo a da etapa 9,
qualitativa para os campos. Nos dipolos, $\psi_0=\pm0{,}1$ permanece hipótese
experimental: os campos digitais do livro não estão disponíveis, e o valor
publicado no Exercício 12.6 é $\pm0{,}01$.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO] Módulo `initial_conditions_mod`
(`src/fortran/initial_conditions.f90`), com os mesmos nomes do Python:

| Python | Fortran |
| --- | --- |
| `jet_profile`, `jet_perturbation` | sub-rotinas sobre vetores, com `stat` |
| `kelvin_helmholtz`, `kelvin_helmholtz_scalar` | `(grid, U0, Pj, Rj, Ax, lambda_x, u, v, stat)` e `(…, chi, stat)` |
| `vortex_length` | `(xv, yv, lx, ly, lv, stat)` |
| `vortex_streamfunction`, `vortex_velocity` | funções e sub-rotinas elementais, sem validação própria |
| dicionário `{"psi0", "xv", "yv"}` | `type(vortex_type)` |
| `superpose_vortices`, `vortex_dipole` | `(grid, vortices, u, v, stat)` e `(grid, caso, psi0, u, v, stat)` |
| `vortex_dipole_scalar` | colunas Python 21–41, Fortran 22–42 em $N_x=64$ |
| `project_initial_velocity` | `D(u*,v*)`, FFT2 e gradiente (10.8 e 10.9) |
| `ValueError`, `FloatingPointError` | `IC_ERR_PARAMETER`, `IC_ERR_GRID`, `IC_ERR_FIELD`, `IC_ERR_OVERFLOW` e `IC_ERR_POISSON` |

- **Validação dos parâmetros:** o Python valida em cada função, mas as
  funções pontuais do Fortran são elementais. Por isso a validação fica em
  `vortex_length`, `superpose_vortices` e `vortex_dipole`, que as chamam.
- **NaN no Debug:** as comparações com NaN usam testes aninhados. O Fortran
  não garante curto-circuito, e `x > 0` com NaN interromperia o perfil Debug.
- **Programa `app/run_case.f90`:** constrói o estado inicial em Fortran e
  repete o laço de `simulate_case`: avanço hidrodinâmico, escalar com as
  velocidades projetadas, `measure`, `scalar_diagnostics` e deriva de massa.
  Também aplica os mesmos limites: divergência $<10^{-10}$, deriva de massa
  $<10^{-10}$ e, nos casos 1–2, divergência inicial $<10^{-12}$.
- **Parâmetros temporais:** $\Delta t$, número de passos e passos dos
  instantes armazenados vêm do namelist, preenchido a partir do
  `configuracao*.json` (seção 4.2 da 10.1). O recálculo do CFL e as
  repetições de `run_case` do Python não foram traduzidos. Assim a trajetória
  temporal é a mesma da referência.
- **Pós-processamento em Python:** as posições dos núcleos, as figuras e a
  exportação. Os núcleos são calculados com `core_positions` e `four_cores`
  sobre a vorticidade Python e Fortran de cada instante armazenado.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_initial_conditions --output-on-failure
ctest --test-dir build/release -R test_initial_conditions --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_casos_fisicos
.venv\Scripts\python.exe -B -X utf8 -W error -m unittest tests.test_fortran_casos_fisicos
```

| Configuração | $N$ | $\Delta t$ | $G$ | $L$ | Maior dif. relativa dos campos ($t>0$) | Condição inicial | Divergência máx. | Deriva de massa de $\chi$ | CFL máx. / alvo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| caso1 (KH, $\lambda_x/L_x=0{,}5$) | 420 | 0,0025 | 46,41 | $2{,}77\times10^{-10}$ | $9{,}97\times10^{-15}$ | $8{,}7\times10^{-15}$ | $1{,}8\times10^{-13}$ | $2{,}2\times10^{-16}$ | 0,1964 / 0,2 |
| caso2 (KH, $\lambda_x/L_x=0{,}25$) | 595 | 0,0014706 | 75,39 | $6{,}37\times10^{-10}$ | $1{,}58\times10^{-14}$ | $6{,}7\times10^{-15}$ | $1{,}3\times10^{-13}$ | $1{,}1\times10^{-16}$ | 0,0891 / 0,1 |
| caso3_001 (dipolo, $\psi_0=0{,}01$) | 40 | 0,051345 | 14,88 | $8{,}46\times10^{-12}$ | $2{,}20\times10^{-15}$ | $6{,}6\times10^{-16}$ | $1{,}1\times10^{-15}$ | 0 | 0,3991 / 0,4 |
| caso3_01 (dipolo, $\psi_0=0{,}1$) | 400 | 0,0051345 | 17,03 | $9{,}68\times10^{-11}$ | $3{,}76\times10^{-15}$ | $6{,}3\times10^{-16}$ | $7{,}2\times10^{-15}$ | $5{,}6\times10^{-17}$ | 0,3991 / 0,4 |
| caso4_001 (colisão, $\psi_0=0{,}01$) | 40 | 0,051345 | 20,18 | $1{,}15\times10^{-11}$ | $4{,}57\times10^{-15}$ | $5{,}4\times10^{-16}$ | $1{,}1\times10^{-15}$ | 0 | 0,3997 / 0,4 |
| caso4_01 (colisão, $\psi_0=0{,}1$) | 400 | 0,0051345 | 14,28 | $8{,}11\times10^{-11}$ | $3{,}17\times10^{-15}$ | $7{,}4\times10^{-16}$ | $9{,}3\times10^{-15}$ | $5{,}6\times10^{-17}$ | 0,3997 / 0,4 |

| Verificação | Resultado |
| --- | --- |
| Compilação Debug e Release | 0 avisos |
| `test_initial_conditions` (26 verificações) | aprovado nos dois perfis |
| Validação cruzada | 12/12 (6 configurações × 2 perfis) |
| Debug × Release | registros e campos idênticos byte a byte nas 6 configurações |
| `step`, `time`, `dt` por passo | idênticos ao CSV da etapa 9 |
| CFL passo a passo dentro de $64\varepsilon$ (critério 5) | todos os passos: 421, 596, 41, 401, 41 e 401 |
| Diagnósticos físicos (energia, enstrofia, máximos, CFL, massa, média, variância e extremos de $\chi$) | dentro de $L$ relativo à escala da série. O maior é `chi_minimum` no caso 2, $8{,}7\times10^{-13}$, sobre um valor da ordem de $2\times10^{-9}$. Nas outras cinco configurações, o maior é $6{,}6\times10^{-15}$ |
| Grandezas de arredondamento (divergência, médias, deriva de massa, violações da faixa) | diferenças absolutas até $3{,}9\times10^{-14}$; critérios absolutos da etapa 9 ($<10^{-10}$) atendidos no Fortran |
| Deriva das médias de velocidade (Fortran) | até $3{,}7\times10^{-18}$ |
| Posições dos núcleos nos instantes armazenados (casos 3 e 4) | iguais às do Python |
| Campos idênticos bit a bit | $p$ em $t=0$ (nulo) e $\chi$ inicial dos dipolos (faixa de zeros e uns). Os demais diferem no último bit, pela FFT |
| `tests.test_fortran_casos_fisicos` | 5/5, 0 ignorados |

Figuras:

- `figuras/comparacao_<config>.png`: vorticidade e escalar no instante final,
  Python, Fortran e diferença;
- `figuras/diferencas_campos.png`: diferença relativa por instante, com o
  limite $L$;
- `figuras/diferencas_diagnosticos.png`: diferenças de energia, enstrofia,
  massa e variância de $\chi$ por passo.

## 5. Interpretação e limitações

[INTERPRETAÇÃO] As diferenças finais ficam entre $2\times10^{-15}$ e
$1{,}6\times10^{-14}$, quatro a cinco ordens de grandeza abaixo de $L$. Elas
pouco crescem com o tempo (`diferencas_campos.png`). A condição inicial já
difere em $\sim10^{-15}$, porque a projeção usa a FFT. Nos casos 1–2, $v^*=0$,
e $v_0$ vem só da projeção. Por isso a diferença relativa de $v$ em $t=0$ é a
maior ($8{,}7\times10^{-15}$), ainda abaixo de $64\varepsilon=1{,}42\times10^{-14}$.
O limite $64NG\varepsilon$ supõe soma linear dos erros por passo e não é
justo: é uma cota de equivalência.

- **Bit a bit × tolerância:** fora da FFT, os componentes são idênticos bit a
  bit ao Python (10.3–10.12). Os casos físicos usam a projeção por FFT
  (fftpack × pocketfft) e, por isso, são equivalentes dentro da tolerância, e
  não idênticos.
- **Parâmetros temporais herdados:** dt e número de passos vêm da etapa 9.
  A escolha de dt pelo CFL inicial e as repetições não foram executadas em
  Fortran. O CFL máximo Fortran ficou abaixo do alvo em todos os casos.
- **Reprodução física:** não foi reavaliada. Os campos Fortran coincidem com
  os do Python, portanto valem as mesmas conclusões e limitações da etapa 9,
  inclusive a hipótese $\psi_0=\pm0{,}1$.
