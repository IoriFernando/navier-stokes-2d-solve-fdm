# Etapa 6 — Poisson periódico

[DECISÃO DE IMPLEMENTAÇÃO] Resolver $\Delta_h\phi=Q$ no domínio retangular
periódico. A implementação de referência usa FFT em $x$ e diferenças finitas em
$y$. A FFT bidimensional fornece uma solução independente para o mesmo
Laplaciano discreto. A preparação de cada método depende apenas da malha.

[DERIVAÇÃO] A compatibilidade exige média global nula em $Q$. No solver
híbrido, o primeiro modo em $x$ pode variar em $y$. A resolução fixa uma
incógnita temporariamente, resolve o sistema reduzido e recobra a normalização
de média nula. Na FFT2, a normalização fixa somente o coeficiente $(0,0)$.
A tolerância de compatibilidade acompanha a escala do RHS.

## Código e evidências

| Microetapa | Evidência |
| --- | --- |
| 6.6 — Auditoria e adaptação do Thomas | [RHS complexo e fatorações reutilizáveis](../../../experiments/tomas/resultado-validacao-rhs-complexo.md) |
| 6.7 — Operadores discretos | [Identidade discreta e balanço periódico](../../../experiments/operadores/resultado-validacao-operadores-poisson.md) |
| 6.8 — Preparação dos coeficientes | [Autovalores e fatorações](../../../experiments/poisson/resultado-preparacao-coeficientes.md) |
| 6.9 — Solver híbrido | [Resolução dos modos regulares](../../../experiments/poisson/resultado-solver-hibrido-modos-regulares.md) |
| 6.10 — Modo singular | [Compatibilidade e normalização da média](../../../experiments/poisson/resultado-modo-singular.md) |
| 6.11 — Referência FFT2 | [Validação independente](../../../experiments/poisson/resultado-solver-fft2.md) |
| 6.12 — Validação e comparação | [Casos comuns, regressões e refinamento](../../../experiments/poisson/resultado-validacao-poisson.md) |

Código de [Poisson híbrido](../../../src/python/poisson.py), [Poisson por
FFT2](../../../src/python/poisson_fft.py) e [experimento de
validação](../../../experiments/poisson/validation.py).

## Relação com a metodologia

- **3.2 e 3.3** — Malha escalonada periódica, Laplaciano discreto,
  compatibilidade e condição de média nula.
- **3.4** — Preparações reutilizáveis em Python, tratamento do sistema
  reduzido e referência independente por FFT2.
- **3.6, 3.7 e 3.8** — Soluções manufaturadas, refinamento do domínio fixo,
  erros em norma máxima e RMS, resíduos e comparação dos métodos.
- **3.9** — Versões das ferramentas registradas no experimento final.
  A seção 3.5 corresponde à migração posterior para Fortran.

## Checkpoint da etapa 6

[RESULTADO EXPERIMENTAL] Nos ensaios com RHS discreto, a diferença máxima
entre os dois métodos foi $1{,}33\times10^{-15}$. No refinamento com RHS
analítico, a diferença máxima foi $1{,}24\times10^{-14}$ e as ordens
observadas ficaram entre $1{,}973$ e $2{,}012$. Os 92 testes da suíte e os
sete experimentos anteriores de regressão passaram.

[INTERPRETAÇÃO] A etapa 6 está validada nos casos registrados. A
[revisão pós-auditoria](../../../experiments/poisson/resultado-revisao-pos-auditoria.md)
inclui regressões para pivôs subnormais, campos reais e uma resolução
com média separada para modos regulares rejeitados pelo denominador
cíclico. Os 100 testes da suíte passaram após a revisão. A próxima etapa
é o método de projeção, que usará o Poisson validado para calcular a
correção a partir da divergência da velocidade provisória.
