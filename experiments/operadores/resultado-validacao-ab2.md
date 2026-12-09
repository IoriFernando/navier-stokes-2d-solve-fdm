# Validação do método Adams–Bashforth de segunda ordem

**Microetapa 8.6 · 2026-12-09**

**Seções da monografia** — 2.4, 3.3, 3.6 e 3.8.

## Fundamentação e configuração

[FONTE] Danaila, Joly, Kaber e Postel, *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.3, p. 254, equação (12.9). A parcela explícita convectiva usa Adams–Bashforth de segunda ordem para passo temporal constante. [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] Com $H^n=H(t_n)$ e $\delta t=t_n-t_{n-1}$, a reta que interpola $H^{n-1}$ e $H^n$, avaliada em $t_n+\tau$, é

$$
P(t_n+\tau)=H^n+\frac{\tau}{\delta t}(H^n-H^{n-1}),\qquad
\frac{1}{\delta t}\int_0^{\delta t}P(t_n+\tau)\,d\tau=
\tfrac32 H^n-\tfrac12 H^{n-1}.
$$

Para $H$ linear no tempo e histórico exato, a integral é exata em aritmética exata. Para $H$ suave, o erro local do incremento AB2 é $O(\delta t^3)$. A partida única por Euler tem erro $O(\delta t^2)$ em geral. Neste ensaio, o erro de partida é $\delta t-\sin(\delta t)=O(\delta t^3)$, pois $H'(0)=0$.

[DECISÃO DE IMPLEMENTAÇÃO] A função `adams_bashforth(H_atual, H_anterior=None)` retorna a contribuição em `float64`, separada da multiplicação por $\delta t$. No primeiro avanço, retorna uma cópia de $H^0$, que produz o avanço de Euler quando o chamador a multiplica pelo passo. O histórico fica com o chamador. Os campos atual e anterior devem ter a mesma forma. O cálculo é aplicado independentemente a cada componente da convecção. Escalares são representados por arrays de dimensão zero, como no ensaio da EDO. A expressão é avaliada como $H^n+(H^n/2-H^{n-1}/2)$, o que evita o estouro intermediário da multiplicação por $3/2$ em campos grandes e constantes no tempo.

## Critérios definidos antes da execução

[DECISÃO DE IMPLEMENTAÇÃO] Integrar $q'=\cos t$, $q(0)=0$, em $[0,1]$, com Euler no primeiro passo e AB2 nos demais. Usar $20$, $40$, $80$, $160$ e $320$ passos constantes e comparar com $q(t)=\sin t$. Calcular $E(\delta t)=|q_{\rm num}(1)-\sin(1)|$ e $p=\log_2(E(\delta t)/E(\delta t/2))$. Exigir erros finais finitos e positivos, $p>1{,}9$ em todos os pares e aprovação da suíte. Verificar separadamente a integração de uma função linear no tempo usando o histórico exato disponível.

## Reprodução

**Ambiente** — Windows x64, Python 3.12.10, NumPy 2.3.5 e Matplotlib 3.10.7, backend `Agg`. Na execução foi usado o Python portátil por caminho absoluto. Com o Python disponível no `PATH`, execute na raiz:

```powershell
python -B -X utf8 -W error -m experiments.operadores.valida_ab2
python -B -X utf8 -W error -m unittest discover -s tests -p test_time_integration.py -v
python -B -X utf8 -W error -m unittest discover -s tests
```

O [experimento](valida_ab2.py) imprime as métricas e gera os gráficos usando as mesmas trajetórias. Os [testes](../../tests/test_time_integration.py) verificam a partida sem histórico, campos nulo e constante, a combinação conhecida, a integração de uma função linear com histórico exato, as formas incompatíveis, entradas não finitas, precisão, independência e convergência.

## Resultados

[RESULTADO EXPERIMENTAL] A ordem de cada linha compara o erro com o passo imediatamente anterior.

| Passos | $\delta t$ | $q_{\rm num}(1)$ | Erro absoluto final | Ordem |
| ---: | ---: | ---: | ---: | ---: |
| 20 | $1/20$ | 0,8423301906378 | 8,592058299e−4 | — |
| 40 | $1/40$ | 0,8416879795836 | 2,169947757e−4 | 1,98534347 |
| 80 | $1/80$ | 0,8415255025186 | 5,451771069e−5 | 1,99286342 |
| 160 | $1/160$ | 0,8414846475386 | 1,366273070e−5 | 1,99647913 |
| 320 | $1/320$ | 0,8414744046331 | 3,419825227e−6 | 1,99825135 |

[RESULTADO EXPERIMENTAL] Os **10 testes novos** passaram. A suíte completa aprovou **132 testes**, incluindo os 122 anteriores, com **0 falhas, 0 erros e 0 ignorados**. Os avisos do Python foram tratados como erros. Durante a exportação, `fontTools` registrou mensagens sobre timestamps internos de fontes. Os três PDFs renderizaram em uma página cada, com texto e gráficos vetoriais.

## Evidências gráficas

[DECISÃO DE IMPLEMENTAÇÃO] Os PNGs usam 300 DPI e os PDFs mantêm os traços vetoriais. As pastas `figures/png/` e `figures/pdf/` seguem o padrão das figuras da convecção. A linha de referência de segunda ordem recebe um deslocamento vertical para facilitar a leitura.

### Convergência temporal

![Erro final de Adams–Bashforth nos cinco passos e referência quadrática](figures/png/ab2_convergencia.png)

[PDF vetorial da convergência](figures/pdf/ab2_convergencia.pdf)

[INTERPRETAÇÃO] Em escala log-log, os erros finais se aproximam da inclinação 2. Ao reduzir o passo pela metade, o erro se reduz por um fator próximo de quatro.

### Comparação das soluções

![Trajetória analítica e solução de Euler seguida de AB2, com detalhe em t igual a 1](figures/png/ab2_solucao.png)

[PDF vetorial da solução](figures/pdf/ab2_solucao.pdf)

[INTERPRETAÇÃO] Os pontos numéricos usam $\delta t=1/20$. A escala ampliada do painel direito evidencia a diferença entre $q_{\rm num}(1)$ e $\sin(1)$.

### Evolução do erro absoluto

![Erro absoluto nos cinco refinamentos ao longo do intervalo de integração](figures/png/ab2_erro_temporal.png)

[PDF vetorial do erro temporal](figures/pdf/ab2_erro_temporal.pdf)

[INTERPRETAÇÃO] O erro inicial nulo é indicado abaixo do eixo. Os erros positivos são mostrados em escala logarítmica e diminuem de forma consistente entre as curvas à medida que o passo é refinado.

## Parecer

[INTERPRETAÇÃO] A microetapa **8.6 está aprovada**. A integração linear com histórico exato atingiu o valor analítico em todos os passos do teste. No ensaio com $\cos t$, a menor ordem observada foi 1,98534347, acima de 1,9. A evidência mede a contribuição explícita isolada com forçamento dependente do tempo. A estabilidade e a convergência temporal do solver de Navier–Stokes exigem validação do avanço acoplado.
