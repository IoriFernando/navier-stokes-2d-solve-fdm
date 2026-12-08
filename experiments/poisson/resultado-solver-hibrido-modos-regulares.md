# Validação do solver híbrido de Poisson para modos regulares

**Microetapa 6.9 — FFT em $x$ e sistemas periódicos em $y$**

[FONTE] Danaila et al., capítulo 12, Algoritmo 12.4 e equações
(12.45)–(12.52), apresentam a transformação do lado direito, os sistemas em
$y$ e a transformação inversa. [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] A FFT ao longo do eixo 0 produz
$\widehat Q_{0,j}=\sum_i Q_{i,j}$. A média global nula impõe apenas
$\sum_j\widehat Q_{0,j}=0$. Um campo constante em $x$ que varia em $y$
pode, portanto, ter média global nula e ainda exigir a solução do primeiro
modo. Nos demais modos, cada linha $\widehat\phi_{m,:}$ é obtida com a
fatoração periódica de $D_{yy,h}+k_mI$ preparada na microetapa 6.8.

[DECISÃO DE IMPLEMENTAÇÃO] `solve_poisson(rhs, prepared)` usa a FFT e a IFFT
de NumPy no eixo 0. A normalização padrão deixa a FFT direta sem fator de
escala e aplica $1/N_x$ na inversa. São resolvidos os modos de $1$ a $N_x-1$
com as fatorações existentes. A saída é convertida para real após verificar
finitude e a magnitude da parte imaginária.
[Normalização da FFT no NumPy](https://numpy.org/doc/stable/reference/routines.fft.html#normalization)

## Critérios

[DECISÃO DE IMPLEMENTAÇÃO] Com $\epsilon=\operatorname{eps}(\mathrm{float64})$,
exigir $\max_j|\widehat Q_{0,j}|\leq64\epsilon N_x\|Q\|_\infty$.
O fator $N_x$ acompanha a escala da soma na FFT direta. A margem de
$64\epsilon$ em relação ao campo físico acomoda o arredondamento no estêncil
e nas transformadas nas malhas ensaiadas. Para a IFFT, exigir
$\|\operatorname{Im}\phi\|_\infty\leq64\epsilon\|\operatorname{Re}\phi\|_\infty$.
A tolerância absoluta é zero em ambos os testes, de modo que reduzir toda
a escala do dado não torna aceitável uma componente física antes rejeitada.
Um primeiro modo acima do limite gera `NotImplementedError` e indica a
microetapa 6.10.

[DECISÃO DE IMPLEMENTAÇÃO] Nos casos manufaturados, usar
$Q=\Delta_h\phi_{\rm exata}$ e comparar em norma máxima com a solução
discreta conhecida, com tolerância de $10^{-12}$ para a solução e sua
média. Exigir resíduo máximo de até $10^{-12}\|Q\|_\infty$. Registrar o
resíduo com $Q$ original e com $Q_{\rm ef}=Q-\widehat Q_{0,:}/N_x$,
que representa em espaço físico a remoção do primeiro modo admitida
nesta microetapa.

## Resultados em 2026-12-08

[RESULTADO EXPERIMENTAL] A malha foi retangular, com $L_x=2{,}3$ e
$L_y=1{,}7$. Foram usados Python 3.12.14 e NumPy 2.3.5. Para o RHS nulo,
todas as métricas foram zero nas duas malhas.

| Malha | Campo | Erro máximo | Erro RMS | Resíduo com $Q$ | Resíduo com $Q_{\rm ef}$ | $\lvert\operatorname{mean}(\phi)\rvert$ | Parte imaginária máxima | Componente física removida |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $15\times8$ | Variação em $x$ | 4,44e-16 | 1,52e-16 | 2,13e-14 | 2,13e-14 | 1,25e-17 | 1,33e-16 | 3,40e-16 |
| $15\times8$ | Variação em $x,y$ | 3,33e-16 | 1,40e-16 | 4,26e-14 | 4,26e-14 | 2,20e-18 | 1,77e-16 | 1,89e-15 |
| $12\times7$ | Variação em $x$ | 4,44e-16 | 2,06e-16 | 1,78e-14 | 1,73e-14 | 1,65e-17 | 5,32e-18 | 3,70e-16 |
| $12\times7$ | Variação em $x,y$ | 4,44e-16 | 1,37e-16 | 3,02e-14 | 3,02e-14 | 4,63e-18 | 1,64e-16 | 1,33e-15 |
| $12\times7$ | Nyquist em $x$ | 3,33e-16 | 1,06e-16 | 4,26e-14 | 4,26e-14 | 1,32e-18 | 1,67e-16 | 0 |
| $12\times7$ | Nyquist com perturbação de arredondamento no modo zero | 2,22e-16 | 1,53e-16 | 1,28e-13 | 2,84e-14 | 7,93e-18 | 1,51e-16 | 9,95e-14 |

[RESULTADO EXPERIMENTAL] Os 14 testes de Poisson e os 81 testes da suíte
passaram com avisos tratados como erros. A suíte confirmou a reutilização
da preparação, a preservação do RHS e o diagnóstico de entradas inválidas
ou de resultados não finitos. Um RHS de média global nula, constante em
$x$ e variável em $y$, foi rejeitado nas escalas $1$ e $10^{-100}$.
Uma quebra artificial da simetria conjugada produziu parte imaginária
significativa e a resolução falhou como previsto.

[INTERPRETAÇÃO] A evidência valida o fluxo híbrido nos modos regulares e
corresponde às seções 3.3, 3.4, 3.6 e 3.8 da metodologia. O sistema reduzido
preparado para $m=0$ será usado na microetapa 6.10. A referência independente
com FFT bidimensional pertence à microetapa 6.11.

## Reprodução

Na raiz do repositório, use `python` ou o executável do ambiente virtual.

```powershell
python -B -W error -m unittest discover -s tests -p test_poisson.py -v
python -B -W error -m unittest discover -s tests
python -B -W error -m experiments.operadores.valida_operadores_escalonados
```

O bloco abaixo imprime, por caso, o erro máximo, o RMS, os resíduos com
$Q$ e $Q_{\rm ef}$, a média em módulo, a parte imaginária máxima e a
componente removida.

```powershell
@'
from unittest.mock import patch

import numpy as np

from src.python.grid import create_grid
from src.python.operators import laplacian
from src.python.poisson import prepare_poisson, solve_poisson


for nx, ny in ((15, 8), (12, 7)):
    grid = create_grid(2.3, 1.7, nx, ny)
    prepared = prepare_poisson(nx, ny, grid["dx"], grid["dy"])
    x, y = grid["p"]
    angle_x = 2 * np.pi * x[:, None] / grid["lx"]
    angle_y = 2 * np.pi * y / grid["ly"]
    fields = {
        "nulo": np.zeros(prepared.shape),
        "x": np.broadcast_to(np.sin(angle_x), prepared.shape),
        "xy": np.sin(angle_x) * np.cos(angle_y) + 0.3 * np.cos(2 * angle_x) * np.sin(angle_y),
    }
    if nx % 2 == 0:
        alternating = (-1.0)**np.arange(nx)[:, None]
        fields["nyquist"] = alternating * np.cos(angle_y)
        fields["arredondamento"] = np.broadcast_to(alternating, prepared.shape)

    for name, field in fields.items():
        exact = field - np.mean(field)
        rhs = laplacian(exact, grid)
        if name == "arredondamento":
            correction = 4 * np.finfo(np.float64).eps * np.max(np.abs(rhs))
            rhs = rhs + correction * np.array([1, -1, 0, 0, 0, 0, 0])
        component = np.fft.fft(rhs, axis=0)[0].real / nx
        effective_rhs = rhs - component
        with patch("src.python.poisson.np.fft.ifft", wraps=np.fft.ifft) as inverse:
            phi = solve_poisson(rhs, prepared)
        phi_complex = np.fft.ifft(*inverse.call_args.args, **inverse.call_args.kwargs)
        difference = phi - exact
        laplacian_phi = laplacian(phi, grid)
        residual = np.max(np.abs(laplacian_phi - rhs))
        effective_residual = np.max(np.abs(laplacian_phi - effective_rhs))
        metrics = (
            np.max(np.abs(difference)),
            np.sqrt(np.mean(difference**2)),
            residual,
            effective_residual,
            abs(np.mean(phi)),
            np.max(np.abs(phi_complex.imag)),
            np.max(np.abs(component)),
        )
        assert metrics[0] <= 1e-12 and metrics[4] <= 1e-12
        assert residual <= 1e-12 * np.max(np.abs(rhs))
        print(f"{nx}x{ny} {name}", *(f"{value:.9e}" for value in metrics))
'@ | python -B -W error -
```
