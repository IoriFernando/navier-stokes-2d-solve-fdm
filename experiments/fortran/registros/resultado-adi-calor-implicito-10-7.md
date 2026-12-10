# Microetapa 10.7 — ADI e Helmholtz (calor implícito) em Fortran

Registro técnico. Traduz `src/python/adi.py` e `src/python/heat_implicit.py`.
O código Python, seus testes e `experiments/calor/` não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Fatoração ADI de Crank–Nicolson (problema de Helmholtz periódico) e calor implícito: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2 |
| Resultados | [`validacao_adi.json`](../resultados/adi/validacao_adi.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, eqs. 12.33–12.36 e Exercício 12.3: o
passo de Crank–Nicolson para $\partial_tu=\kappa\Delta u+f$ é escrito na forma
incremental e o operador de Helmholtz $I-\tfrac{\kappa\Delta t}{2}L_h$ é
fatorado nas duas direções (ADI).

[DERIVAÇÃO] Com $\beta_x=\kappa\Delta t/(2\Delta x^2)$ e
$\beta_y=\kappa\Delta t/(2\Delta y^2)$:

$$(I-\beta_x\delta_{xx})(I-\beta_y\delta_{yy})\,\delta u=\Delta t\,(f+\kappa L_hu^n),\qquad u^{n+1}=u^n+\delta u.$$

Cada fator é tridiagonal cíclico, com vizinhos $-\beta$ e diagonal $1+2\beta$,
e é resolvido pelo Thomas periódico (10.3): primeiro em $x$, coluna a coluna;
depois em $y$, sobre a transposta.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO]

| Python | Fortran |
| --- | --- |
| `prepare_adi(grid, dt, kappa)` → `PreparedAdi` | `prepare_adi(grid, dt, kappa, prepared, stat)` → `type(adi_type)` |
| `solve_adi(rhs, prepared)` | `solve_adi(rhs, prepared, delta, stat)` |
| comparação `(shape, dx, dy, dt, kappa)` | `adi_matches(prepared, grid, dt, kappa)` |
| `heat_step(u, source, grid, dt, prepared, kappa=)` | `heat_step(u, source, grid, dt, prepared, kappa, u_next, stat)` |
| `solve_heat(...)` → `dict` | `solve_heat(..., result, stat, residual_tol)` → `type(heat_result)`; `residual_tol` opcional (`present`) |

- $\beta$ é calculado como no Python, por `frexp`/`ldexp`: `fraction`,
  `exponent` e `scale` do Fortran seguem a mesma convenção (mantissa em
  $[0{,}5;1)$). O estouro de `ldexp` é detectado pelo expoente, antes de
  `scale`.
- O Python exige $1+2\beta+\beta$ finito. Em Fortran o teste é feito com as
  metades, que são exatas, para que $\Delta t=3{,}5\times10^{307}$ devolva
  `ADI_ERR_COEFFICIENTS` também no perfil Debug, sem interrupção por
  `-ffpe-trap=overflow`.
- A varredura em $y$ usa `transpose`, como `w.T` no Python. A 10.1 previa
  evitá-la por desempenho; a decisão foi revista: o resultado de cada coluna
  não depende da disposição na memória, e a otimização fica para a etapa 13.
- O $\varepsilon$ de `solve_heat` reproduz `np.hypot.reduce` sobre `ravel` em
  ordem C (sequencial, com `j` variando mais rápido), com o intrínseco `hypot`
  do Fortran 2008.
- `heat_step` existe nos dois módulos de calor; o programa de validação os
  distingue por renomeação no `use`.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_adi --output-on-failure
ctest --test-dir build/release -R test_adi --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_adi
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_adi
```

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos (dois avisos de comparação real no próprio teste foram removidos) |
| `test_adi` (34 verificações) | aprovado nos dois perfis |
| `solve_adi`: 6 casos × 2 perfis | 12/12; resíduo do operador fatorado $\le1{,}28\times10^{-14}$; idênticos bit a bit |
| Passos de calor (1, 1, 5 e 50 passos) × 2 perfis | 8/8, idênticos bit a bit |
| `solve_heat` (tolerância, limite, resíduo requerido, $\kappa=0{,}25$) × 2 perfis | 8/8; mesmo número de passos e motivo; campo e histórico de $\varepsilon$ idênticos bit a bit |
| Parâmetros inválidos ($\Delta t=3{,}5\times10^{307}$, $\Delta t$ máximo, $\kappa<0$) × 2 perfis | 6/6: `ValueError` no Python, stat 6 ou 4 no Fortran |
| `tests.test_fortran_adi` | 3/3, 0 ignorados |

Total: 34/34; 28 de 28 comparações de campos idênticas bit a bit. O limite de
aceitação dos sistemas, $64\max(\varepsilon,s_{ulp})$, teve $s_{ulp}$ entre
$1{,}2\times10^{-16}$ e $1{,}0\times10^{-15}$.

Na primeira execução, 10 linhas foram reprovadas pelo resíduo: a função de
referência do script usava $\beta=\kappa\Delta t/h^2$, sem o fator 1/2 de
Crank–Nicolson presente em `adi._prepare_direction`. A função foi corrigida
(e testada contra a matriz de `caso_fatorado`); o código Fortran não mudou.

Os casos de `solve_adi` cobrem o `caso_fatorado` ($4\times3$, solução
conhecida), o Exercício 12.3 ($20\times50$, $\Delta t=2/41$), as
configurações dos casos físicos ($64^2$, $\kappa=1/Re$ e $1/Pe$), o produto
extremo $\kappa\Delta t=10^{400}$ e $\kappa=0$.

## 5. Interpretação e limitações

[INTERPRETAÇÃO] O ADI e o laço do calor implícito reproduzem o Python bit a
bit, inclusive o histórico de $\varepsilon$ calculado com `hypot`: neste
ambiente, o `hypot` da biblioteca C usada pelo gfortran e o do NumPy deram o
mesmo resultado em todos os casos.

- A igualdade do `hypot` é uma observação deste ambiente, não uma garantia;
  o critério de aceitação continua sendo o de tolerância.
