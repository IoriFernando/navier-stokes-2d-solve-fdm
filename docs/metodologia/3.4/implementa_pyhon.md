# Implementação de referência em Python

### Algoritmo de thomas 

O algoritmo de Thomas foi implementado na função thomas(a, b, c, d), utilizando NumPy que é a biblioteca fundamental para computação científica no python (NUMPY DEVELOPERS, 2026). As entradas representam as diagonais inferior, principal e superior e o vetor de termos independentes. Para um sistema com \(n\) equações, as diagonais inferior e superior possuem \(n-1\) elementos, enquanto a diagonal principal e o vetor independente possuem \(n\).

A implementação utiliza ponto flutuante de dupla precisão e verifica a compatibilidade das dimensões. O cálculo compreende a eliminação direta e a substituição regressiva, conforme a formulação apresentada na fundamentação. Cópias da diagonal principal e do vetor independente armazenam os coeficientes modificados, preservando as entradas. O procedimento é interrompido quando o valor absoluto de um pivô é inferior a \(10^{-12}\).

A função retorna o vetor solução e permanece separada da rotina de validação. O procedimento de validação é descrito na seção 3.6, e o código completo é apresentado no Apêndice X.