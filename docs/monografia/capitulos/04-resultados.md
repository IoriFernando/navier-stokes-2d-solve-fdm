# 4 Resultados e discussão

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/03-metodologia|3. Metodologia]] · [[docs/monografia/capitulos/05-conclusao|5. Conclusão]]. Este capítulo será preenchido a partir de [[docs/modelos/registro-experimental|registros experimentais]] reproduzíveis. O resultado da validação isolada do algoritmo de Thomas está registrado abaixo; os demais títulos continuam como roteiro.

## 4.1 Validação dos algoritmos básicos

O [[docs/monografia/etapas/01-algoritmo-de-thomas|registro da etapa 1]] liga a implementação e os critérios de validação aos resultados deste capítulo.

[RESULTADO EXPERIMENTAL] Para o sistema tridiagonal de quatro incógnitas descrito no [[experiments/tomas/resultado-validacao|registro experimental]], a norma euclidiana do erro em relação à solução conhecida foi $4{,}440892098500626\times10^{-16}$, a norma do resíduo foi $1{,}7763568394002505\times10^{-15}$ e a diferença para `numpy.linalg.solve` foi zero. As três métricas ficaram abaixo da tolerância absoluta de $10^{-12}$ definida para esse caso.

[RESULTADO EXPERIMENTAL] Cinco testes adicionais passaram para dimensão mínima, dimensões incompatíveis e detecção de pivôs nulos. Esses resultados verificam os casos executados; não estabelecem uma taxa de convergência nem desempenho para outros tamanhos de sistema.

## 4.2 Validação do solver de Navier–Stokes

Relacionar cada teste do solver integrado ao critério definido antes da execução.

## 4.3 Resultados de CFD

Apresentar casos físicos com parâmetros, condições iniciais e figuras identificadas.

## 4.4 Análise de erro

Informar normas, referência usada e condições de comparação.

## 4.5 Análise de convergência

Relacionar refinamentos, erros observados e ordem estimada, quando houver dados suficientes.

## 4.6 Estabilidade numérica

Discutir comportamentos observados dentro das condições efetivamente testadas.

## 4.7 Comparação Python × Fortran

Comparar saídas dos dois programas com a mesma formulação, entrada e critério de erro.

## 4.8 Tempo de execução e memória

Apresentar medições e ambiente computacional junto de suas limitações.

## 4.9 Custo computacional com refinamento de malha

Relacionar tamanho do problema e custo medido, distinguindo observação de análise assintótica.
