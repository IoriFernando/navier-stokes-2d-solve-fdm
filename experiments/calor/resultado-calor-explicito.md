# Euler explícito para o calor periódico

[FONTE] Exercício 12.2 e Figura 12.4 de Danaila et al. (2007, capítulo 12, seção 12.8.2, pp. 271–274). A derivação e os critérios estão na [[docs/monografia/etapas/04-equacao-do-calor|nota da Etapa 4]].

**Reprodução na raiz do repositório**

```powershell
python -B -m experiments.calor.valida_calor_explicit
python -B -m experiments.calor.refina_calor
python -B -m experiments.calor.visualiza_calor_explicit
```

## Solução de referência

[DECISÃO DE IMPLEMENTAÇÃO] Usar o domínio periódico $[0,1)\times[0,2)$, malha $20\times50$, posições $(x_i^c,y_j^m)$, $u^0=0$ e $f=5\pi^2g$ com $g=\sin(2\pi x)\cos(\pi y)$. Euler usa $c_{\mathrm{fl}}=1$ e $\delta t=1/2050$. A validação compara o passo 100 com $(1-e^{-5\pi^2t})g$ e encerra ao obter $\varepsilon_n<10^{-6}$ ou atingir 1000 passos. Os limites contra as referências contínuas são $L_2$ normalizado de $0{,}005$, $L_\infty$ de $0{,}01$ e módulo da média final de $10^{-12}$.

[RESULTADO EXPERIMENTAL] Em 2026-11-19, com Python 3.10.11 e NumPy 2.2.6, os 30 testes passaram. A parada ocorreu no passo 404, com tempo simulado $0{,}1970731707317$, $\varepsilon=9{,}903155100330\times10^{-7}$ e média final de $-5{,}773159728051\times10^{-18}$.

| Referência | $L_2$ normalizado | $L_\infty$ |
| --- | ---: | ---: |
| Solução transiente contínua no passo 100 | `3.693499927745e-03` | `7.372423298675e-03` |
| Equilíbrio contínuo no passo 404 | `3.405423988968e-03` | `6.797408325241e-03` |
| Equilíbrio discreto no passo 404 | `2.858946283694e-05` | `5.706609612544e-05` |

## Refinamento

[DECISÃO DE IMPLEMENTAÇÃO] Repetir o caso em três malhas, com $c_{\mathrm{fl}}=1$, até o primeiro instante $t_n\geq0{,}05$. Calcular os erros contra a solução contínua no tempo efetivamente alcançado. Como $\delta t\propto h^2$, a ordem observada combina os erros espacial e temporal.

[RESULTADO EXPERIMENTAL] No mesmo ambiente, em 2026-11-19, foram obtidos os valores abaixo. Todos os pares de ordens satisfizeram $p\geq1{,}8$. O maior erro contra a amplitude discreta foi $3{,}330669073875\times10^{-15}$, abaixo de $10^{-10}$.

| Malha | Passos | $\delta t$ | $t_n$ | $L_2$ normalizado | $L_\infty$ | $p_{L_2}$ / $p_{L_\infty}$ | Atualizações de célula |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| $20\times50$ | 103 | `4.878048780488e-04` | `5.024390243902e-02` | `3.691192720144e-03` | `7.367817988967e-03` | — | 103000 |
| $40\times100$ | 410 | `1.219512195122e-04` | `5.000000000000e-02` | `9.197194068265e-04` | `1.838531161638e-03` | 2,004821376 / 2,002683793 | 1640000 |
| $80\times200$ | 1640 | `3.048780487805e-05` | `5.000000000000e-02` | `2.297310025458e-04` | `4.594053224043e-04` | 2,001248219 / 2,000714153 | 26240000 |

## Figuras

[DECISÃO DE IMPLEMENTAÇÃO] O script de visualização usa os campos e o histórico do mesmo laço. Os isocontornos usam nove níveis comuns de $-0{,}8$ a $0{,}8$, com o campo analítico ao fundo em 21 faixas. Os extremos periódicos são acrescentados para exibir o domínio completo. A curva de convergência usa eixo vertical logarítmico e marca a tolerância $10^{-6}$.

[RESULTADO EXPERIMENTAL] As execuções de 2026-11-19 e 2026-11-23 usaram Python 3.12.8, NumPy 2.4.4 e Matplotlib 3.10.8. A suíte passou com 31 testes. O histórico contém 404 valores, de $1{,}702161999912\times10^{-2}$ a $9{,}903155100330\times10^{-7}$. O erro estacionário ponderado pela área foi $E_{L_2}=4{,}815996790829\times10^{-3}$.

[RESULTADO EXPERIMENTAL] Os PNGs de 2026-11-23 foram inspecionados a aproximadamente 300 dpi. Os [[figures/heat_contours.png|isocontornos]] têm $1950\times2400$ pixels, e a [[figures/heat_convergence.png|convergência]] tem $2400\times1500$ pixels. No registro de 2026-11-19, os nomes tinham prefixo `figure_12_4_` e a imagem espacial media $2400\times2400$ pixels.

[DECISÃO DE IMPLEMENTAÇÃO] Em 2026-12-14, o script passou de `scripts/` para `experiments/calor/visualiza_calor_explicit.py`. As figuras passaram a ser geradas na largura de impressão, como frações da largura útil de 16 cm da monografia: $0{,}50$ para os isocontornos e $0{,}80$ para a convergência. O `\includegraphics` usa as mesmas frações, sem redução das fontes de 9 e 10 pt. O título interno da convergência foi retirado, pois a legenda da figura já o informa.

[RESULTADO EXPERIMENTAL] A regeneração de 2026-12-14, com Python 3.12.0, NumPy 2.5.5 e Matplotlib 3.11.2, manteve 404 iterações, $E_{L_2}=4{,}815996790829\times10^{-3}$, $L_2$ normalizado $3{,}405423988968\times10^{-3}$ e $L_\infty=6{,}797408325241\times10^{-3}$. O $\varepsilon$ final foi $9{,}903155100339\times10^{-7}$, diferente do registro anterior só na 13.ª casa significativa. Os PNGs têm $944\times1096$ e $1511\times907$ pixels a 300 dpi.
