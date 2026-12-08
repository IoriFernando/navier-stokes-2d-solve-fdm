# Validação dos operadores discretos para Poisson

**Microetapa 6.7 — Operadores discretos**

[FONTE] Danaila et al., capítulo 12, seções 12.4–12.5, descrevem a malha
escalonada periódica. A equação de Poisson e a construção de $Q$ estão nas
equações (12.44) e (12.49). [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DECISÃO DE IMPLEMENTAÇÃO] Reutilizar `pressure_gradient`, `divergence` e
`laplacian` da etapa 3. O gradiente leva o valor dos centros às faces de $u$
e $v$. A divergência usa as diferenças entre essas faces e retorna aos
centros. O eixo 0 representa $x$ e o eixo 1 representa $y$. O teste adicional
compara o divergente com uma referência montada por índices módulo $N_x$ e
$N_y$ e mede a soma global do resultado. [Operadores](../../src/python/operators.py) · [Testes](../../tests/test_operators.py)

[DERIVAÇÃO] A composição de uma diferença regressiva do gradiente com uma
diferença progressiva do divergente produz uma segunda diferença centrada.
A soma das duas direções dá $\operatorname{div}_h(G_xp,G_yp)=\Delta_hp$.
Na soma global do divergente, cada valor de face aparece uma vez com sinal
positivo e uma vez com sinal negativo. As somas em $x$ e em $y$ se cancelam
em aritmética exata. Assim, $Q=\operatorname{div}_h(u^*,v^*)/\delta t$ tem
média nula em aritmética exata para $\delta t>0$ e contorno periódico.
[Formulação discretizada da metodologia](../../docs/monografia/capitulos/3-metodologia/3.3-formulacao-discretizada.md)

## Critérios

[DECISÃO DE IMPLEMENTAÇÃO] Para as duas malhas retangulares, definir
$S=\|u\|_\infty/\Delta x+\|v\|_\infty/\Delta y$ e
$P=\|p\|_\infty(1/\Delta x^2+1/\Delta y^2)$. Usar
$\epsilon=\operatorname{eps}(\text{float64})$. Exigir diferença máxima
para a referência indexada de até $8\epsilon S$, soma global em módulo
de até $32\epsilon N_xN_yS$ e desvio máximo da identidade de até
$32\epsilon P$. As escalas acompanham o tamanho dos termos das diferenças.
O fator $N_xN_y$ considera a acumulação na soma, e as margens em múltiplos de
$\epsilon$ acomodam o arredondamento nas operações dos casos testados.

## Resultados em 2026-12-08

[RESULTADO EXPERIMENTAL] As duas malhas retangulares atenderam aos três
critérios. Foi usado Python 3.12.14 com NumPy 2.3.5.

| Malha | Diferença máxima para a referência | Soma global em módulo | Desvio máximo da identidade |
| --- | ---: | ---: | ---: |
| $13\times9$ | 0 | 3,55e-15 | 1,42e-14 |
| $8\times15$ | 0 | 0 | 7,11e-15 |

[RESULTADO EXPERIMENTAL] Os 10 testes de operadores e os 67 testes da
suíte completa passaram com avisos tratados como erros. Os experimentos
escalares e escalonados da etapa 3 reproduziram as ordens registradas.
No caso escalonado de $64\times64$, o desvio máximo da identidade foi
$9{,}09\times10^{-13}$, abaixo do limite de $10^{-10}$.

[INTERPRETAÇÃO] Os operadores existentes satisfazem a identidade e o balanço
periódico nos casos testados. A escolha de malha e as posições dos campos
correspondem à seção 3.2 da metodologia. A identidade e o balanço são usados
na formulação da seção 3.3. As malhas e as métricas pertencem às seções 3.6
e 3.8.

## Reprodução

Na raiz do repositório, use `python` ou o executável do ambiente virtual.

```powershell
python -B -W error -m unittest discover -s tests -p test_operators.py -v
python -B -W error -m unittest discover -s tests
python -B -W error -m experiments.operadores.valida_operadores_escalares
python -B -W error -m experiments.operadores.valida_operadores_escalonados
```

O bloco abaixo reproduz as métricas e os limites das duas malhas retangulares.

```powershell
@'
import numpy as np

from src.python.grid import create_grid
from src.python.operators import divergence, laplacian, pressure_gradient

eps = np.finfo(np.float64).eps
for lx, ly, nx, ny in ((2.3, 1.7, 13, 9), (1.7, 3.2, 8, 15)):
    grid = create_grid(lx, ly, nx, ny)
    dx, dy = grid["dx"], grid["dy"]
    x_u, y_u = grid["u"]
    x_v, y_v = grid["v"]
    x_p, y_p = grid["p"]
    u = 1.25 + np.sin(2 * np.pi * x_u[:, None] / lx) * np.cos(4 * np.pi * y_u / ly)
    v = -0.75 + 0.5 * np.cos(4 * np.pi * x_v[:, None] / lx) * np.sin(2 * np.pi * y_v / ly)
    p = 0.25 + np.sin(2 * np.pi * x_p[:, None] / lx) * np.cos(4 * np.pi * y_p / ly)

    i_next = (np.arange(nx) + 1) % nx
    j_next = (np.arange(ny) + 1) % ny
    expected = (u[i_next, :] - u) / dx + (v[:, j_next] - v) / dy
    result = divergence(u, v, grid)
    error = np.max(np.abs(result - expected))
    balance = abs(np.sum(result))
    grad_x, grad_y = pressure_gradient(p, grid)
    identity = np.max(np.abs(divergence(grad_x, grad_y, grid) - laplacian(p, grid)))

    scale = np.max(np.abs(u)) / dx + np.max(np.abs(v)) / dy
    error_limit = 8 * eps * scale
    balance_limit = 32 * eps * result.size * scale
    identity_limit = 32 * eps * np.max(np.abs(p)) * (1 / dx**2 + 1 / dy**2)
    assert error <= error_limit
    assert balance <= balance_limit
    assert identity <= identity_limit
    print(f"{nx}x{ny} dx={dx:.9e} dy={dy:.9e}")
    print(f"referencia={error:.9e} limite={error_limit:.9e}")
    print(f"soma={balance:.9e} limite={balance_limit:.9e}")
    print(f"identidade={identity:.9e} limite={identity_limit:.9e}")
'@ | python -B -W error -
```
