# Microetapa 10.10 — Termos convectivos, CFL e integração temporal em Fortran

Registro técnico. Traduz `src/python/convection.py`,
`src/python/time_integration.py` e `src/python/predictor.py`. O código Python,
seus testes e `experiments/operadores/` não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Passos A–B do Algoritmo 12.1: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2 |
| Resultados | [`validacao_preditor.json`](../resultados/preditor/validacao_preditor.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12: eqs. (12.31)–(12.32) (termos
convectivos na malha deslocada) e eqs. (12.9) e (12.33)–(12.36) (preditor
com Adams–Bashforth, Crank–Nicolson e ADI), conforme as docstrings de
`src/python/convection.py` e `src/python/predictor.py`; Algoritmo 12.1,
passos A–B.

[DERIVAÇÃO]

$$H^{n}_{AB2}=\tfrac32H^n-\tfrac12H^{n-1},\qquad
\left(I-\frac{\Delta t}{2Re}L_h\right)\delta u=
\Delta t\left(-G_xp^n+H^n_{AB2}+\frac1{Re}L_hu^n\right),\qquad u^*=u^n+\delta u,$$

com o operador fatorado resolvido pelo ADI da 10.7 com $\kappa=1/Re$.
No primeiro passo, sem histórico, $H_{AB2}=H^n$.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO]

| Python | Fortran |
| --- | --- |
| `convective_terms(u, v, grid)` | `convection_mod::convective_terms(u, v, grid, hu, hv, stat)` |
| `adams_bashforth(h_atual, h_anterior=None)` | `time_integration_mod::adams_bashforth(h_atual, result, stat, h_anterior)` |
| `predictor(u, v, p, hu_old, hv_old, grid, dt, re, prepared=None)` | `predictor_mod::predictor(u, v, p, grid, dt, re, u_star, v_star, hu, hv, stat, hu_anterior, hv_anterior, prepared)` |
| `ValueError` | `stat` não nulo (códigos públicos de cada módulo) |

- Os produtos `fxx`, `fyy` e `fxy` e as médias nas faces seguem a ordem de
  operações do Python, com `ip_x`/`im_x` no lugar de `np.roll`.
- O AB2 é escrito como `h_atual + (0.5*h_atual - 0.5*h_anterior)`, a mesma
  associação do Python.
- Históricos ausentes são argumentos `optional`; fornecer só um deles é erro,
  como no Python.
- Sem `prepared`, o preditor monta um ADI local com $\kappa=1/Re$; com ele,
  verifica a compatibilidade por `adi_matches`.

[DECISÃO DE IMPLEMENTAÇÃO] CFL. No Python, o número CFL aparece apenas em
`_diagnostics` de `navier_stokes.py`
($\Delta t(\max|u|/\Delta x+\max|v|/\Delta y)$) e na escolha do passo dos
experimentos da etapa 9. O $\Delta t$ dos casos físicos é lido das
configurações armazenadas. Por isso não há módulo CFL separado: o cálculo é
traduzido e validado com os diagnósticos do solver na 10.11, e os $\Delta t$
são reproduzidos na 10.14.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_predictor --output-on-failure
ctest --test-dir build/release -R test_predictor --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_preditor
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_predictor
```

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos |
| `test_predictor` (17 verificações) | aprovado nos dois perfis |
| Convecção em 4 malhas (8×6, KH 64², dipolo 64², 17×23) × 2 perfis | 8/8, idênticas bit a bit |
| Preditor em 5 casos (`caso_adi` de `experiments/operadores/valida_preditor.py` com e sem histórico, $Re=10$; KH, dipolo e malha irregular com $Re=1000$) × 2 perfis | 10/10, $u^*$, $v^*$, $H_u$, $H_v$ idênticos bit a bit |
| AB2 com e sem histórico × 2 perfis | 4/4, idêntico bit a bit |
| $\Delta t<0$ × 2 perfis | 2/2: `ValueError` no Python, stat 2 no Fortran |
| `tests.test_fortran_predictor` | 3/3, 0 ignorados |

Total: 24/24, sendo 22 comparações de campos, todas idênticas bit a bit.
A sensibilidade a 1 ulp do preditor Python ficou entre
$1{,}3\times10^{-16}$ e $5{,}4\times10^{-16}$, de modo que o limite do
critério 2 não chegou a ser usado. Os testes nativos cobrem campos nulos e
uniformes, a periodicidade do fluxo misto nas bordas, um estêncil escalar
independente, a conservação global de $H$, o AB2 com resultado conhecido, o
preditor com histórico, o gradiente de pressão contra o autovalor discreto e
entradas inválidas (histórico incompleto, $\Delta t<0$, ADI preparado com
outro $Re$).

## 5. Interpretação e limitações

[INTERPRETAÇÃO] Convecção, AB2 e preditor não usam FFT nem funções
transcendentes. Com a mesma ordem de operações, o resultado é idêntico bit a
bit ao Python nos dois perfis. Assim, até o passo B do Algoritmo 12.1, o
Fortran reproduz exatamente a referência, e as diferenças do passo completo
virão apenas do Poisson por FFT (10.8).

- A incompatibilidade de histórico não é exprimível pelo `run_component`
  (a flag `historico` define quantos campos são lidos). Ela é coberta só
  pelo teste nativo.
- O CFL fica para a 10.11, como justificado na seção 3.
