# Microetapa 10.11 — Solver completo de Navier–Stokes em Fortran

Registro técnico. Traduz `src/python/navier_stokes.py`. O código Python, seus
testes e `experiments/solver/` não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Algoritmo 12.1 completo a passo constante: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2 |
| Resultados | [`validacao_navier_stokes.json`](../resultados/navier_stokes/validacao_navier_stokes.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, Algoritmo 12.1, passos A–E, e
eq. (12.20) para a correção difusiva da pressão (referências já usadas em
`tests/test_navier_stokes.py`).

[DERIVAÇÃO] Cada avanço compõe o preditor (10.10) e a projeção (10.9):

$$(u^*,v^*)=\mathcal P(u^n,v^n,p^n,H^{n-1}),\qquad
(u^{n+1},v^{n+1},\tilde p,\phi)=\Pi(u^*,v^*,p^n),\qquad
p^{n+1}=\tilde p-\overline{\tilde p},$$

com o resíduo do Poisson $\max|D_h(u^*,v^*)/\Delta t-L_h\phi|$ e a média
calculada como $s\cdot\mathrm{mean}(\tilde p/s)$, $s=\max|\tilde p|$.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO] Módulo `navier_stokes_mod` (`src/fortran/navier_stokes.f90`):

| Python | Fortran |
| --- | --- |
| `prepare_navier_stokes(grid, dt, re)` → `(adi, poisson)` | `prepare_navier_stokes(grid, dt, re, prepared, stat)`, `type(ns_prepared)` {`adi`, `poisson`} |
| `_zero_mean(p)` | `zero_mean(p, result)`, média por `numpy_mean` (10.8) |
| `advance_step(estado, grid, dt, re, prepared)` | `advance_step(estado, grid, dt, re, prepared, novo, stat)` |
| `_diagnostics(estado, grid, dt)` | `ns_diagnostics(estado, grid, dt, diag, stat)`, vetor de 13 posições `DIAG_*` |
| `solve_navier_stokes(u0, v0, p0, grid, dt, re, n_steps)` | `solve_navier_stokes(u0, v0, p0, grid, dt, re, n_steps, estado, diagnosticos, stat)`, com `diagnosticos(13, 0:n_steps)` |
| estado `dict` | `type(ns_state)` {`u`, `v`, `p`, `hu`, `hv`, `has_history`, `tempo`, `iteracao`, `divergencia_intermediaria`, `residuo_poisson`} |
| `Hu_anterior = None` | `has_history = .false.` (históricos não alocados) |
| `None` nos diagnósticos de $t=0$ | NaN silencioso |
| `ValueError`, `FloatingPointError` | `NS_ERR_*` (parâmetro, malha, campo, divergência inicial, preparação, preditor, projeção, overflow) |

- A ordem dos diagnósticos repete a do dicionário Python. A energia é
  escrita como `(0.5*area) * soma`, que é a associação de
  `0.5 * area * np.sum(...)`, e as somas usam a soma *pairwise* do NumPy.
- O estado de entrada é `intent(in)` e é preservado quando o avanço falha,
  como no Python.
- **Blocos `np.errstate(over/invalid/divide="raise")`:** são traduzidos por
  regiões em que a interrupção IEEE é desligada (`ieee_set_halting_mode`) e
  os sinalizadores de overflow, operação inválida e divisão por zero são
  consultados ao final. O estado IEEE anterior é restaurado em seguida
  (`ieee_get_status`/`ieee_set_status`). A região do avanço cobre também o
  preditor, que no Python roda sob `errstate(raise)`. Assim, um overflow
  vira stat de erro nos dois perfis, em vez de interromper o perfil Debug
  (`-ffpe-trap`) fora do controle do chamador.
- O CFL ($\Delta t(\max|u|/\Delta x+\max|v|/\Delta y)$) é calculado nos
  diagnósticos, como no Python, e completa a pendência da 10.10.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_navier_stokes --output-on-failure
ctest --test-dir build/release -R test_navier_stokes --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_navier_stokes
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_navier_stokes
```

Os testes nativos (`test_navier_stokes`, 32 verificações) reproduzem os casos
de `tests/test_navier_stokes.py` com o caso acoplado $8\times6$
($\Delta t=0{,}01$, $Re=10$):

- repouso e velocidades uniformes preservados;
- histórico convectivo;
- composição dos módulos e eq. (12.20) com tolerância $10^{-14}$;
- resíduo do Poisson;
- pressão de média nula;
- conservação da quantidade de movimento em 20 passos;
- diagnósticos conferidos com os campos;
- tempo e iterações em 12 passos;
- zero passos;
- 11 entradas inválidas;
- falhas da projeção e do preditor (overflow) informadas por stat, sem
  interrupção, com o estado anterior preservado.

Na validação cruzada, os dois códigos partem dos mesmos campos (arquivo
binário). $G$ é a amplificação medida pelo método da seção 6.1 da 10.1 no
horizonte de cada caso, e $L=64\,N\,G\,\varepsilon$ ($64\varepsilon$ sem
passos).

| Caso | $N$ | $G$ | Maior diferença relativa dos campos | $L$ |
| --- | --- | --- | --- | --- |
| acoplado 8×6 | 0 | 1 | 0 (bit a bit) | $1{,}42\times10^{-14}$ |
| acoplado 8×6 | 1 | 3630,24 | $1{,}33\times10^{-14}$ | $5{,}16\times10^{-11}$ |
| acoplado 8×6 | 20 | 1701,01 | $3{,}08\times10^{-13}$ | $4{,}83\times10^{-10}$ |
| acoplado 32×24 | 50 | 430,91 | $8{,}88\times10^{-14}$ | $3{,}06\times10^{-10}$ |
| caso1 (KH) 64×64, $\Delta t=0{,}0025$, $Re=1000$ | 20 | 57,92 | $1{,}23\times10^{-14}$ | $1{,}65\times10^{-11}$ |
| caso3_01 (dipolo) 64×64, $\Delta t=0{,}0051345$, $Re=1000$ | 20 | 41,68 | $7{,}26\times10^{-15}$ | $1{,}18\times10^{-11}$ |

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos |
| `test_navier_stokes` (32 verificações) | aprovado nos dois perfis |
| 6 casos × 2 perfis | 12/12; resultados idênticos nos dois perfis |
| Iteração e tempo | idênticos bit a bit em todos os instantes |
| Diagnósticos físicos (energia, momentos, $u_{max}$, $v_{max}$, pressão média, divergência intermediária, CFL) | maior diferença relativa à escala natural: $2{,}87\times10^{-16}$ |
| CFL passo a passo dentro de $64\varepsilon$ (critério 5) | 158/158 instantes por perfil |
| Divergência máxima Fortran | $\le1{,}49\times10^{-13}$ ($<10^{-10}$, etapa 9) |
| Resíduo do Poisson Fortran | $\le10^{-12}\max|D_h(u^*)|/\Delta t$ em todos os passos |
| $\Delta t<0$ e campo inicial divergente × 2 perfis | 4/4: `ValueError` no Python, stat 1 e 4 no Fortran |
| `tests.test_fortran_navier_stokes` | 4/4, 0 ignorados |

Total: 16/16.

## 5. Interpretação e limitações

[INTERPRETAÇÃO] Sem passos, o estado inicial e seus diagnósticos são
idênticos bit a bit, o que confirma `zero_mean` e as somas *pairwise*. A partir
do primeiro passo, as diferenças vêm apenas da FFT (10.8). Elas ficam abaixo
de $G\varepsilon$ em todos os casos, isto é, dentro da ordem esperada pelo
diagnóstico da seção 6.1 da 10.1, e de duas a quatro ordens abaixo de $L$.

- **$G$ elevado nos casos acoplados:** vem da pressão. A perturbação de
  1 ulp em $u_0$, $v_0$ não é discretamente solenoidal, e a projeção a
  converte em $\phi\sim U h/\Delta t$, muito maior que $\max|p|\approx0{,}01$
  ($h=2\pi/8$, $\Delta t=0{,}01$). A medida segue o método da 10.1 sem
  ajuste. Para os campos de velocidade, $G\le41$.
- **Horizonte:** é curto (20 a 50 passos). As trajetórias completas dos
  casos físicos são comparadas na 10.14 com os limites calibrados na 10.1.
- **Erros cobertos só pelos testes nativos:** o overflow e a falha da
  projeção. O `run_component` não injeta falhas.
