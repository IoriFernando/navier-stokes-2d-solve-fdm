# 1 Introdução

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Próximo capítulo: [[docs/monografia/capitulos/02-fundamentacao|2. Fundamentação teórica]]. Esta nota reúne o roteiro de escrita do capítulo; desenvolva cada seção aqui enquanto o texto for curto.

## 1.1 Contextualização de CFD e Navier–Stokes

Apresentar computação científica, dinâmica dos fluidos computacional e o problema estudado. Vincular afirmações gerais a [[docs/referencias/zz-referencias|fontes conferidas]].

## 1.2 Problema de pesquisa

Formular a pergunta central sobre implementação, validação e comparação Python–Fortran. Conferir se ela pode ser respondida pelos experimentos previstos.

## 1.3 Justificativa

- Relevância científica: mostrar por referências que Navier–Stokes e CFD constituem problemas centrais de modelagem e simulação de fluidos.
- Relevância numérica: destacar que sua solução envolve discretizações, estabilidade, convergência, solução de - sistemas lineares e controle de erro.
- Relevância computacional: enfatizar implementação, estruturas matriciais, custo computacional, memória e tempo de execução.
- Relevância para Engenharia de Computação: mostrar que o trabalho conecta matemática aplicada, programação científica, arquitetura/eficiência computacional e análise experimental de algoritmos.


## 1.4 Objetivo geral

Enunciar o resultado que o trabalho pretende alcançar, de acordo com [[docs/roteiro-de-desenvolvimento|o roteiro de desenvolvimento]].

Desenvolver, validar e analisar uma implementação numérica das equações de Navier–Stokes incompressíveis bidimensionais pelo método das diferenças finitas, utilizando Python como ambiente de prototipação e validação e Fortran como implementação final, com análise do erro, convergência, estabilidade e desempenho computacional.  


## 1.5 Objetivos específicos

Relacionar objetivos verificáveis às etapas de implementação, validação numérica e análise de desempenho.

- 1 - Implementar e validar, em Python, o método numérico adotado para a solução das equações de Navier–Stokes incompressíveis bidimensionais.
- 2 - Migrar a implementação validada para Fortran, preservando a formulação matemática e os procedimentos numéricos adotados.
- 3 - Analisar o erro, a convergência e a estabilidade das soluções numéricas, considerando diferentes refinamentos de malha e passos de tempo.
- 4 - Avaliar o desempenho computacional das implementações em Python e Fortran, considerando tempo de execução, uso de memória e custo computacional em diferentes refinamentos de malha.



## 1.6 Organização do trabalho

Descrever os capítulos conforme o [[docs/monografia/mapa-da-monografia|mapa]] após estabilizar a estrutura final.

### Prévia: 
Esse encontra-se organizado em quatro capítulos. O Capítulo 2 apresenta a fundamentação teórica relacionada à computação científica, às equações de Navier–Stokes incompressíveis, ao método das diferenças finitas e aos conceitos de estabilidade, convergência, erro e desempenho computacional. O Capítulo 3 descreve a metodologia adotada, incluindo a formulação do problema, sua discretização, o desenvolvimento das implementações em Python e Fortran, os procedimentos de validação e as métricas utilizadas nos experimentos. O Capítulo 4 apresenta e discute os resultados obtidos quanto à validação numérica, erro, convergência, estabilidade e desempenho computacional. Por fim, o Capítulo 5 reúne as conclusões, limitações do estudo e possibilidades de trabalhos futuros.
