# ADI/Helmholtz para o calor periódico

[FONTE] Danaila et al. (2007), capítulo 12, equações (12.81)–(12.82) e Exercício 12.3. A [[docs/monografia/etapas/05-adi-helmholtz|nota da Etapa 5]] apresenta a derivação e os critérios de aceite.

**Ambiente das validações registradas em 2026-12-07:** Python 3.12.10 e NumPy 2.2.6.

```powershell
python -B -m unittest discover -s tests -v
python -B -m experiments.calor.valida_calor_implicit
python -B -m experiments.calor.refina_calor
```

## Sistemas direcionais

[DECISÃO DE IMPLEMENTAÇÃO] Na malha $20\times50$, com $\delta t=2/41$, usar $\beta_x=400/41$ e $\beta_y=625/41$. A referência é construída por deslocamentos periódicos da identidade e aplicada a um vetor que amostra uniformemente $[-1,1]$. O limite é $10^{-12}$ para as três métricas em norma euclidiana.

| Direção | Incógnitas | Erro absoluto | Diferença para NumPy | Resíduo |
| --- | ---: | ---: | ---: | ---: |
| $x$ | 20 | `1.763093610246e-15` | `1.847414532380e-15` | `8.764435557747e-15` |
| $y$ | 50 | `3.716203648311e-15` | `2.030068254363e-15` | `1.640577581525e-14` |

[RESULTADO EXPERIMENTAL] A microetapa 5.3 passou com 38 testes, incluindo todas as colunas dos sistemas de uma malha $4\times3$. Após a revisão, as métricas em $x$ foram $9{,}20888\times10^{-16}$, $8{,}65166\times10^{-16}$ e $8{,}74754\times10^{-15}$, respectivamente.

## Aplicação do ADI

[RESULTADO EXPERIMENTAL] Com $L_x=2$, $L_y=3$, malha $4\times3$, $\delta t=1/2$ e índice $k=i+N_xj$, a referência é o produto $A_y\otimes A_x$. O erro relativo contra a solução conhecida foi $1{,}265639136054\times10^{-16}$, a diferença relativa para NumPy foi $5{,}086951771393\times10^{-16}$ e o resíduo relativo foi $8{,}437345635541\times10^{-17}$. As métricas ficaram abaixo de $10^{-12}$ e os 40 testes passaram.

## Um passo implícito

[RESULTADO EXPERIMENTAL] Na malha $20\times50$ com $\delta t=2/41$ e $f=5\pi^2g$, os campos iniciais $0$ e $g/4$ produziram as amplitudes discretas esperadas abaixo. A condição inicial nula confirmou o lado direito $\delta t f$ e os 45 testes passaram.

| Amplitude inicial | Amplitude esperada | Erro máximo original | Erro máximo após a revisão |
| ---: | ---: | ---: | ---: |
| 0 | `9.926739296533e-01` | `7.771561172376e-16` | `9.992007221626e-16` |
| 1/4 | `9.961982488468e-01` | `8.881784197001e-16` | `8.881784197001e-16` |

## Laço temporal

[RESULTADO EXPERIMENTAL] Com $u^0=0$, $\delta t=2/41$ e tolerância $10^{-6}$, o limite de 1000 passos permitiu a parada por tolerância após cinco passos em $t=0{,}2439024390244$, com $\varepsilon=2{,}772250838657\times10^{-8}$. O limite de um passo devolveu `max_iter` com $\varepsilon=0{,}7019264671649$. Na parada por tolerância, o resíduo estacionário em norma máxima foi $2{,}742136473444\times10^{-8}$. Os 50 testes passaram na microetapa 5.6.

| Referência estacionária | $L_2$ normalizado | $L_\infty$ |
| --- | ---: | ---: |
| Equilíbrio discreto | `2.802971566025e-10` | `5.594882335203e-10` |
| Equilíbrio contínuo | `3.434013171507e-03` | `6.854473861879e-03` |

## Revisão pós-auditoria

[RESULTADO EXPERIMENTAL] Os 61 testes passaram. A preparação rejeitou passo, espaçamento ou difusividade incompatíveis. O avanço e o laço com $\kappa=1/4$ reproduziram a recorrência discreta, e $\kappa=0$ reproduziu o avanço com fonte. O Thomas rejeitou entradas não finitas e resolveu os sistemas bem condicionados testados nas escalas de $10^{-200}$ a $10^{200}$.

[RESULTADO EXPERIMENTAL] Com alvo de resíduo $10^{-5}$ e a tolerância de incremento original, o Exercício 12.3 continuou parando em cinco passos. A última norma registrada foi $2{,}772250843178\times10^{-8}$ e o resíduo foi $2{,}742163474068\times10^{-8}$. O histórico contém cinco valores. Para $\delta t=10^{-9}$, o critério complementar impediu a parada por tolerância enquanto o resíduo ainda excedia 49.

## Refinamento e propriedades numéricas

| Ensaio | Configuração | Resultado |
| --- | --- | --- |
| Ordem temporal | $20\times50$, $T=0{,}05$ e 10, 20, 40 e 80 passos, referência semidiscreta | Ordens $2{,}00270$, $2{,}00067$ e $2{,}00017$. Erro máximo de $5{,}51932\times10^{-4}$ a $8{,}60279\times10^{-6}$. |
| Ordem espacial | Equilíbrio em $20\times50$, $40\times100$ e $80\times200$, resíduo-alvo de $10^{-9}$ | Ordens $2{,}00182$ e $2{,}00046$. Erro máximo contra o contínuo de $6{,}85447\times10^{-3}$ a $4{,}27728\times10^{-4}$. |
| Diferença entre operadores | Produto direcional versus Helmholtz completo, $\delta t$ de $0{,}002$ a $0{,}00025$ | Ordem $2{,}00000$ nas três reduções. |
| Diferença entre avanços | ADI versus Crank–Nicolson sem fatoração para o modo | Ordens $2{,}93140$, $2{,}96518$ e $2{,}98246$. |
| Estabilidade modal | Três modos e $\delta t\in\{2/41,1,10\}$ | Erro máximo de $3{,}09197\times10^{-13}$ contra a amplificação teórica. |
| Conservação da média | Média inicial $0{,}375$, fonte de média nula e 25 avanços por método | Desvio máximo de $5{,}55112\times10^{-17}$ em Euler e no ADI. |

Os tempos até o equilíbrio e das varreduras isoladas estão no [[experiments/calor/resultado-desempenho-calor|registro de desempenho]].
