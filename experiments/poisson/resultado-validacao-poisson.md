# Validação e comparação dos solvers de Poisson periódico

**Microetapa 6.12 — Encerramento da etapa 6 em Python**

A [revisão pós-auditoria](resultado-revisao-pos-auditoria.md) registra a
reexecução dos experimentos após as correções de faixa numérica,
incluindo o caso adicional de malha alongada.

[FONTE] Danaila et al., *An Introduction to Scientific Computing*,
capítulo 12, equações (12.44)–(12.52), fundamentam o Poisson discreto
periódico e a resolução híbrida. LeVeque, *Finite Difference Methods for
Ordinary and Partial Differential Equations*, capítulos 1 e 3, apresenta
as diferenças finitas e sua aplicação às equações elípticas.
[Danaila et al., capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12) · [LeVeque, índice do livro](https://faculty.washington.edu/rjl/fdmbook/)

[DERIVAÇÃO] O problema discreto $\Delta_h\phi=Q$ tem solução de média
nula para um RHS compatível. A solução manufaturada com
$Q=\Delta_h\phi_{\mathrm{exata}}$ permite medir o erro da resolução
algébrica. Com $Q=\Delta\phi_{\mathrm{exata}}$, o refinamento mede o
efeito do erro de truncamento do estêncil. Para campos suaves, Taylor
dá $D_{xx,h}\phi=\partial_{xx}\phi+\Delta x^2\partial_{xxxx}\phi/12
+O(\Delta x^4)$ e uma expressão análoga em $y$.

## Configuração e critérios

[DECISÃO DE IMPLEMENTAÇÃO] Executar os dois solvers com os mesmos RHS em
$[0,2{,}3)\times[0,1{,}7)$. Nas malhas $11\times8$ e $8\times13$,
usar RHS nulo, variação só em $x$, variação só em $y$, produto de modos,
combinação com constante aditiva, combinação com média residual e
$Q=1$ incompatível. Para a combinação, usar
$\phi_{\mathrm{exata}}=2+\sin(ax)+0{,}5\sin(by)+\sin(ax)\cos(by)$,
com $a=2\pi/L_x$ e $b=2\pi/L_y$. Subtrair a média da solução de
referência antes da comparação. No caso de arredondamento, acrescentar
ao RHS um viés constante de $32\epsilon\|Q\|_\infty$.

[DECISÃO DE IMPLEMENTAÇÃO] Exigir erro máximo **discreto**, módulo da
média da solução e diferença máxima entre solvers de até $10^{-12}$.
Exigir resíduo máximo de até $10^{-12}\|Q\|_\infty$ para o RHS original
e para o corrigido, com limite absoluto de $10^{-12}$ para o RHS nulo.
O resíduo relativo divide o resíduo corrigido por $\|Q\|_\infty$ quando
a escala é positiva. Exigir parte imaginária máxima de até
$64\epsilon\|\operatorname{Re}\phi\|_\infty$, rejeição de $Q=1$ e
preservação dos dados e das fatorações ao resolver vários RHS.
A validação intercepta as transformadas no experimento para medir
a parte imaginária da inversa e a correção constante $c$ no RHS.
No híbrido $c=\sum_j\widehat Q_{0,j}/(N_xN_y)$ e na FFT2
$c=\widehat Q_{0,0}/(N_xN_y)$.

[DECISÃO DE IMPLEMENTAÇÃO] Para o refinamento, retirar a constante
aditiva da mesma função manufaturada e aplicar o Laplaciano analítico
a cada termo. Usar $16\times12$, $32\times24$ e $64\times48$, reduzindo
ambos os espaçamentos à metade a cada nível. Calcular
$p=\log_2(E_h/E_{h/2})$ em norma máxima e RMS e exigir
$1{,}9\leq p\leq2{,}1$ nos dois pares de malhas e nos dois solvers.

## Resultados em 2026-12-08

[RESULTADO EXPERIMENTAL] A validação foi executada com Python 3.12.14 e
NumPy 2.3.5. A tabela registra o maior valor de cada métrica entre as duas
malhas retangulares discretas. $R_\mathrm{ef}$ usa o RHS efetivamente
resolvido $Q-c$. $D_\infty$ é a diferença máxima entre os solvers.

| Caso | Híbrido erro máximo | Híbrido RMS | Híbrido $R_\mathrm{ef}$ | FFT2 erro máximo | FFT2 RMS | FFT2 $R_\mathrm{ef}$ | $D_\infty$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| RHS nulo | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Variação só em $x$ | 6,66e-16 | 2,73e-16 | 2,75e-14 | 2,22e-16 | 1,56e-16 | 1,51e-14 | 5,55e-16 |
| Variação só em $y$ | 2,22e-16 | 9,52e-17 | 1,95e-14 | 3,33e-16 | 1,98e-16 | 2,93e-14 | 3,33e-16 |
| Variação em $x,y$ | 8,88e-16 | 3,56e-16 | 3,02e-14 | 4,44e-16 | 1,60e-16 | 2,84e-14 | 8,88e-16 |
| Combinação de modos | 1,33e-15 | 5,49e-16 | 3,91e-14 | 8,88e-16 | 3,42e-16 | 5,68e-14 | 1,33e-15 |
| Média de arredondamento | 1,33e-15 | 5,41e-16 | 4,62e-14 | 8,88e-16 | 3,26e-16 | 6,75e-14 | 1,33e-15 |

[RESULTADO EXPERIMENTAL] Os dois solvers rejeitaram $Q=1$ em ambas as
malhas. A preparação de cada método foi reaproveitada nos seis RHS
compatíveis de cada malha. As verificações impediram novas fatorações
ou recálculo de autovalores durante essas resoluções e confirmaram a
preservação dos dados. Nos casos discretos, o maior módulo da média da
solução foi $8{,}07\times10^{-17}$ e todas as partes imaginárias
medidas foram zero na precisão da execução.

| Malha | Solver | Correção $\lvert c\rvert$ | Resíduo com $Q$ | Resíduo com $Q-c$ |
| --- | --- | ---: | ---: | ---: |
| 11×8 | Híbrido | 1,99e-13 | 2,24e-13 | 4,62e-14 |
| 11×8 | FFT2 | 2,00e-13 | 2,38e-13 | 6,75e-14 |
| 8×13 | Híbrido | 1,89e-13 | 2,31e-13 | 4,26e-14 |
| 8×13 | FFT2 | 1,88e-13 | 2,42e-13 | 5,33e-14 |

[RESULTADO EXPERIMENTAL] No refinamento com RHS analítico, o resíduo
relativo máximo da tabela é o maior entre os dois solvers em cada malha.

| Malha | Híbrido erro máximo | Híbrido RMS | FFT2 erro máximo | FFT2 RMS | Resíduo relativo máximo | $D_\infty$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16×12 | 3,44e-2 | 1,57e-2 | 3,44e-2 | 1,57e-2 | 3,78e-15 | 1,33e-15 |
| 32×24 | 8,77e-3 | 3,89e-3 | 8,77e-3 | 3,89e-3 | 1,28e-14 | 1,33e-15 |
| 64×48 | 2,20e-3 | 9,71e-4 | 2,20e-3 | 9,71e-4 | 6,81e-14 | 1,24e-14 |

| Par de malhas | Ordem em norma máxima, ambos os solvers | Ordem em RMS, ambos os solvers |
| --- | ---: | ---: |
| 16×12 → 32×24 | 1,973134194 | 2,011577635 |
| 32×24 → 64×48 | 1,993387666 | 2,002884481 |

[RESULTADO EXPERIMENTAL] A parte imaginária máxima no refinamento foi
$3{,}98\times10^{-16}$. Os 92 testes da suíte e os sete experimentos
anteriores de regressão passaram com avisos tratados como erros.

[INTERPRETAÇÃO] A concordância entre os solvers e os resíduos confirmam
a resolução do mesmo sistema discreto nos casos testados. As ordens
medidas com RHS analítico são compatíveis com a segunda ordem espacial
das diferenças centrais no domínio e nas malhas ensaiadas. A avaliação
é estacionária e periódica. O [checkpoint da etapa](../../docs/monografia/etapas/06-poisson-periodico.md)
relaciona os resultados à metodologia e registra a limitação do Thomas
periódico para uma malha muito alongada.

## Reprodução

Na raiz do repositório, use `python` ou o executável do ambiente virtual.
O experimento imprime as métricas de cada combinação de caso, malha e
solver. Uma violação dos critérios interrompe o comando com erro.

```powershell
python -B -X utf8 -W error -m experiments.poisson.validation
python -B -W error -m unittest discover -s tests
python -B -W error -m experiments.tomas.valida_thomas
python -B -W error -m experiments.tomas.valida_thomas_periodico
python -B -W error -m experiments.tomas.valida_thomas_periodico_preparado
python -B -W error -m experiments.operadores.valida_operadores_escalares
python -B -W error -m experiments.operadores.valida_operadores_escalonados
python -B -W error -m experiments.calor.valida_calor_explicit
python -B -W error -m experiments.calor.valida_calor_implicit
```
