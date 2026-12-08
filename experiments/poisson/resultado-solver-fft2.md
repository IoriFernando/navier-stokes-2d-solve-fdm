# Validação do solver de Poisson com FFT bidimensional

**Microetapa 6.11 — Referência independente**

[FONTE] Danaila et al., capítulo 12, equações (12.44)–(12.51), apresentam
o Laplaciano periódico e o cálculo dos autovalores da segunda diferença
na direção transformada. [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] Transformando as duas direções, cada modo $(m,n)$ é autovetor
do Laplaciano discreto com autovalor $\lambda_{m,n}=k_x[m]+k_y[n]$.
Aplica-se $k_s=-4\sin^2(\pi f_s)/\Delta s^2$ para cada direção, com as
frequências discretas $f_s$ em ciclos por amostra. Os autovalores
direcionais são não positivos e se anulam somente na frequência zero.
Logo, para um RHS compatível, usa-se
$\widehat\phi_{m,n}=\widehat Q_{m,n}/\lambda_{m,n}$ nos modos regulares
e fixa-se $\widehat\phi_{0,0}=0$ para impor média nula.

[DECISÃO DE IMPLEMENTAÇÃO] `prepare_poisson_fft` calcula e guarda a
matriz de autovalores na ordem de `fft2`. Sua primeira coluna contém os
autovalores de $x$, e sua primeira linha contém os de $y$. A divisão é
aplicada a `[1:, :]` e `[0, 1:]`. Dividir separadamente as partes real e
imaginária pelo mesmo autovalor real evita o estouro do recíproco
observado na divisão complexa com divisores subnormais. A inversa usa a
normalização padrão do NumPy, com fator $1/(N_xN_y)$, e a solução é
convertida para real após as verificações numéricas.
[FFT2](https://numpy.org/doc/2.3/reference/generated/numpy.fft.fft2.html) · [IFFT2](https://numpy.org/doc/2.3/reference/generated/numpy.fft.ifft2.html)

[DECISÃO DE IMPLEMENTAÇÃO] O módulo depende apenas de NumPy e da
biblioteca padrão. A preparação e a resolução foram executadas em um
processo em que os módulos do solver híbrido e do Thomas não foram
carregados. [Código da referência](../../src/python/poisson_fft.py)

## Critérios

[DECISÃO DE IMPLEMENTAÇÃO] Exigir
$|\operatorname{mean}(Q)|\leq64\epsilon\|Q\|_\infty$ antes de `fft2`,
com tolerância absoluta aditiva zero e $\epsilon$ da precisão dupla.
Aplicar o limite $64\epsilon\|\operatorname{Re}\phi\|_\infty$ à parte
imaginária da solução. Nos casos manufaturados com $Q=\Delta_h\phi_{\rm exata}$,
exigir erro máximo e média da solução de até $10^{-12}$ e resíduo máximo de
até $10^{-12}\|Q\|_\infty$. Na referência densa, substituir uma equação
pela condição de média nula e verificar também o resíduo de todas as
equações originais, com tolerância absoluta de $10^{-12}$ nesse caso.

## Resultados em 2026-12-08

[RESULTADO EXPERIMENTAL] Os valores da tabela são os máximos por caso
entre as malhas $11\times8$ e $8\times13$ no domínio
$[0,2{,}3)\times[0,1{,}7)$. O caso misto inclui modos em $x$, em $y$ e
nas duas direções, além de uma constante na solução manufaturada.
O ambiente usou Python 3.12.14 e NumPy 2.3.5.

| Caso | Erro máximo | Erro RMS | Resíduo com $Q$ | Média da solução em módulo | Parte imaginária máxima |
| --- | ---: | ---: | ---: | ---: | ---: |
| Variação só em $x$ | 2,22e-16 | 1,56e-16 | 1,60e-14 | 5,55e-17 | 0 |
| Variação só em $y$ | 2,22e-16 | 1,63e-16 | 3,91e-14 | 3,74e-17 | 0 |
| Variação em $x,y$ | 5,55e-16 | 2,16e-16 | 4,62e-14 | 1,32e-17 | 0 |
| Misto | 8,88e-16 | 2,69e-16 | 8,53e-14 | 2,02e-17 | 0 |

[RESULTADO EXPERIMENTAL] Na malha $4\times3$, com RHS compatível de
valores inteiros, a diferença máxima para o sistema denso foi $6{,}66\times10^{-16}$
e o resíduo máximo nas equações originais foi $3{,}55\times10^{-15}$.
No ensaio com média residual na malha $8\times6$, a correção constante
foi $6{,}82\times10^{-13}$. O resíduo com $Q$ original teve esse mesmo
valor, e o estêncil reproduziu $Q$ corrigido com desvio zero na precisão
da execução.

[RESULTADO EXPERIMENTAL] Os 10 testes da FFT2 e os 92 testes da suíte
passaram com avisos tratados como erros. Os testes incluem RHS nulo,
entrada incompatível em três escalas, preservação do RHS e da preparação,
rejeição de parte imaginária significativa, diagnóstico de estouro da
FFT2 e recuperação de uma solução com autovalores subnormais.

[INTERPRETAÇÃO] A referência satisfaz a equação discreta e a condição de
média nula nos casos testados. A formulação corresponde à seção 3.3, a
implementação à 3.4, os casos à 3.6 e as métricas à 3.8. A comparação
completa com o solver híbrido pertence à microetapa 6.12.

## Reprodução

Na raiz do repositório, use `python` ou o executável do ambiente virtual.

```powershell
python -B -W error -m unittest discover -s tests -p test_poisson_fft.py -v
python -B -W error -m unittest discover -s tests
```

O bloco imprime erro máximo, erro RMS, resíduos para os RHS original e
corrigido, média em módulo, parte imaginária máxima e correção constante.
A última linha apresenta a comparação densa.

```powershell
@'
from unittest.mock import patch

import numpy as np

from src.python.grid import create_grid
from src.python.operators import laplacian
from src.python.poisson_fft import prepare_poisson_fft, solve_poisson_fft


def measure(field, rhs, grid, prepared):
    correction = np.fft.fft2(rhs)[0, 0].real / rhs.size
    effective_rhs = rhs - correction
    with patch("src.python.poisson_fft.np.fft.ifft2", wraps=np.fft.ifft2) as inverse:
        phi = solve_poisson_fft(rhs, prepared)
    phi_complex = np.fft.ifft2(*inverse.call_args.args, **inverse.call_args.kwargs)
    difference = phi - (field - np.mean(field))
    result_rhs = laplacian(phi, grid)
    metrics = (
        np.max(np.abs(difference)),
        np.sqrt(np.mean(difference**2)),
        np.max(np.abs(result_rhs - rhs)),
        np.max(np.abs(result_rhs - effective_rhs)),
        abs(np.mean(phi)),
        np.max(np.abs(phi_complex.imag)),
        abs(correction),
    )
    assert metrics[0] <= 1e-12 and metrics[4] <= 1e-12
    assert max(metrics[2:4]) <= 1e-12 * np.max(np.abs(rhs))
    return " ".join(f"{value:.9e}" for value in metrics)


for nx, ny in ((11, 8), (8, 13)):
    grid = create_grid(2.3, 1.7, nx, ny)
    prepared = prepare_poisson_fft(nx, ny, grid["dx"], grid["dy"])
    x, y = grid["p"]
    x_mode = np.sin(2 * np.pi * x[:, None] / grid["lx"])
    y_mode = np.cos(2 * np.pi * y / grid["ly"])
    fields = {
        "x": np.broadcast_to(x_mode, prepared.shape),
        "y": np.broadcast_to(y_mode, prepared.shape),
        "xy": x_mode * y_mode,
        "misto": 2 + x_mode + 0.5 * y_mode + x_mode * y_mode,
    }
    for name, field in fields.items():
        print(f"{nx}x{ny} {name}", measure(field, laplacian(field, grid), grid, prepared))

grid = create_grid(2.0, 1.5, 8, 6)
prepared = prepare_poisson_fft(8, 6, grid["dx"], grid["dy"])
field = (-1.0)**np.arange(8)[:, None] + 0.5 * (-1.0)**np.arange(6)
rhs = laplacian(field, grid)
rhs += 32 * np.finfo(np.float64).eps * np.max(np.abs(rhs))
print("8x6 arredondamento", measure(field, rhs, grid, prepared))

nx, ny, dx, dy = 4, 3, 0.35, 0.7
prepared = prepare_poisson_fft(nx, ny, dx, dy)
ix, iy = np.eye(nx), np.eye(ny)
dxx = (np.roll(ix, 1, axis=0) + np.roll(ix, -1, axis=0) - 2 * ix) / dx**2
dyy = (np.roll(iy, 1, axis=0) + np.roll(iy, -1, axis=0) - 2 * iy) / dy**2
matrix = np.kron(dxx, iy) + np.kron(ix, dyy)
rhs = 2 * np.arange(nx * ny) - (nx * ny - 1)
system = matrix.copy()
constrained_rhs = rhs.copy()
system[0] = 1.0
constrained_rhs[0] = 0.0
reference = np.linalg.solve(system, constrained_rhs)
phi = solve_poisson_fft(rhs.reshape(nx, ny), prepared).ravel()
print(f"4x3 denso diferenca={np.max(np.abs(phi - reference)):.9e}",
      f"residuo={np.max(np.abs(matrix @ phi - rhs)):.9e}")
'@ | python -B -W error -
```
