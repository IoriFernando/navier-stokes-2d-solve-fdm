# 4 Resultados e discussão

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/03-metodologia|3. Metodologia]] · [[docs/monografia/capitulos/05-conclusao|5. Conclusão]]. Este capítulo usa [[docs/modelos/registro-experimental|registros experimentais]] reproduzíveis. As validações isoladas de Thomas e dos operadores espaciais estão registradas abaixo; os resultados do solver e dos casos físicos ainda dependem das etapas posteriores.

## 4.1 Validação dos algoritmos básicos

Os registros da [[docs/monografia/etapas/01-algoritmo-de-thomas|etapa 1]] e da [[docs/monografia/etapas/02-thomas-periodico|etapa 2]] ligam as implementações e os critérios de validação aos resultados deste capítulo.

[RESULTADO EXPERIMENTAL] Para o sistema tridiagonal de quatro incógnitas descrito no [[experiments/tomas/resultado-validacao|registro experimental]], a norma euclidiana do erro em relação à solução conhecida foi $4{,}440892098500626\times10^{-16}$, a norma do resíduo foi $1{,}7763568394002505\times10^{-15}$ e a diferença para `numpy.linalg.solve` foi zero. As três métricas ficaram abaixo da tolerância absoluta de $10^{-12}$ definida para esse caso.

[RESULTADO EXPERIMENTAL] Cinco testes adicionais passaram para dimensão mínima, dimensões incompatíveis e detecção de pivôs nulos. Esses resultados verificam os casos executados; não estabelecem uma taxa de convergência nem desempenho para outros tamanhos de sistema.

[RESULTADO EXPERIMENTAL] No sistema cíclico de quatro incógnitas do [[experiments/tomas/resultado-validacao-periodico|registro da etapa 2]], o erro absoluto, o erro relativo e o resíduo foram `0.0`; a diferença para `numpy.linalg.solve` foi `6.377745716588144e-16`. As quatro métricas atenderam ao limite de $10^{-12}$. Os seis testes específicos do Thomas periódico e os cinco testes anteriores passaram (`Ran 11 tests`, `OK`). Esses valores dizem respeito aos sistemas executados e não demonstram comportamento geral ou desempenho.

[RESULTADO EXPERIMENTAL] A malha e os operadores espaciais periódicos da etapa 3 foram validados isoladamente nos casos da [[experiments/operadores/resultado-validacao-etapa-3|síntese experimental]]. Os 26 testes da suíte Python passaram com `OK`. As aproximações escalares e escalonadas atenderam aos critérios de erro e ordem definidos antes da implementação; as medidas específicas estão nas seções 4.4 e 4.5.

## 4.2 Validação do solver de Navier–Stokes

Relacionar cada teste do solver integrado ao critério definido antes da execução.

## 4.3 Resultados de CFD

Apresentar casos físicos com parâmetros, condições iniciais e figuras identificadas.

## 4.4 Análise de erro

[RESULTADO EXPERIMENTAL] Para $f(x,y)=\sin(2\pi x)\sin(2\pi y)$ no domínio unitário, o erro RMS do Laplaciano escalar aplicado ao campo na posição de $p$ diminuiu de $5{,}047382501\times10^{-1}$ em $16\times16$ para $1{,}266718702\times10^{-1}$ em $32\times32$ e $3{,}169850299\times10^{-2}$ em $64\times64$. A norma usada é a raiz da média dos erros quadráticos, e a referência é o Laplaciano analítico avaliado nos mesmos centros. Os demais erros RMS e máximos por operador e posição estão nos [[experiments/operadores/resultado-validacao-escalares|registros escalares]] e [[experiments/operadores/resultado-validacao-escalonados|escalonados]].

[RESULTADO EXPERIMENTAL] No domínio unitário, o maior desvio de $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$ nas malhas testadas foi $9{,}094947018\times10^{-13}$, inferior à tolerância $10^{-10}$. Trata-se de uma verificação da identidade discreta no caso executado, não de um erro em relação à solução de um escoamento.

## 4.5 Análise de convergência

[RESULTADO EXPERIMENTAL] Ao reduzir os dois espaçamentos à metade entre as malhas $32\times32$ e $64\times64$, as ordens observadas nas normas RMS e máxima variaram de $1{,}987464$ a $1{,}999479$ entre todos os operadores da etapa 3. Cada erro foi finito e menor que na malha anterior. Os valores atenderam ao critério $p\geq1{,}8$ definido na [[docs/monografia/etapas/03-malha-e-operadores#Critério de aceite definido antes da implementação|nota da etapa]].

[INTERPRETAÇÃO] A ordem próxima de dois sustenta a precisão espacial prevista para o campo suave e periódico testado. Ela não estabelece a ordem global de um solver com avanço temporal nem resultados para outras condições de contorno.

## 4.6 Estabilidade numérica

Discutir comportamentos observados dentro das condições efetivamente testadas.

## 4.7 Comparação Python × Fortran

Comparar saídas dos dois programas com a mesma formulação, entrada e critério de erro.

## 4.8 Tempo de execução e memória

Apresentar medições e ambiente computacional junto de suas limitações.

## 4.9 Custo computacional com refinamento de malha

Relacionar tamanho do problema e custo medido, distinguindo observação de análise assintótica.
