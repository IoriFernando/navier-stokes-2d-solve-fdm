# Microetapa 10.6 — Equação do calor explícita em Fortran

Registro técnico. Traduz `src/python/heat_explicit.py`. O código Python, seus
testes e os experimentos de `experiments/calor/` não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Euler explícito do calor periódico (Exercício 12.2): testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2 |
| Resultados | [`validacao_calor_explicito.json`](../resultados/calor_explicito/validacao_calor_explicito.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, Exercício 12.2: $\partial_tu=\Delta u+f$
em domínio periódico, Euler explícito com o Laplaciano de cinco pontos.

[DERIVAÇÃO] $u^{n+1}=u^n+\Delta t\,(L_hu^n+f)$ é estável para
$\Delta t\le \mathrm{cfl}/[2(\Delta x^{-2}+\Delta y^{-2})]$, $0<\mathrm{cfl}\le1$.
Com $s=\min(\Delta x,\Delta y)$ e $r=s/\max(\Delta x,\Delta y)$, o limite é
$\Delta t=(\mathrm{cfl}\,s/(2(1+r^2)))\,s$, forma que evita $\Delta x^2$ fora da
faixa de float64.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO] Módulo `heat_explicit_mod`
(`src/fortran/heat_explicit.f90`):

| Python | Fortran |
| --- | --- |
| `stable_time_step(grid, cfl)` | `stable_time_step(grid, cfl, dt, stat)` |
| `heat_step(u, source, grid, dt)` | `heat_step(u, source, grid, dt, u_next, stat)` |
| `ValueError` / `FloatingPointError` | `HEAT_ERR_DIMENSION`, `HEAT_ERR_NONFINITE`, `HEAT_ERR_PARAMETER`, `HEAT_ERR_OVERFLOW` |

- Mesma expressão `u + dt * (lap + source)` e mesmo cálculo do limite.
- A finitude é testada antes das comparações ordenadas (NaN sinalizaria
  *invalid* no perfil Debug).
- `run_component` recebeu os ramos `stable_time_step` e `heat_explicit`
  (`n_steps` passos a partir de $u_0$ e da fonte lidos do Python).

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_heat_explicit --output-on-failure
ctest --test-dir build/release -R test_heat_explicit --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_calor_explicito
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_heat_explicit
```

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos |
| `test_heat_explicit` (14 verificações) | aprovado nos dois perfis |
| `stable_time_step`: 4 malhas × 3 cfl × 2 perfis | 24/24 idênticos bit a bit |
| Trajetória 20×50 após 1, 10, 100 e 404 passos (equilíbrio do Python), 2 perfis | 8/8 idênticas bit a bit |
| $\Delta t$ acima do limite | 2/2: `ValueError` no Python, stat 3 no Fortran |
| `tests.test_fortran_heat_explicit` | 3/3, 0 ignorados |

Total da validação cruzada: 34/34. Os testes nativos reproduzem
`tests/test_heat_explicit.py`: $\Delta t=1/2050$, espaçamento enorme
($\Delta t=0{,}125$), primeiro passo $=\Delta t f$, dez passos contra a
amplitude discreta (limite $10^{-12}$), equilíbrio entre os passos 100 e 1000
com $\varepsilon<10^{-6}$ e entradas inválidas.

## 5. Interpretação e limitações

[INTERPRETAÇÃO] Como os operadores (10.5), o avanço explícito é idêntico bit a
bit ao Python, inclusive após 404 passos. O teste nativo do equilíbrio usa a
soma sequencial de `sum`, e não a soma *pairwise* do NumPy; isso só afeta o
critério de parada local do teste, não o avanço.
