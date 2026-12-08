# Validação do Thomas com lado direito complexo

**Microetapa 6.6 — Equação de Poisson periódica**

[DERIVAÇÃO] Para uma matriz real $A$, a equação $Ax=d_R+i d_I$ equivale a resolver
$Ax_R=d_R$ e $Ax_I=d_I$ com a mesma fatoração. Os modos de Fourier em $x$ do
Poisson periódico têm essa estrutura. [Danaila et al., capítulo 12, Algoritmos 12.4–12.6](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DECISÃO DE IMPLEMENTAÇÃO] As diagonais e os fatores permanecem reais em dupla
precisão. O lado direito inteiro ou real é convertido para `float64` e o complexo
para `complex128`. `prepare_thomas` guarda os fatores do sistema convencional,
incluindo uma cópia da superdiagonal. `solve_thomas` aplica os fatores a cada
lado direito. O Thomas periódico reutiliza os fatores e a correção de posto um
já empregados pelo ADI. A conversão preserva as duas componentes antes da
checagem de finitude.

## Critério de aprovação

Exigir erro absoluto, erro relativo, diferença para `numpy.linalg.solve` e
resíduo $\lVert Ax-d\rVert_2$ de até $10^{-12}$ nos sistemas bem condicionados
de quatro incógnitas e escala unitária. Calcular o máximo entre os dois lados
direitos em cada combinação de matriz, tipo e interface. Para o modo de Fourier
da malha $8\times4$, aplicar o mesmo limite ao erro e ao resíduo em norma máxima.
A suíte deve confirmar a rejeição de valores não finitos na componente
imaginária, a preservação das entradas e a reutilização da preparação.

## Resultados em 2026-12-08

[RESULTADO EXPERIMENTAL] Os quatro critérios foram atendidos. Os resultados
do convencional direto e preparado coincidiram nos casos medidos. Para o
periódico, as resoluções direta, preparada e em lote também coincidiram.

| Sistema | Lado direito | Erro absoluto | Erro relativo | Diferença para NumPy | Resíduo |
| --- | --- | ---: | ---: | ---: | ---: |
| Convencional | Real | 4,58e-16 | 1,21e-16 | 0 | 1,83e-15 |
| Convencional | Complexo | 4,58e-16 | 1,03e-16 | 0 | 1,83e-15 |
| Periódico | Real | 2,72e-16 | 1,09e-16 | 5,00e-16 | 2,04e-15 |
| Periódico | Complexo | 5,10e-16 | 1,15e-16 | 9,29e-16 | 1,83e-15 |

[RESULTADO EXPERIMENTAL] Para o modo $m=1$ em $x$, o erro máximo foi
`3,905078975189e-15` e o resíduo máximo foi `3,552713678801e-15`. Os 66 testes
passaram com avisos tratados como erros. Os cinco experimentos de regressão
terminaram com sucesso. O resíduo relativo do ADI foi `8,437345635541e-17`. O
calor explícito e o implícito pararam em 404 e 5 avanços, respectivamente.

[INTERPRETAÇÃO] A evidência valida a adaptação dos dois algoritmos para matrizes
reais nos casos testados, incluindo a interface periódica para um modo da FFT.
A validação do Poisson completo pertence às microetapas seguintes. Na
metodologia, registrar as interfaces em 3.4, os sistemas em 3.6 e as normas de
erro e resíduo em 3.8.

## Reprodução

Os resultados foram obtidos com Python 3.12.14 e NumPy 2.3.5. Na raiz do
repositório, use `python` ou o executável do ambiente virtual.

```powershell
python -B -W error -m unittest discover -s tests
python -B -m experiments.tomas.valida_thomas
python -B -m experiments.tomas.valida_thomas_periodico
python -B -m experiments.tomas.valida_thomas_periodico_preparado
python -B -m experiments.calor.valida_calor_explicit
python -B -m experiments.calor.valida_calor_implicit
```

O bloco abaixo reproduz as métricas da tabela e do modo de Fourier. Em cada
grupo, os resultados aparecem na ordem direta, preparada e em lote quando
aplicável.

```powershell
@'
import numpy as np

from src.python.thomas import Thomas

a = np.array([-0.25, -1, -0.75, -0.5])
b = np.array([4, 5, 4.5, 6])
c = np.array([-0.5, -0.75, -1, -0.5])
a_open, c_open = a[1:], c[:-1]
ordinary_matrix = np.diag(a_open, -1) + np.diag(b) + np.diag(c_open, 1)
cyclic_matrix = ordinary_matrix.copy()
cyclic_matrix[0, -1], cyclic_matrix[-1, 0] = a[0], c[-1]
expected = np.array([
    [1 + 2j, -2 + 0.25j],
    [2 - 1j, 0.5 + 1j],
    [-1 + 0.5j, 3 - 0.5j],
    [0.5 - 2j, -1 + 2j],
])
ordinary = Thomas.prepare_thomas(a_open, b, c_open)
cyclic = Thomas.prepare_cyclic_thomas(a, b, c)

for exact in (expected.real, expected):
    for matrix, prepared in ((ordinary_matrix, ordinary), (cyclic_matrix, cyclic)):
        rhs = matrix @ exact
        reference = np.linalg.solve(matrix, rhs)
        if matrix is ordinary_matrix:
            direct = [Thomas.thomas(a_open, b, c_open, col) for col in rhs.T]
            reused = [Thomas.solve_thomas(prepared, col) for col in rhs.T]
            solutions = (np.column_stack(direct), np.column_stack(reused))
        else:
            direct = [Thomas.cyclic_thomas(a, b, c, col) for col in rhs.T]
            reused = [Thomas.solve_cyclic_thomas(prepared, col) for col in rhs.T]
            batch = Thomas.solve_cyclic_thomas_batch(prepared, rhs)
            solutions = (np.column_stack(direct), np.column_stack(reused), batch)

        label = "convencional" if matrix is ordinary_matrix else "periodico"
        for solution in solutions:
            error = np.linalg.norm(solution - exact, axis=0)
            values = (
                np.max(error),
                np.max(error / np.linalg.norm(exact, axis=0)),
                np.max(np.linalg.norm(solution - reference, axis=0)),
                np.max(np.linalg.norm(matrix @ solution - rhs, axis=0)),
            )
            assert max(values) <= 1e-12
            print(label, exact.dtype, *(f"{value:.12e}" for value in values))

nx, ny = 8, 4
phi = np.sin(2 * np.pi * np.arange(nx) / nx)[:, None] * (1 + np.arange(ny))
qx = np.roll(phi, 1, axis=0) - 2 * phi + np.roll(phi, -1, axis=0)
qy = np.roll(phi, 1, axis=1) - 2 * phi + np.roll(phi, -1, axis=1)
rhs_mode = np.fft.fft(qx + qy, axis=0)[1]
exact_mode = np.fft.fft(phi, axis=0)[1]
neighbors = np.ones(ny)
center = np.full(ny, -2 - 4 * np.sin(np.pi / nx)**2)
mode_matrix = np.diag(center) + np.diag(neighbors[1:], -1) + np.diag(neighbors[:-1], 1)
mode_matrix[0, -1] = mode_matrix[-1, 0] = 1
mode_prepared = Thomas.prepare_cyclic_thomas(neighbors, center, neighbors)
mode = Thomas.solve_cyclic_thomas(mode_prepared, rhs_mode)
error = np.max(np.abs(mode - exact_mode))
residual = np.max(np.abs(mode_matrix @ mode - rhs_mode))
assert max(error, residual) <= 1e-12
print(f"FFT erro_maximo={error:.12e} residuo_maximo={residual:.12e}")
'@ | python -B -W error -
```
