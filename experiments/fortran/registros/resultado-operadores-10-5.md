# Microetapa 10.5 — Operadores de diferenças finitas em Fortran

Registro técnico. Traduz `src/python/operators.py`. O código Python e seus
testes não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | $\delta_{2x}$, $\delta_{2y}$, $L_h$, $G_h$, $D_h$ e $\omega_h$: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2 (gfortran 13.2.0, CMake 3.29.2, Ninja 1.12.0, Python 3.10.11, NumPy 2.2.6) |
| Resultados | [`validacao_operadores.json`](../resultados/operadores/validacao_operadores.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, seção 12.3 (eqs. 12.20–12.27):
diferenças centradas de segunda ordem na malha escalonada; o gradiente leva
$p$ dos centros às faces, a divergência leva $(u,v)$ das faces aos centros e
$D_hG_h=L_h$ vale exatamente no estêncil de cinco pontos.

[DERIVAÇÃO] Com vizinhos periódicos `ip`/`im` (10.4):

| Operador | Fórmula no ponto $(i,j)$ | Posição |
| --- | --- | --- |
| `derivative_x` | $(f_{i+1,j}-f_{i-1,j})/(2\Delta x)$ | a de $f$ |
| `derivative_y` | $(f_{i,j+1}-f_{i,j-1})/(2\Delta y)$ | a de $f$ |
| `laplacian` | $(f_{i+1,j}-2f_{ij}+f_{i-1,j})/\Delta x/\Delta x$ + idem em $y$ | a de $f$ |
| `pressure_gradient` | $((p_{ij}-p_{i-1,j})/\Delta x,\ (p_{ij}-p_{i,j-1})/\Delta y)$ | faces de $u$ e $v$ |
| `divergence` | $(u_{i+1,j}-u_{ij})/\Delta x+(v_{i,j+1}-v_{ij})/\Delta y$ | centro |
| `vorticity` | $(v_{ij}-v_{i-1,j})/\Delta x-(u_{ij}-u_{i,j-1})/\Delta y$ | vértice |

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO] Módulo `operators_mod` (`src/fortran/operators.f90`):

- mesmos nomes do Python; subrotinas `(campos, grid, resultado(s), stat)`;
- `check_scalar_field` equivale a `_scalar_field` (forma `(nx, ny)` e valores
  finitos) e é público, para reuso pelos módulos seguintes;
- laços `do j` externo e `do i` interno (*column-major*);
- a ordem das operações é a do Python: `(f(ip) - 2*f) + f(im)`, divisão dupla
  `/dx/dx` e soma das duas direções no fim;
- stat: `OPERATORS_ERR_DIMENSION` (forma), `OPERATORS_ERR_NONFINITE`
  (entrada) e `OPERATORS_ERR_OVERFLOW` (resultado não finito, só observável em
  Release; em Debug o estouro interrompe por `-ffpe-trap`, como no Thomas).

`run_component` recebeu um ramo por operador.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_operators --output-on-failure
ctest --test-dir build/release -R test_operators --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_operadores
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_operators
```

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos (um aviso de *aliasing* no próprio teste foi corrigido) |
| `test_operators` (25 verificações) | aprovado nos dois perfis |
| Validação cruzada: 5 malhas × 2 campos × 6 operadores × 2 perfis | 120/120 dentro de $64\varepsilon S$; **120/120 idênticos bit a bit**; maior diferença relativa 0 |
| Entradas com NaN (2 operadores × 2 perfis) | 4/4: `ValueError` no Python e stat 2 no Fortran |
| `tests.test_fortran_operators` | 4/4, 0 ignorados |

Os testes nativos reproduzem `tests/test_operators.py`: campos constantes,
periodicidade e direção dos eixos, bordas e posições escalonadas com valores
exatos (comparados bit a bit), $D_hG_h=L_h$ (malha $4\times3$ e malhas
$16^2$–$64^2$, limite $10^{-10}$), ordem observada $\ge1{,}8$ para os seis
operadores e o Laplaciano com $\Delta x^2$ fora da faixa ($L=4\times10^{155}$).

As malhas da validação cruzada são $4\times3$, $64^2$ em $2\times1$ e
$1\times1$, $17\times23$ e $4\times4$ com $L=4\times10^{155}$; os campos são
trigonométricos e aleatórios (semente 20261209).

## 5. Interpretação e limitações

[INTERPRETAÇÃO] Para a mesma entrada, os operadores Fortran reproduzem o
Python bit a bit. Diferenças nas etapas seguintes só podem vir de funções
transcendentes, somas de redução ou FFT.

- O teste de estouro do resultado (`OPERATORS_ERR_OVERFLOW`) não é exercitado
  em Debug, pela interrupção de ponto flutuante.
