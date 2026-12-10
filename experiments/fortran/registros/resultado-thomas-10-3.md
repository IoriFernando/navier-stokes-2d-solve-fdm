# Microetapa 10.3 — Thomas convencional e periódico em Fortran

Registro técnico. Implementa e valida o primeiro módulo numérico Fortran.
Malha, operadores, calor, ADI, Poisson e Navier–Stokes ainda não existem em
Fortran. Os algoritmos e os testes Python não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Thomas convencional e periódico: testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos das microetapas 10.1–10.3 ainda fora de commit |
| Ambiente | o mesmo da 10.2: Windows 11 Pro x86_64, GNU Fortran 13.2.0, CMake 3.29.2, Ninja 1.12.0, Python 3.10.11, NumPy 2.2.6 |
| Resultados | [`validacao_thomas.json`](../resultados/thomas/validacao_thomas.json), [`validacao_thomas.csv`](../resultados/thomas/validacao_thomas.csv) e `solucoes_thomas.npz` |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, Algoritmo 12.5 (pp. 268–269): o
sistema tridiagonal com subdiagonal $a_k$, diagonal $b_k$ e superdiagonal $c_k$
é resolvido por eliminação direta e substituição regressiva. O Algoritmo 12.6
(pp. 269–270, eq. 12.68) trata a matriz periódica, cujos cantos são $a_1$ (linha 1,
coluna $n$) e $c_n$ (linha $n$, coluna 1), como $M=M^*+v\,w^T$. Segundo a nota 14
do livro, essa decomposição é semelhante à fórmula de Sherman–Morrison.

[DERIVAÇÃO] Com $v=(a_1,0,\dots,0,c_n)^T$ e $w=(1,0,\dots,0,1)^T$, $M^*$ difere de
$M$ só em $b^*_1=b_1-a_1$ e $b^*_n=b_n-c_n$. Resolvendo $M^*y=d$ e $M^*z=v$,

$$x=y-\frac{y_1+y_n}{1+z_1+z_n}\,z.$$

Cada resolução custa $O(n)$. A preparação ($M^*$ fatorada, $z$ e o denominador)
é reaproveitada para vários lados direitos.

## 3. Auditoria da referência Python (`src/python/thomas.py`)

[RESULTADO EXPERIMENTAL] Contrato observado no código e em
`tests/test_thomas.py` (12 testes) e `tests/test_cyclic_thomas.py` (14 testes):

| Aspecto | Convencional | Periódico |
| --- | --- | --- |
| Funções | `thomas`, `prepare_thomas`, `solve_thomas` | `cyclic_thomas`, `prepare_cyclic_thomas`, `solve_cyclic_thomas`, `solve_cyclic_thomas_batch` |
| Diagonais | `a(n-1)`, `b(n)`, `c(n-1)`; não há posições sem uso | `a`, `b`, `c` com $n$ elementos; `a[0]` e `c[-1]` são os cantos |
| Dimensão mínima | $n\ge1$ | $n\ge3$ |
| Tipos | diagonais reais (complexas são rejeitadas); RHS real ou complexo, convertido para float64/complex128 | idem; lote `(n, m)` com $m\ge1$ |
| RHS complexo | partes real e imaginária resolvidas como colunas reais com os mesmos fatores | idem |
| Pivô | erro se $|p_i|\le10^{-12}\,s_i$, com $s_i=\max(|b_i|,|a_{i-1}|,|c_i|)$ dos coeficientes **de entrada** da fatoração | o mesmo critério aplicado a $M^*$ |
| Denominador | — | erro se $|1+z_1+z_n|<10^{-12}$ (absoluto) |
| Erros | `ValueError` (dimensão, não finito, diagonal complexa), `ZeroDivisionError` (pivô, denominador), `FloatingPointError` (estouro em `errstate`) | idem |
| Entradas | copiadas; nunca alteradas; preparação somente leitura | idem |

## 4. Implementação Fortran

[DECISÃO DE IMPLEMENTAÇÃO] Módulo `linear_solvers_mod`, em
`src/fortran/linear_solvers.f90`. O nome segue o roteiro da 10.3; a 10.1
previa `thomas.f90`. Correspondência com o Python:

| Python | Fortran | Observação |
| --- | --- | --- |
| `prepare_thomas(a, b, c)` | `prepare_thomas(a, b, c, factors, stat)` | `type(tridiagonal_factors)`: multiplicadores, pivôs, superdiagonal |
| `solve_thomas(prepared, d)` | `solve_thomas(factors, d, x, stat)` | genérico: `d`, `x` reais ou complexos |
| `thomas(a, b, c, d)` | `thomas(a, b, c, d, x, stat)` | genérico real/complexo |
| `prepare_cyclic_thomas(a, b, c)` | `prepare_cyclic_thomas(a, b, c, prepared, stat)` | `type(cyclic_factors)`: fatores de $M^*$, `z`, denominador |
| `solve_cyclic_thomas(prepared, d)` | `solve_cyclic_thomas(prepared, d, x, stat)` | genérico real/complexo |
| `cyclic_thomas(a, b, c, d)` | `cyclic_thomas(a, b, c, d, x, stat)` | genérico real/complexo |
| `solve_cyclic_thomas_batch(prepared, rhs)` | `solve_cyclic_thomas_batch(prepared, rhs, x, stat)` | lote `(n, m)`, uma coluna contígua por sistema (uso previsto no ADI) |

Decisões:

- **Tipos.** As diagonais são `real(dp)` e `d`/`x` são `real(dp)` ou
  `complex(dp)`, por interfaces genéricas. Diagonais complexas são rejeitadas
  em tempo de compilação, pela interface; não há verificação em execução.
  Assim ficam cobertas as combinações usadas pelo ADI (real) e pelo Poisson
  híbrido (coeficientes reais e RHS complexo).
- **Complexos.** Como no Python, as partes real e imaginária são resolvidas
  como duas colunas reais com os mesmos fatores. Não há conversão de
  coeficientes para complexo nem divisão complexa por pivô real, que poderia
  estourar com pivôs subnormais.
- **Erros.** Os erros retornam pelo argumento `stat`, com as constantes públicas
  `THOMAS_OK`, `THOMAS_ERR_DIMENSION`, `THOMAS_ERR_NONFINITE`,
  `THOMAS_ERR_PIVOT`, `THOMAS_ERR_DENOMINATOR` e `THOMAS_ERR_OVERFLOW`. O núcleo
  não usa `error stop`. Uma preparação que falhou fica inutilizável: `n`
  permanece 0 e `z` só é alocado no sucesso. A resolução com ela devolve
  `THOMAS_ERR_DIMENSION`.
- **Tolerâncias.** Ficam as do Python, sem tolerâncias novas: pivô
  $10^{-12}\,s_i$ (com `<=`) e denominador $10^{-12}$ (com `<`).
- **Entradas.** Todas são `intent(in)`. Os testes verificam a preservação
  comparando os bits.
- **Ordem das operações.** É a mesma do Python:
  `p(i) = p(i) - m(i-1)*c(i-1)` e `x(i) = (x(i) - c(i)*x(i+1))/p(i)`. Sem
  `-march`, o gfortran não gera FMA no x86-64 básico.
- **Custo.** Tempo $O(n)$ por resolução e memória auxiliar $O(n)$: escala das
  linhas, fatores, `z` e dois vetores temporários no caso complexo. Não há
  matriz densa.

[DECISÃO DE IMPLEMENTAÇÃO] Infraestrutura de validação, fora do núcleo:

- `src/fortran/app/run_thomas.f90` lê um `namelist` (algoritmo, tipo, $n$, $m$)
  e um binário *stream* com `a`, `b`, `c` e o lote de RHS em ordem Fortran,
  conforme a decisão da 10.1. Grava a solução e imprime `stat`.
- `src/fortran/CMakeLists.txt` passou a compilar `linear_solvers.f90` depois de
  `precision.f90`, a registrar `test_thomas` e `test_cyclic_thomas` no CTest e
  a gerar `run_thomas`.

## 5. Testes nativos

[RESULTADO EXPERIMENTAL] O resíduo é calculado com as diagonais originais, sem
matriz densa, e a tolerância é a do Python ($10^{-12}$):

- **`tests/fortran/test_thomas.f90`, 32 verificações.** Repete os 12 testes de
  `test_thomas.py`: uma equação; pivô subnormal com RHS complexo, direto e
  preparado; RHS complexo $3\times3$ preparado e reutilizado, com resíduo e
  preservação das entradas; entradas inválidas; pivôs nulos inicial,
  intermediário e final; pivô relativo à escala ($10^{-200}$, $10^{-13}$,
  $10^{200}$); entradas não finitas. Acrescenta um sistema $50\times50$ não
  simétrico, real e complexo, e a rejeição de uma preparação que falhou.
- **`tests/fortran/test_cyclic_thomas.f90`, 31 verificações.** Repete os 14
  testes de `test_cyclic_thomas.py`: lote complexo com coeficientes subnormais;
  solução conhecida com $n=4$; $n=3$ com cantos diferentes (cantos vizinhos das
  diagonais); RHS complexo direto, preparado e em lote; NaN e infinito na parte
  imaginária; reuso da preparação; dimensões inválidas; $n<3$; denominador
  nulo; pivô nulo em $M^*$; lote na escala $10^{-160}$; lote sem colunas.
  Acrescenta $n=37$ não simétrico, real e complexo, e o formato do ADI
  ($-\beta$, $1+2\beta$, $-\beta$, $n=64$, 3 colunas).

Os dois programas compilaram, nesta ordem, só em Debug: primeiro o
convencional (32/32), depois o periódico (31/31).

## 6. Comandos e compilação

```text
cmake -S src/fortran -B build/debug -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --build build/debug --clean-first
ctest --test-dir build/debug --output-on-failure
(idem com build/release e -DCMAKE_BUILD_TYPE=Release)
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_thomas
.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

[RESULTADO EXPERIMENTAL] Antes de cada perfil, `build/<perfil>` foi apagado:

| Perfil | Configurar / compilar / CTest | Avisos | CTest | Tempo total* |
| --- | --- | --- | --- | --- |
| Debug | 0 / 0 / 0 | 0 | 3/3: `test_precision` 0,12 s, `test_thomas` 0,14 s, `test_cyclic_thomas` 0,26 s | 9,1 s |
| Release | 0 / 0 / 0 | 0 | 3/3: 0,06 s, 0,11 s, 0,09 s | 11,6 s |

\* Configuração + compilação + CTest, medidos pelo relógio do shell. Não é
benchmark.

## 7. Validação cruzada Python × Fortran

[DECISÃO DE IMPLEMENTAÇÃO] `experiments/fortran/validacao/valida_thomas.py`
resolve os mesmos dados por quatro caminhos: solução conhecida ($d=Mx$),
`thomas.py`, `numpy.linalg.solve` (matriz densa montada só na validação) e
`run_thomas` em cada perfil. Os casos são:

- os sistemas dos testes Python;
- o formato do ADI com $\beta=0{,}4$ e $\beta=40$ ($n=64$, 3 colunas);
- sistemas pseudoaleatórios gerados pelo NumPy (semente 20261209), não
  simétricos e diagonalmente dominantes, com $n\in\{2,10,64,257\}$
  (convencional) e $\{3,17,64,257\}$ (periódico), reais (3 colunas) e
  complexos (2 colunas);
- quatro casos inválidos.

Os dados são gravados em binário e lidos pelo Fortran, sem depender do
gerador aleatório do Fortran.

Critérios:

- erro relativo L2 contra a solução conhecida $\le10^{-12}$, a tolerância dos
  testes Python;
- resíduo normalizado
  $\|Mx-d\|_\infty/(\|M\|_\infty\|x\|_\infty+\|d\|_\infty)\le10^{-12}$;
- Python × NumPy $\le10^{-12}$, exceto no caso de coeficientes subnormais,
  em que o NumPy não é usado e isso fica registrado;
- Python × Fortran: $\|F-P\|_\infty/\|P\|_\infty\le64\max(\varepsilon,s_{ulp})$,
  em que $s_{ulp}$ é a variação relativa da solução Python com $d$ deslocado
  de 1 ulp (critério 2 da 10.1);
- casos inválidos: a mesma classe de erro nos dois códigos.

O erro relativo é indefinido para referência nula e é registrado como `None`.

[RESULTADO EXPERIMENTAL] Execução de 09/12/2026, 20:33, em 6,0 s:

| Resultado | Valor |
| --- | --- |
| Casos / linhas (casos × perfis) | 32 / 64 |
| Linhas aprovadas | **64/64** |
| Casos válidos / inválidos | 28 / 4 |
| Linhas válidas idênticas bit a bit ao Python | 54 de 56 |
| Maior erro relativo L2 (Fortran × exato) | $5{,}33\times10^{-15}$ |
| Maior resíduo normalizado | $1{,}16\times10^{-15}$ |
| Maior diferença relativa Python × Fortran | $1{,}84\times10^{-17}$ |
| Maior $s_{ulp}$ | $9{,}87\times10^{-15}$ |
| Inválidos: pivô nulo, pivô pequeno para a escala, denominador nulo, pivô nulo em $M^*$ | Python `ZeroDivisionError` com a classe esperada; Fortran `stat` 3, 3, 4 e 3, nos dois perfis |

[RESULTADO EXPERIMENTAL] As duas linhas que não são idênticas bit a bit são as
do caso `per_aleatorio_complexo_n3`, uma em cada perfil, com diferença
relativa $1{,}84\times10^{-17}$ contra o limite $1{,}70\times10^{-14}$. A causa
foi verificada diretamente. No Python, o fator
$(y_1+y_n)/(1+z_1+z_n)$ do caso complexo é uma divisão complexa do NumPy, que
multiplica pelo recíproco $1/(1+z_1+z_n)$: o resultado coincidiu bit a bit com
`num * (1/den)`. O Fortran divide cada parte, exatamente como o próprio Python
faz no caso real. Ambos estão corretos e diferem em 1 ulp nesse fator. O
Python não foi alterado.

## 8. Regressão Python

[RESULTADO EXPERIMENTAL] `unittest discover`: **258 testes, 258 aprovados, 0
reprovados, 0 ignorados**, em 51,121 s. São os 253 anteriores mais 5 de
`tests/test_fortran_thomas.py`: 3 de infraestrutura e 2 de execução, Debug e
Release. Os testes de execução rodaram de fato.

## 9. Limitações

- [INTERPRETAÇÃO] No perfil Debug, `-ffpe-trap=overflow` interrompe o programa
  antes de `THOMAS_ERR_OVERFLOW` ser devolvido; o código só aparece em
  Release. Como no Python, não há teste de estouro.
- [INTERPRETAÇÃO] O Algoritmo 12.6 exige que $M^*$ seja fatorável sem
  pivotamento e que $1+z_1+z_n\ne0$. Isso não é garantido para qualquer matriz
  periódica invertível, como mostra o caso do pivô nulo em $M^*$ com $a_1=b_1$.
  No formato do ADI, ela foi verificada para $\beta=0{,}4$ e $\beta=40$; os
  valores de $\beta$ das simulações serão verificados na microetapa do ADI.
- Um teste ignorado, numa cópia sem `build/`, não conta como validação.
- Os tempos incluem compilação e execução de testes e não medem desempenho.
