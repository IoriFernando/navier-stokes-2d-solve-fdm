# Microetapa 10.12 — Escalar passivo e diagnósticos em Fortran

Registro técnico. Traduz `src/python/passive_scalar.py` e a função `measure`
de `experiments/solver/comum/kelvin_helmholtz_common.py`. O código Python, seus
testes e `experiments/solver/` não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Transporte do escalar passivo e diagnósticos por passo: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2 |
| Resultados | [`validacao_passive_scalar.json`](../resultados/escalar_passivo/validacao_passive_scalar.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, eq. (12.61), p. 265, conforme
citado em `docs/monografia/etapas/09-escalar-passivo.md`. O escalar $\chi$
ocupa os centros das células e obedece a

$$\partial_t\chi+\partial_x(\chi u)+\partial_y(\chi v)=Pe^{-1}\Delta\chi.$$

O livro calcula o escalar ao fim de cada passo, com o campo de velocidades
já solenoidal e sem realimentar o escoamento.

[DERIVAÇÃO] A forma conservativa usa a média de $\chi$ nas faces e as
velocidades normais das faces:

$$H_{i,j}=\frac{u_{i+1,j}\chi_e-u_{i,j}\chi_w}{\Delta x}
+\frac{v_{i,j+1}\chi_n-v_{i,j}\chi_s}{\Delta y},\qquad
\chi_e=\tfrac12(\chi_{i,j}+\chi_{i+1,j}),\ \dots$$

O avanço repete o esquema do momento (10.10): AB2 na convecção e
Crank–Nicolson/ADI com $\kappa=1/Pe$,

$$\chi^{n+1}=\chi^n+\mathcal A^{-1}\big[\Delta t\,(-H_{AB2}+L_h\chi^n/Pe)\big],$$

e o fluxo novo é calculado com $(u^{n+1},v^{n+1})$ já projetadas.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO] Módulo `passive_scalar_mod` (`src/fortran/passive_scalar.f90`):

| Python | Fortran |
| --- | --- |
| `convective_flux(chi, u, v, grid)` | `convective_flux(chi, u, v, grid, h, stat)` |
| `prepare_passive_scalar(grid, dt, pe)` → `PreparedAdi` | `prepare_passive_scalar(grid, dt, pe, prepared, stat)` → `type(adi_type)` |
| `initial_scalar_state(chi, u, v, grid)` | `initial_scalar_state(chi, u, v, grid, state, stat)` |
| `advance_scalar(state, u_new, v_new, grid, dt, pe, prepared)` | `advance_scalar(state, u_new, v_new, grid, dt, pe, prepared, novo, stat)` |
| `scalar_diagnostics(chi, grid, initial_range=None)` | `scalar_diagnostics(chi, grid, diag, stat, initial_range)`, vetor de 7 posições `CHI_*` |
| estado `dict` | `type(scalar_state)` {`chi`, `h_current`, `h_previous`, `has_previous`, `step`} |
| `H_previous = None` | `has_previous = .false.` |
| `ValueError`, `FloatingPointError` | `SCALAR_ERR_*` (parâmetro, campo, preparação incompatível, overflow) |

Módulo `case_diagnostics_mod` (`src/fortran/case_diagnostics.f90`):
`measure(estado, grid, dt, data, stat)` devolve as 13 grandezas de `measure`
na ordem do dicionário Python (`M_*`). Os casos de Kelvin–Helmholtz e de
dipolos usam essa função a cada passo, e ela será usada pelo programa dos
casos físicos (10.14).

- **Regiões IEEE:** os blocos `np.errstate(raise)` de `convective_flux` e de
  `advance_scalar`, e a divisão $1/Pe$, usam as regiões IEEE da 10.11. As
  rotinas `begin_raise_region` e `end_raise_region` de `navier_stokes_mod`
  passaram a ser públicas para isso. Nenhuma outra linha desse módulo mudou.
- **Sem `errstate` no Python:** `measure` só verifica a finitude ao final,
  porque o NumPy apenas emite um aviso no overflow. O Fortran faz a mesma
  coisa e usa a região IEEE apenas para não interromper o perfil Debug.
- **Associação das operações:** a massa é avaliada como
  `(soma * dx) * dy`, que é a associação de `np.sum(chi) * dx * dy`. As médias
  e somas usam a soma *pairwise* do NumPy (`reductions_mod`).
- **Função `hypot`:** é a intrínseca do Fortran 2008, no lugar de `np.hypot`.
- **Parâmetro Pe:** um $Pe$ subnormal faz $1/Pe$ exceder a faixa. No Python,
  $1/Pe$ vira infinito e `prepare_adi` levanta `ValueError` (difusividade não
  finita), o que foi conferido. No Fortran, a divisão fica numa região IEEE e
  o caso devolve `SCALAR_ERR_PARAMETER`. Os dois rejeitam a entrada.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_passive_scalar --output-on-failure
ctest --test-dir build/release -R test_passive_scalar --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_passive_scalar
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_passive_scalar
```

Os testes nativos (`test_passive_scalar`, 47 verificações) reproduzem
`tests/test_passive_scalar.py` na malha $2\times1$ com $32\times24$ células.
Os campos aleatórios do Python foram trocados por campos trigonométricos
determinísticos. Os casos são:

- fluxo conservativo, com soma menor que $10^{-12}$;
- campo constante com velocidade uniforme, com fluxo menor que $10^{-14}$;
- constância e massa $1{,}4$ em 20 passos, com tolerância $10^{-12}$;
- difusão analítica com refinamento espacial (razão < 0,35);
- advecção-difusão analítica, com erro menor que $3\times10^{-5}$, e
  refinamento temporal (razão < 0,35);
- histórico e diagnósticos, com média 0,4, variância positiva e violações
  da faixa;
- entradas inválidas: Pe nulo, negativo, NaN, infinito e subnormal; forma
  errada e campo não finito;
- preparação incompatível em $\Delta t$ e em $Pe$;
- overflow no AB2 e no fluxo, informado por stat com o estado preservado;
- `measure` em campos uniformes e em cisalhamento $u=\sin 2\pi y$:
  CFL, energia, médias, módulo máximo da velocidade, divergência e
  enstrofia conferida com a fórmula direta.

Na validação cruzada, as velocidades de cada passo nos casos físicos são as
do solver Python. Assim, os dois códigos recebem as mesmas entradas e só a
implementação do escalar é comparada. $G$ é medido perturbando $\chi_0$ por
$\varepsilon\max|\chi_0|\,r$ (seção 6.1 da 10.1, sementes 20261209 e
20261210), e $L=64\,N\,G\,\varepsilon$.

| Caso `advance_scalar` | $N$ | $\Delta t$ | $G$ | Diferença relativa (campos e diagnósticos) | $L$ |
| --- | --- | --- | --- | --- | --- |
| modo de Fourier 32×24, $(u,v)=(0{,}3;-0{,}2)$ | 20 | 0,002 | 196,57 | 0 (bit a bit) | $5{,}59\times10^{-11}$ |
| constante 0,7 32×24 | 20 | 0,002 | 1 | 0 (bit a bit) | $2{,}84\times10^{-13}$ |
| caso1 (KH) 64×64, velocidades do solver | 20 | 0,0025 | 27,98 | 0 (bit a bit) | $7{,}95\times10^{-12}$ |
| caso3_01 (dipolo) 64×64, velocidades do solver | 20 | 0,0051345 | 3,22 | 0 (bit a bit) | $9{,}14\times10^{-13}$ |

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos |
| `test_passive_scalar` (47 verificações) | aprovado nos dois perfis |
| `convective_flux`, 4 conjuntos de campos (aleatório 32×24, irregular 17×23, caso1 e caso3_01 iniciais) | bit a bit |
| `scalar_diagnostics`, com e sem faixa inicial, nos mesmos 4 conjuntos | bit a bit |
| `measure`, nos mesmos 4 conjuntos | bit a bit, inclusive `velocity_max` (`hypot`) |
| `advance_scalar`, 4 casos (tabela acima) | bit a bit: campos e os 7 diagnósticos em todos os passos |
| Deriva da massa Fortran nos 20 passos | 0 em todos os casos ($<10^{-10}$, etapa 9) |
| Pe nulo, Pe negativo, $\chi$ não finito | `ValueError` no Python; stat 1, 1 e 2 no Fortran |
| Total por perfil | 23/23; 46/46 nos dois perfis, 40 bit a bit (os 6 inválidos não têm saída) |
| `tests.test_fortran_passive_scalar` | 4/4, 0 ignorados |

## 5. Interpretação e limitações

[INTERPRETAÇÃO] Não há FFT no escalar passivo nem em `measure`. Com as mesmas
entradas, a tradução é exata: Thomas periódico, ADI, AB2, laplaciano e somas
*pairwise* repetem as operações do NumPy na mesma ordem. Neste ambiente, a
`hypot` do gfortran e a `np.hypot` coincidiram em todos os pontos testados,
mas essa igualdade não é garantida entre bibliotecas matemáticas. O critério
aplicado continua sendo $64\varepsilon$.

- **Acoplamento:** no solver acoplado, as velocidades Fortran diferem das do
  Python pela FFT (10.11). Essa diferença chega ao escalar pelos fluxos e
  é avaliada nas trajetórias completas da 10.14.
- **Posições dos núcleos:** as posições dos núcleos de vorticidade
  (`core_positions`, `four_cores`) continuam no pós-processamento Python, como
  definido na etapa 10. Elas dependem apenas dos campos de vorticidade
  exportados.
- **Erros cobertos só pelos testes nativos:** o overflow e a preparação
  incompatível. O `run_component` não injeta essas falhas.
