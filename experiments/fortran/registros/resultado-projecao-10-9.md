# Microetapa 10.9 — Projeção em Fortran

Registro técnico. Traduz `src/python/projection.py` (com o Poisson por FFT2).
O código Python, seus testes e `experiments/projection/` não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Passos C–E do Algoritmo 12.1: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2 |
| Resultados | [`validacao_projecao.json`](../resultados/projecao/validacao_projecao.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, Algoritmo 12.1, passos C–E
(eqs. 12.44, 12.49, 12.53–12.55).

[DERIVAÇÃO]

$$L_h\phi=\frac{D_h(u^*,v^*)}{\Delta t},\qquad (u,v)=(u^*,v^*)-\Delta t\,G_h\phi,\qquad
p^{n+1}=p^n+\phi-\frac{\Delta t}{2Re}L_h\phi.$$

Como $D_hG_h=L_h$ (10.5), $D_h(u,v)=D_h(u^*,v^*)-\Delta t\,L_h\phi=0$ a menos
do arredondamento. A soma periódica de $D_h$ é nula; se a média do RHS
exceder $64\varepsilon$ relativo, mas couber no arredondamento esperado
$\Delta t\,|\bar Q|\le64\varepsilon(\max|u^*|/\Delta x+\max|v^*|/\Delta y)$,
ela é subtraída antes do Poisson.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO] Módulo `projection_mod` (`src/fortran/projection.f90`):

| Python | Fortran |
| --- | --- |
| `_positive_scalar` | `positive_scalar` (função lógica) |
| `_projection_rhs(u*, v*, grid, dt)` | `projection_rhs(u*, v*, grid, dt, rhs, stat)`; média por `numpy_mean` (10.8) |
| `project_velocity(u*, v*, p, grid, dt, re, prepared)` | `project_velocity(u*, v*, p, grid, dt, re, prepared, u, v, p_new, phi, stat)` |
| `ValueError("RHS incompatível")` | `PROJECTION_ERR_INCOMPATIBLE` |

- Só a preparação FFT2 é aceita: o ramo do Poisson híbrido de
  `project_velocity` não foi traduzido (10.8), pois o solver usa FFT2.
- Os dois ramos do fator da pressão foram preservados:
  $\Delta t/(2Re)$ se $Re\le1$ e $0{,}5(\Delta t/Re)$ caso contrário.
- `p + phi - pressure_factor * lap_phi` mantém a associação do Python.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_projection --output-on-failure
ctest --test-dir build/release -R test_projection --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_projecao
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_projection
```

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos |
| `test_projection` (26 verificações) | aprovado nos dois perfis |
| 13 casos da 7.5 (M01–M07) + 2 campos aleatórios $64^2$ × 2 perfis | 30/30; maior diferença relativa $1{,}98\times10^{-15}$; menor limite $1{,}42\times10^{-14}$ |
| RHS da projeção idêntico bit a bit | 30/30 |
| Saídas idênticas bit a bit | 4/30 (campo constante e caso anisotrópico $xy$) |
| Divergência após a projeção Fortran | $\le1{,}92\times10^{-13}$ (malha M07, $\Delta y=10^{-7}$), dentro do limite relativo ao Python |
| Parâmetros inválidos × 2 perfis | 4/4: `ValueError` no Python, stat 3 no Fortran |
| `tests.test_fortran_projection` | 4/4, 0 ignorados |

Total: 34/34. Os testes nativos cobrem o campo constante, o campo solenoidal
($\phi=0$), o gradiente puro somado a um campo solenoidal em quatro malhas
(com $Re=0{,}5$, ramo $Re\le1$), a pressão da eq. 12.55, a divergência final e
entradas inválidas.

Na primeira execução, 2 de 34 linhas foram reprovadas por um defeito do
script: a escala de cada campo era o máximo do próprio campo Python, que é
quase nulo quando a projeção remove um gradiente puro (caso T06). A escala
passou a ser a da velocidade de entrada, da qual o campo herda o
arredondamento (critério 1 da 10.1); o código Fortran não mudou.

## 5. Interpretação e limitações

[INTERPRETAÇÃO] Até o RHS, a projeção é idêntica bit a bit ao Python,
inclusive a decisão de ajuste da média, que usa a soma *pairwise*. As
diferenças nas saídas vêm só da FFT (10.8) e ficam cerca de 7 vezes abaixo do
menor limite.

- O ramo de ajuste da média não foi forçado: com campos periódicos, a
  média do RHS não ultrapassou $64\varepsilon$ nos casos testados, e o teste
  Python correspondente usa `unittest.mock`.
