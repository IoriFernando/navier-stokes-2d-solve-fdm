# Preparação dos coeficientes de Poisson

**Microetapa 6.8 — Validação das fatorações por modo de Fourier**

A [revisão pós-auditoria](resultado-revisao-pos-auditoria.md) registra a
resolução posterior do modo regular rejeitado na malha $4\times16$
durante o ensaio original desta nota.

[FONTE] Danaila et al., capítulo 12, equações (12.45) a (12.51) e Algoritmo 12.4,
apresentam a transformação em $x$ e os sistemas tridiagonais em $y$.
[Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] A segunda diferença em $x$ tem autovalor
$k_m=2[\cos(2\pi m/N_x)-1]/\Delta x^2$. A identidade
$\cos(2t)-1=-2\sin^2(t)$ dá
$k_m=-4\sin^2(\pi m/N_x)/\Delta x^2$. A forma em seno evita a subtração
entre valores próximos quando $m/N_x$ é pequeno. Avaliar o seno em
$\pi\min(m,N_x-m)/N_x$ usa o mesmo argumento para os dois membros de cada
par conjugado. Logo $k_0=0$ e $k_m<0$ para $m\ne0$.

[DECISÃO DE IMPLEMENTAÇÃO] `prepare_poisson(nx, ny, dx, dy)` prepara
$M_m=D_{yy,h}+k_m I$ com diagonais laterais $1/\Delta y^2$ e central
$-2/\Delta y^2+k_m$. A preparação guarda a forma da malha, os espaçamentos,
o vetor $k$ na ordem da FFT e as fatorações. Nos modos regulares, os dois
cantos periódicos são preparados pelo Thomas periódico. `regular_systems[m-1]`
é o sistema do modo $m$. No modo zero, fixar temporariamente $z_0=0$ e remover
a primeira linha e coluna de $D_{yy,h}$ deixa $N_y-1$ incógnitas para o Thomas
convencional. A preparação usa somente os parâmetros da malha.
[Código de preparação](../../src/python/poisson.py)

[DECISÃO DE IMPLEMENTAÇÃO] A malha segue os limites do projeto de
$N_x,N_y\geq3$ e espaçamentos positivos e finitos. A preparação rejeita
coeficientes fora da faixa utilizável em precisão dupla. Se o Thomas
periódico rejeita um sistema, o diagnóstico identifica o modo. O limite do
denominador cíclico foi mantido para malhas muito alongadas.

## Critérios

[DECISÃO DE IMPLEMENTAÇÃO] Verificar o zero, o sinal e a simetria dos
autovalores. Comparar a ação do Laplaciano denso em $x$ sobre os modos
complexos com seus autovalores. Exigir desvio máximo de até $10^{-12}$ nos
casos de referência. Em $y$, construir as matrizes densas com o estêncil
periódico e a forma em cosseno do deslocamento. Para cada fatoração, comparar
a solução com uma solução manufaturada e com `numpy.linalg.solve`, com erro
máximo de até $10^{-12}$. O resíduo relativo usa a norma infinito matricial
aplicada às colunas de lados direitos. Exigir resíduo relativo de até
$10^{-12}$, incluindo a equação retirada do modo zero no teste manufaturado.

## Resultados em 2026-12-08

[RESULTADO EXPERIMENTAL] Em todas as malhas, o erro de simetria foi zero,
os modos regulares tiveram $k_m<0$ e $k_0$ foi nulo. As métricas abaixo
foram obtidas com Python 3.12.14 e NumPy 2.3.5.

| Malha | $\Delta x$ | $\Delta y$ | Desvio espectral em $x$ | Diferença para NumPy nos modos regulares | Resíduo relativo regular | Diferença para NumPy no modo zero | Resíduo relativo do modo zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $5\times4$ | 0,25 | 0,4 | 1,59e-14 | 6,28e-16 | 3,20e-16 | 3,14e-16 | 1,42e-16 |
| $6\times3$ | 0,4 | 0,75 | 2,70e-14 | 6,28e-16 | 4,46e-16 | 0 | 0 |
| $7\times5$ | 0,6 | 0,2 | 1,28e-14 | 3,30e-15 | 3,13e-16 | 4,71e-16 | 1,42e-16 |

[RESULTADO EXPERIMENTAL] Os 7 testes novos e os 74 testes da suíte passaram
com avisos tratados como erros. A regressão do Thomas periódico preparado
reproduziu os resultados anteriores. Para $N_x=4$, $N_y=16$, $\Delta x=1$ e
$\Delta y=10^{-7}$, a verificação do denominador cíclico rejeitou $m=1$ e
a mensagem de erro identificou esse modo.

[INTERPRETAÇÃO] As fatorações correspondem às matrizes dos modos nos casos
validados. A malha e a construção dos sistemas correspondem às seções 3.2
e 3.3 da metodologia. A preparação reutilizável pertence à seção 3.4 e a
validação às seções 3.6 e 3.8.

## Reprodução

Na raiz do repositório, use `python` ou o executável do ambiente virtual.

```powershell
python -B -W error -m unittest discover -s tests -p test_poisson.py -v
python -B -W error -m unittest discover -s tests
python -B -W error -m experiments.tomas.valida_thomas_periodico_preparado
```

O bloco abaixo imprime, por malha, o desvio espectral, o desvio de simetria,
a diferença para NumPy e o resíduo relativo dos modos regulares, seguidos
pela diferença para NumPy e o resíduo relativo do modo zero.

```powershell
@'
import numpy as np

from src.python.poisson import prepare_poisson
from src.python.thomas import Thomas


def periodic_matrix(n, h):
    identity = np.eye(n)
    return (
        np.roll(identity, 1, axis=0) + np.roll(identity, -1, axis=0) - 2 * identity
    ) / h**2


for nx, ny, dx, dy in ((5, 4, 0.25, 0.4), (6, 3, 0.4, 0.75), (7, 5, 0.6, 0.2)):
    prepared = prepare_poisson(nx, ny, dx, dy)
    wave_numbers = np.arange(nx)
    waves = np.exp(2j * np.pi * np.outer(wave_numbers, wave_numbers) / nx)
    eigen_error = np.max(np.abs(periodic_matrix(nx, dx) @ waves - waves * prepared.k))
    symmetry_error = np.max(np.abs(prepared.k[1:] - prepared.k[:0:-1]))

    matrix_y = periodic_matrix(ny, dy)
    identity = np.eye(ny)
    exact = (1 + 1j) * identity
    periodic_errors = []
    periodic_residuals = []
    for m, system in enumerate(prepared.regular_systems, start=1):
        shift = 2 * (np.cos(2 * np.pi * m / nx) - 1) / dx**2
        matrix = matrix_y + shift * identity
        rhs = matrix @ exact
        result = Thomas.solve_cyclic_thomas_batch(system, rhs)
        reference = np.linalg.solve(matrix, rhs)
        periodic_errors.append(np.max(np.abs(result - reference)))
        residual = np.linalg.norm(matrix @ result - rhs, ord=np.inf)
        periodic_residuals.append(residual / np.linalg.norm(rhs, ord=np.inf))

    reduced_rhs = matrix_y[:, 1:] @ ((1 + 1j) * np.eye(ny - 1))
    result = np.column_stack([
        Thomas.solve_thomas(prepared.zero_mode_system, col) for col in reduced_rhs[1:].T
    ])
    reference = np.linalg.solve(matrix_y[1:, 1:], reduced_rhs[1:])
    zero_error = np.max(np.abs(result - reference))
    residual = np.linalg.norm(matrix_y[:, 1:] @ result - reduced_rhs, ord=np.inf)
    zero_residual = residual / np.linalg.norm(reduced_rhs, ord=np.inf)
    errors = (eigen_error, symmetry_error, max(periodic_errors),
              max(periodic_residuals), zero_error, zero_residual)
    assert max(errors) <= 1e-12
    print(f"{nx}x{ny}", *(f"{value:.9e}" for value in errors))
'@ | python -B -W error -
```
