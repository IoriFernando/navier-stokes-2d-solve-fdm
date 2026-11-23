# 4 Resultados e discussão

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/03-metodologia|3. Metodologia]] · [[docs/monografia/capitulos/05-conclusao|5. Conclusão]]. Este capítulo usa [[docs/modelos/registro-experimental|registros experimentais]] reproduzíveis. As validações de Thomas, dos operadores espaciais e da equação do calor estão registradas abaixo; os resultados do solver e dos casos físicos dependem das etapas posteriores.

## 4.1 Validação dos algoritmos básicos

Os registros da [[docs/monografia/etapas/01-algoritmo-de-thomas|etapa 1]] e da [[docs/monografia/etapas/02-thomas-periodico|etapa 2]] ligam as implementações e os critérios de validação aos resultados deste capítulo.

[RESULTADO EXPERIMENTAL] Para o sistema tridiagonal de quatro incógnitas descrito no [[experiments/tomas/resultado-validacao|registro experimental]], a norma euclidiana do erro em relação à solução conhecida foi $4{,}440892098500626\times10^{-16}$, a norma do resíduo foi $1{,}7763568394002505\times10^{-15}$ e a diferença para `numpy.linalg.solve` foi zero. As três métricas ficaram abaixo da tolerância absoluta de $10^{-12}$ definida para esse caso.

[RESULTADO EXPERIMENTAL] Cinco testes adicionais passaram para dimensão mínima, dimensões incompatíveis e detecção de pivôs nulos. Esses resultados verificam os casos executados; não estabelecem uma taxa de convergência nem desempenho para outros tamanhos de sistema.

[RESULTADO EXPERIMENTAL] No sistema cíclico de quatro incógnitas do [[experiments/tomas/resultado-validacao-periodico|registro da etapa 2]], o erro absoluto, o erro relativo e o resíduo foram `0.0`; a diferença para `numpy.linalg.solve` foi `6.377745716588144e-16`. As quatro métricas atenderam ao limite de $10^{-12}$. Os seis testes específicos do Thomas periódico e os cinco testes anteriores passaram (`Ran 11 tests`, `OK`). Esses valores dizem respeito aos sistemas executados e não demonstram comportamento geral ou desempenho.

[RESULTADO EXPERIMENTAL] A malha e os operadores espaciais periódicos da etapa 3 foram validados isoladamente nos casos da [[experiments/operadores/resultado-validacao-etapa-3|síntese experimental]]. Os 26 testes da suíte Python passaram com `OK`. As aproximações escalares e escalonadas atenderam aos critérios de erro e ordem definidos antes da implementação; as medidas específicas estão nas seções 4.4 e 4.5.

[RESULTADO EXPERIMENTAL] Para a equação do calor da etapa 4.5, o [[experiments/calor/resultado-validacao-explicito|experimento explícito]] atingiu $\varepsilon_n<10^{-6}$ após 404 passos, em tempo simulado $0{,}1970731707317$. Os 30 testes Python passaram com `OK`. Os erros frente às soluções analíticas ficaram abaixo dos limites definidos antes da execução; as métricas estão na seção 4.4.

## 4.2 Validação do solver de Navier–Stokes

Relacionar cada teste do solver integrado ao critério definido antes da execução.

## 4.3 Resultados de CFD

Apresentar casos físicos com parâmetros, condições iniciais e figuras identificadas.

## 4.4 Análise de erro

[RESULTADO EXPERIMENTAL] Para $f(x,y)=\sin(2\pi x)\sin(2\pi y)$ no domínio unitário, o erro RMS do Laplaciano escalar aplicado ao campo na posição de $p$ diminuiu de $5{,}047382501\times10^{-1}$ em $16\times16$ para $1{,}266718702\times10^{-1}$ em $32\times32$ e $3{,}169850299\times10^{-2}$ em $64\times64$. A norma usada é a raiz da média dos erros quadráticos, e a referência é o Laplaciano analítico avaliado nos mesmos centros. Os demais erros RMS e máximos por operador e posição estão nos [[experiments/operadores/resultado-validacao-escalares|registros escalares]] e [[experiments/operadores/resultado-validacao-escalonados|escalonados]].

[RESULTADO EXPERIMENTAL] No domínio unitário, o maior desvio de $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$ nas malhas testadas foi $9{,}094947018\times10^{-13}$, inferior à tolerância $10^{-10}$. Trata-se de uma verificação da identidade discreta no caso executado, não de um erro em relação à solução de um escoamento.

[RESULTADO EXPERIMENTAL] No caso do calor em $20\times50$ pontos periódicos independentes, o passo 100 apresentou erros $L_2$ normalizado de $3{,}693499927745\times10^{-3}$ e máximo de $7{,}372423298675\times10^{-3}$ contra a solução transiente contínua. Na parada, os erros contra o estado estacionário contínuo foram $3{,}405423988968\times10^{-3}$ e $6{,}797408325241\times10^{-3}$; contra o equilíbrio discreto, $2{,}858946283694\times10^{-5}$ e $5{,}706609612544\times10^{-5}$. A configuração, as referências e os critérios estão no [[experiments/calor/resultado-validacao-explicito|registro experimental]].

[RESULTADO EXPERIMENTAL] No [[experiments/calor/resultado-refinamento|refinamento transiente do calor]], em tempo efetivo próximo de $0{,}05$, os erros $L_2$ normalizados foram $3{,}691192720144\times10^{-3}$, $9{,}197194068265\times10^{-4}$ e $2{,}297310025458\times10^{-4}$ nas malhas $20\times50$, $40\times100$ e $80\times200$. Os erros máximos correspondentes foram $7{,}367817988967\times10^{-3}$, $1{,}838531161638\times10^{-3}$ e $4{,}594053224043\times10^{-4}$.

[RESULTADO EXPERIMENTAL] O gráfico espacial abaixo sobrepõe os contornos numéricos e analíticos do estado estacionário sobre um degradê da solução analítica. O erro estacionário $E_{L_2}$ pela soma ponderada foi $4{,}815996790829\times10^{-3}$; a norma normalizada anterior foi $3{,}405423988968\times10^{-3}$. O erro máximo foi $6{,}797408325241\times10^{-3}$. Os dados, a comparação visual com a Fig. 12.4 e as condições de reprodução estão no [[experiments/calor/resultado-figura-12-4|registro do complemento visual]].

![Isocontornos das soluções estacionárias analítica e numérica da equação do calor](../../../figures/heat_contours.png)

Figura — Isocontornos no domínio periódico $[0,1)\times[0,2)$, com os mesmos níveis para as duas soluções. Fonte: elaboração própria com os dados da etapa 4.

## 4.5 Análise de convergência

[RESULTADO EXPERIMENTAL] Ao reduzir os dois espaçamentos à metade entre as malhas $32\times32$ e $64\times64$, as ordens observadas nas normas RMS e máxima variaram de $1{,}987464$ a $1{,}999479$ entre todos os operadores da etapa 3. Cada erro foi finito e menor que na malha anterior. Os valores atenderam ao critério $p\geq1{,}8$ definido na [[docs/monografia/etapas/03-malha-e-operadores#Critério de aceite definido antes da implementação|nota da etapa]].

[INTERPRETAÇÃO] A ordem próxima de dois sustenta a precisão espacial prevista para o campo suave e periódico testado. Ela não estabelece a ordem global de um solver com avanço temporal nem resultados para outras condições de contorno.

[RESULTADO EXPERIMENTAL] Para o calor da etapa 4.6, as ordens entre $20\times50$ e $40\times100$ foram $2{,}004821376$ em $L_2$ e $2{,}002683793$ em $L_\infty$; entre $40\times100$ e $80\times200$, foram $2{,}001248219$ e $2{,}000714153$. Todas superaram o critério prévio $p\geq1{,}8$. A suíte de 30 testes passou com `OK`.

[INTERPRETAÇÃO] Esse refinamento reduz $\Delta t$ por quatro junto com os espaçamentos, de modo que a ordem observada é a do erro global combinado de Euler explícito e Laplaciano central neste problema. A comparação em cada tempo efetivamente alcançado evita atribuir ao método uma diferença causada apenas pelos instantes discretos.

## 4.6 Estabilidade numérica

[RESULTADO EXPERIMENTAL] Com $c_{\mathrm{fl}}=1$ e $\Delta t=1/2050$, o histórico de $\varepsilon_n$ diminuiu até ficar abaixo de $10^{-6}$ no passo 404. A figura mostra os 404 valores registrados em escala semilogarítmica e a tolerância de parada. Esse comportamento foi observado no caso periódico testado; não constitui uma prova de estabilidade para outras configurações. Os valores e o critério estão no [[experiments/calor/resultado-figura-12-4|registro do complemento visual]].

![Histórico de epsilon por iteração para o esquema explícito da equação do calor](../../../figures/heat_convergence.png)

Figura — Evolução de $\varepsilon_n$ e tolerância $10^{-6}$ no caso da etapa 4. Fonte: elaboração própria com os dados do experimento.

## 4.7 Comparação Python × Fortran

Comparar saídas dos dois programas com a mesma formulação, entrada e critério de erro.

## 4.8 Tempo de execução e memória

Apresentar medições e ambiente computacional junto de suas limitações.

## 4.9 Custo computacional com refinamento de malha

[RESULTADO EXPERIMENTAL] As três malhas do calor usaram 1000, 4000 e 16000 células, e 103, 410 e 1640 passos. O indicador $N_xN_yn$ foi 103000, 1640000 e 26240000 atualizações de célula, conforme o [[experiments/calor/resultado-refinamento|registro experimental]].

[INTERPRETAÇÃO] O trabalho contado aumentou aproximadamente 16 vezes a cada refinamento. Não foram medidos tempo de parede ou memória; não há conclusão sobre desempenho relativo entre Python e Fortran.
