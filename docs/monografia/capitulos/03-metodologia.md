# 3 Metodologia

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/02-fundamentacao|2. Fundamentação teórica]] · [[docs/monografia/capitulos/04-resultados|4. Resultados e discussão]]. Descrever somente as escolhas e procedimentos realmente adotados. O [[docs/roteiro-de-desenvolvimento|roteiro de desenvolvimento]] define a ordem das etapas e os critérios de validação.

## 3.1 Problema e domínio computacional

Documentar equações, hipóteses, domínio e grandezas empregadas.

## 3.2 Malha e condições de contorno

Registrar localização das variáveis, índices e condições de contorno implementadas.

## 3.3 Formulação discretizada

Desenvolver a formulação quando operadores e esquemas estiverem definidos. Para o sistema tridiagonal de Thomas, registrar a representação pelas três diagonais, conforme [[docs/monografia/capitulos/02-fundamentacao#2.6 Solução de Helmholtz, Poisson, ADI, FFT e Thomas|a fundamentação]].

## 3.4 Implementação de referência em Python

### Algoritmo de Thomas

O algoritmo de Thomas foi implementado no método estático `Thomas.thomas(a, b, c, d)`, utilizando NumPy (NUMPY DEVELOPERS, 2026). As entradas representam as diagonais inferior, principal e superior e o vetor de termos independentes. Para um sistema com $n$ equações, as diagonais inferior e superior possuem $n-1$ elementos, enquanto a diagonal principal e o vetor independente possuem $n$.

A implementação utiliza ponto flutuante de dupla precisão e verifica a compatibilidade das dimensões. O cálculo compreende a eliminação direta e a substituição regressiva, conforme a [[docs/monografia/capitulos/02-fundamentacao#2.6 Solução de Helmholtz, Poisson, ADI, FFT e Thomas|fundamentação]]. Cópias da diagonal principal e do vetor independente armazenam os coeficientes modificados, preservando as entradas. O procedimento é interrompido quando o valor absoluto de um pivô é inferior a $10^{-12}$.

### Thomas periódico

[DECISÃO DE IMPLEMENTAÇÃO] A rotina `Thomas.cyclic_thomas(a, b, c, d)`, no mesmo módulo Python, recebe quatro vetores unidimensionais de $n\geq3$ elementos em dupla precisão. Os coeficientes de canto são `a[0]` e `c[-1]`. A rotina constrói a diagonal modificada $b_1^*=b_1-a_1$, $b_n^*=b_n-c_n$ e o vetor de correção $\mathbf v=(a_1,0,\ldots,0,c_n)^{\mathsf T}$, conforme a [[docs/monografia/capitulos/02-fundamentacao#Princípio do Thomas periódico|derivação da seção 2.6]].

As duas chamadas à rotina já validada `Thomas.thomas` resolvem $T\boldsymbol\phi^{(1)}=\mathbf d$ e $T\boldsymbol\phi^{(2)}=\mathbf v$, passando apenas as $n-1$ posições internas das subdiagonais e superdiagonais. O fator é $\phi^*=(\phi_1^{(1)}+\phi_n^{(1)})/(1+\phi_1^{(2)}+\phi_n^{(2)})$, e a solução é $\boldsymbol\phi=\boldsymbol\phi^{(1)}-\phi^*\boldsymbol\phi^{(2)}$. No código, `y`, `z` e `fator` representam, respectivamente, $\boldsymbol\phi^{(1)}$, $\boldsymbol\phi^{(2)}$ e $\phi^*$. A rotina rejeita dimensões inválidas; a rotina interna rejeita pivôs menores que $10^{-12}$ em valor absoluto, e a correção periódica rejeita denominador com valor absoluto menor que $10^{-12}$. Essa decomposição não cobre os casos em que a matriz auxiliar não pode ser resolvida pelo Thomas sem pivotamento, mesmo que a matriz cíclica original admita solução.

## 3.5 Implementação em Fortran

Documentar a tradução módulo a módulo somente após a validação da referência Python.

## 3.6 Casos de validação

Para cada caso, registrar solução de referência, entradas, métrica e critério de aceite. No caso do Thomas, o script monta $A$ pelas três diagonais, escolhe uma solução conhecida $x_{\mathrm{ref}}$, calcula $d=A x_{\mathrm{ref}}$, compara com `numpy.linalg.solve` e calcula o resíduo. O caso de quatro incógnitas foi executado com tolerância absoluta de $10^{-12}$ para as três normas; os valores observados constam do [[experiments/tomas/resultado-validacao|registro experimental]]. Testes separados verificam $n=1$, dimensões incompatíveis e pivôs nulos nas posições inicial, intermediária e final.

Para o Thomas periódico, `experiments/tomas/valida_thomas_periodico.py` monta explicitamente os dois elementos dos cantos de uma matriz de quatro incógnitas, define $x_{\mathrm{ref}}=[1,2,3,4]$ e calcula $d=Ax_{\mathrm{ref}}$. O critério, definido antes da execução, exige valores finitos e não superiores a $10^{-12}$ para $\|x-x_{\mathrm{ref}}\|_2$, $\|x-x_{\mathrm{ref}}\|_2/\|x_{\mathrm{ref}}\|_2$, $\|Ax-d\|_2$ e $\|x-x_{\mathrm{NumPy}}\|_2$. Os valores observados estão no [[experiments/tomas/resultado-validacao-periodico|registro experimental da etapa 2]]. Testes separados verificam também o sistema mínimo com cantos diferentes, entradas inválidas, denominador nulo e falha de pivô na matriz auxiliar.

## 3.7 Refinamento de malha

Descrever malhas, passos de tempo e controle das demais variáveis quando os experimentos forem definidos.

## 3.8 Métricas de erro, convergência e desempenho

Explicitar fórmulas, unidades e procedimento de medição antes de apresentar resultados.

## 3.9 Ambiente computacional dos testes

Registrar hardware, sistema, versões, compilador, bibliotecas e opções de compilação usados nas medições.
