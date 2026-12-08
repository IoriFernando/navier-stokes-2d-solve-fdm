# Validação do modo singular de Poisson

**Microetapa 6.10 — Compatibilidade e normalização da solução**

[FONTE] Danaila et al., capítulo 12, equações (12.44)–(12.52) e Algoritmo
12.4, apresentam a resolução híbrida e a singularidade do primeiro sistema
em $x$. [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] O Laplaciano periódico anula constantes. Como a matriz discreta
é simétrica, a soma das equações dá $\sum_{i,j}Q_{i,j}=0$ como condição de
compatibilidade. O modo $m=0$ da FFT em $x$ é o vetor
$\widehat Q_{0,j}=\sum_iQ_{i,j}$. A condição de compatibilidade exige que
a soma desse vetor seja zero. O vetor pode variar em $y$.

[DECISÃO DE IMPLEMENTAÇÃO] Adaptar o tratamento de Danaila et al. para
preservar toda a variação em $y$ no primeiro modo. Remover somente a média
de $\widehat Q_{0,:}$. Fixar temporariamente $z_0=0$ e resolver para
$z_1,\ldots,z_{N_y-1}$ com a fatoração convencional preparada em 6.8.
A equação retirada decorre das demais e da soma nula do RHS. Subtrair a
média de $z$ fixa a solução de média nula. Os modos regulares continuam
sendo resolvidos pelo Thomas periódico. [Implementação](../../src/python/poisson.py)

## Critérios

[DECISÃO DE IMPLEMENTAÇÃO] Antes da FFT, exigir
$|\operatorname{mean}(Q)|\leq64\epsilon\|Q\|_\infty$, com
$\epsilon=\operatorname{eps}(\mathrm{float64})$. A tolerância relativa
$64\epsilon$ acomoda o arredondamento da média e da construção de $Q$ nas
malhas estudadas. A tolerância absoluta aditiva é zero. Para $Q$ não nulo,
avaliar a média do campo dividido por $\|Q\|_\infty$, o que evita estourar
na soma e perder a diferença entre a média e o limite em escalas pequenas.
Um RHS incompatível gera `ValueError` com a média e seu limite. O mesmo
escalonamento é usado para calcular as médias do primeiro modo e da sua
solução.

[DECISÃO DE IMPLEMENTAÇÃO] Para os campos manufaturados de escala unitária,
exigir erro máximo e média da solução de até $10^{-12}$. Medir o resíduo
completo pelo estêncil periódico, incluindo os pontos associados à equação
retirada. Exigir resíduo máximo de até $10^{-12}\|Q\|_\infty$. A correção
constante em espaço físico é
$c=\operatorname{mean}_j(\widehat Q_{0,j})/N_x$. Registrar
$\|\Delta_h\phi-Q\|_\infty$, $\|\Delta_h\phi-(Q-c)\|_\infty$ e $|c|$.
A recuperação real mantém a checagem da parte imaginária da microetapa 6.9.

## Resultados em 2026-12-08

[RESULTADO EXPERIMENTAL] As malhas são retangulares, com $L_x=2{,}3$ e
$L_y=1{,}7$. Foram usados Python 3.12.14 e NumPy 2.3.5.

| Malha | Caso | Erro máximo | Erro RMS | Resíduo com $Q$ | Resíduo com $Q-c$ | Média de $\phi$ em módulo | Parte imaginária máxima | $\lvert c\rvert$ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $6\times5$ | Variação só em $y$ | 2,22e-16 | 1,52e-16 | 2,66e-15 | 2,66e-15 | 7,77e-17 | 0 | 2,11e-16 |
| $5\times3$ | Variação só em $y$ | 3,33e-16 | 2,33e-16 | 3,55e-15 | 3,55e-15 | 3,70e-17 | 0 | 2,56e-16 |
| $15\times8$ | Modos em $x$, em $y$ e mistos, com constante na solução manufaturada | 6,66e-16 | 3,05e-16 | 5,51e-14 | 5,51e-14 | 5,92e-17 | 1,93e-16 | 1,18e-16 |
| $8\times6$ | Modos em $x$ e $y$, com média residual adicionada ao RHS | 4,44e-16 | 3,06e-16 | 5,40e-13 | 1,78e-14 | 0 | 0 | 5,24e-13 |

[RESULTADO EXPERIMENTAL] Os 15 testes de Poisson e os 82 testes da suíte
passaram com avisos tratados como erros. O teste com RHS incompatível
confirmou a rejeição antes da FFT para as escalas $1$, $-10^{-100}$ e o
menor subnormal positivo em precisão dupla. As fatorações regular e
reduzida foram reutilizadas, e o RHS original foi preservado. A regressão
do Thomas periódico preparado reproduziu os resultados anteriores.

[INTERPRETAÇÃO] O solver híbrido recupera a componente que varia apenas em
$y$ e devolve a solução de média nula nos casos testados. A verificação
inclui a consistência da equação retirada, a solução mista e o efeito de
um arredondamento na compatibilidade. A formulação corresponde à seção
3.3 da metodologia, a implementação à 3.4, os casos à 3.6 e as métricas
à 3.8.

## Reprodução

Na raiz do repositório, use `python` ou o executável do ambiente virtual.

```powershell
python -B -W error -m unittest discover -s tests -p test_poisson.py -v
python -B -W error -m unittest discover -s tests
python -B -W error -m experiments.tomas.valida_thomas_periodico_preparado
```

O bloco imprime o erro máximo, o RMS, os resíduos com $Q$ e $Q-c$,
a média em módulo, a parte imaginária máxima e a correção em módulo.

```powershell
@'
from math import fsum
from unittest.mock import patch

import numpy as np

from src.python.grid import create_grid
from src.python.operators import laplacian
from src.python.poisson import prepare_poisson, solve_poisson


for nx, ny, case in ((6, 5, "y"), (5, 3, "y"), (15, 8, "misto"), (8, 6, "arredondamento")):
    grid = create_grid(2.3, 1.7, nx, ny)
    prepared = prepare_poisson(nx, ny, grid["dx"], grid["dy"])
    x, y = grid["p"]
    angle_x = 2 * np.pi * x[:, None] / grid["lx"]
    angle_y = 2 * np.pi * y / grid["ly"]
    if case == "y":
        field = np.broadcast_to(np.sin(angle_y), prepared.shape)
    elif case == "misto":
        field = 2 + np.sin(angle_x) + 0.6 * np.sin(angle_y)
        field = field + 0.3 * np.cos(2 * angle_x) * np.sin(angle_y)
    else:
        field = (-1.0)**np.arange(nx)[:, None] + 0.5 * (-1.0)**np.arange(ny)

    exact = field - np.mean(field)
    rhs = laplacian(exact, grid)
    if case == "arredondamento":
        rhs += 32 * np.finfo(np.float64).eps * np.max(np.abs(rhs))

    dc_row = np.fft.fft(rhs, axis=0)[0].real
    correction = fsum(dc_row) / rhs.size
    effective_rhs = rhs - correction
    with patch("src.python.poisson.np.fft.ifft", wraps=np.fft.ifft) as inverse:
        phi = solve_poisson(rhs, prepared)
    phi_complex = np.fft.ifft(*inverse.call_args.args, **inverse.call_args.kwargs)

    difference = phi - exact
    laplacian_phi = laplacian(phi, grid)
    metrics = (
        np.max(np.abs(difference)),
        np.sqrt(np.mean(difference**2)),
        np.max(np.abs(laplacian_phi - rhs)),
        np.max(np.abs(laplacian_phi - effective_rhs)),
        abs(np.mean(phi)),
        np.max(np.abs(phi_complex.imag)),
        abs(correction),
    )
    assert metrics[0] <= 1e-12 and metrics[4] <= 1e-12
    assert max(metrics[2:4]) <= 1e-12 * np.max(np.abs(rhs))
    print(f"{nx}x{ny} {case}", *(f"{value:.9e}" for value in metrics))
'@ | python -B -W error -
```
