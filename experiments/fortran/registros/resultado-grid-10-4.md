# Microetapa 10.4 — Malha e índices periódicos em Fortran

Registro técnico. Traduz `src/python/grid.py` e cria a infraestrutura comum
de validação cruzada dos componentes (programa `run_component` e ponte Python).
O código Python e seus testes não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Malha escalonada periódica: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2: Windows 11 Pro x86_64, GNU Fortran 13.2.0, CMake 3.29.2, Ninja 1.12.0, Python 3.10.11, NumPy 2.2.6 |
| Resultados | [`validacao_grid.json`](../resultados/grid/validacao_grid.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, seção 12.3 e Fig. 12.2: malha
uniforme escalonada (MAC) em domínio periódico $[0,L_x)\times[0,L_y)$, com
$N_x\times N_y$ células distintas e sem pontos de extremo duplicados.

[DERIVAÇÃO] Com $\Delta x=L_x/N_x$ e $\Delta y=L_y/N_y$, o ponto Fortran
$(i,j)$, $1\le i\le N_x$, ocupa:

| Campo | Posição | Coordenadas |
| --- | --- | --- |
| $p$, $\chi$ | centro | $((i-\tfrac12)\Delta x,\ (j-\tfrac12)\Delta y)$ |
| $u$ | face oeste | $((i-1)\Delta x,\ (j-\tfrac12)\Delta y)$ |
| $v$ | face sul | $((i-\tfrac12)\Delta x,\ (j-1)\Delta y)$ |
| $\omega$ | vértice sudoeste | $((i-1)\Delta x,\ (j-1)\Delta y)$ |

O índice Python $k$ (base 0) corresponde ao índice Fortran $k+1$. O vizinho
periódico $i\pm1$ é `ip(i) = modulo(i, n) + 1` e `im(i) = modulo(i-2, n) + 1`,
o que reproduz `np.roll(f, ∓1)`.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO]

| Python | Fortran | Observação |
| --- | --- | --- |
| `create_grid(lx, ly, nx, ny)` → `dict` | `create_grid(lx, ly, nx, ny, grid, stat)` | `type(grid_type)` com $L$, $N$, $\Delta$, quatro vetores de coordenadas e quatro tabelas de vizinhos |
| `grid["p"]`, `grid["u"]`, `grid["v"]` | — | pares derivados das coordenadas; a posição de cada campo é documentada no módulo |
| `periodic_index(index, n)` | `periodic_index(index, n, result, stat)` | base 1: `modulo(index-1, n) + 1` |
| `ValueError` | `GRID_ERR_DIMENSION`, `GRID_ERR_DOMAIN`, `GRID_ERR_SPACING` | mesma ordem de verificação do Python (comprimentos, depois $N$, depois $\Delta$) |

- As coordenadas usam as mesmas operações de `np.arange(n) * dx` e
  `(np.arange(n) + 0.5) * dx`; por isso a comparação exigida é bit a bit.
- `nx` e `ny` só são gravados no sucesso: uma malha com `nx = 0` é inválida.
- A finitude de $L_x$, $L_y$ é testada antes das comparações ordenadas, porque
  `lx <= 0` com NaN sinaliza *invalid* e interrompe o perfil Debug
  (`-ffpe-trap=invalid`). Essa falha apareceu na primeira execução do teste
  nativo e foi corrigida.
- A verificação de tipo inteiro do Python é garantida pela declaração Fortran.

Infraestrutura criada para as microetapas seguintes:

- `src/fortran/app/run_component.f90`: lê `&componente` (namelist), um stream
  float64 de entrada e grava um stream float64 de saída; imprime `stat N`.
  Cada microetapa acrescenta um ramo `case`. Não contém cálculo próprio.
- `experiments/fortran/comum/ponte.py`: grava o namelist (reais por `repr`,
  com ida e volta exata), as entradas em ordem Fortran, executa o programa e
  lê as saídas; calcula diferença máxima, L2, relativa, ULP e igualdade de bits.
- O módulo `field_io` previsto na 10.1 não foi criado: o acesso *stream*
  nativo dispensa a camada (AGENTS.md: não criar helpers sem necessidade).

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos (raiz do repositório):

```text
cmake --build build/debug
cmake --build build/release
ctest --test-dir build/debug -R test_grid --output-on-failure
ctest --test-dir build/release -R test_grid --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_grid
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_grid
```

| Verificação | Debug | Release |
| --- | --- | --- |
| Compilação incremental, avisos | 0 | 0 |
| `test_grid` (30 verificações) | aprovado | aprovado |
| Malhas válidas bit a bit (10) | 10/10 | 10/10 |
| Entradas inválidas com a mesma classe de erro (7) | 7/7 | 7/7 |
| `periodic_index` (32 casos + período 2) | aprovado | aprovado |
| `tests.test_fortran_grid` | 4/4 (0 ignorados) | — |

As malhas incluem as dos casos físicos ($2\times1$ e $1\times1$, $64^2$), as
de Taylor–Green ($2\pi$, $16^2$ a $256^2$) e malhas irregulares
($17\times23$, $L$ de $10^{-6}$ a $3\times10^5$). Total: 36/36 linhas.

## 5. Interpretação e limitações

[INTERPRETAÇÃO] A malha Fortran é idêntica bit a bit à do Python. Toda
diferença futura entre as linguagens vem, portanto, das rotinas numéricas e
não da geometria.

- Comprimentos subnormais com $\Delta$ não nulo não foram testados
  separadamente; o caso de $\Delta$ arredondado a zero foi.
