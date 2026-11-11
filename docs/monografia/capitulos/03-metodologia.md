# 3 Metodologia

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Descrever somente as escolhas e procedimentos realmente adotados. O [[docs/roteiro-de-desenvolvimento|roteiro de desenvolvimento]] define a ordem das etapas e os critérios de validação.

## 3.1 Problema e domínio computacional

Documentar equações, hipóteses, domínio e grandezas empregadas.

## 3.2 Malha e condições de contorno

Registrar localização das variáveis, índices e condições de contorno implementadas.

## 3.3 Formulação discretizada

Desenvolver a formulação quando operadores e esquemas estiverem definidos. Para o sistema tridiagonal de Thomas, registrar a representação pelas três diagonais, conforme [[docs/monografia/secoes/algoritmo-de-thomas|a fundamentação]].

## 3.4 Implementação de referência em Python

### Algoritmo de Thomas

O algoritmo de Thomas foi implementado no método estático `Thomas.thomas(a, b, c, d)`, utilizando NumPy (NUMPY DEVELOPERS, 2026). As entradas representam as diagonais inferior, principal e superior e o vetor de termos independentes. Para um sistema com $n$ equações, as diagonais inferior e superior possuem $n-1$ elementos, enquanto a diagonal principal e o vetor independente possuem $n$.

A implementação utiliza ponto flutuante de dupla precisão e verifica a compatibilidade das dimensões. O cálculo compreende a eliminação direta e a substituição regressiva, conforme a [[docs/monografia/secoes/algoritmo-de-thomas|fundamentação]]. Cópias da diagonal principal e do vetor independente armazenam os coeficientes modificados, preservando as entradas. O procedimento é interrompido quando o valor absoluto de um pivô é inferior a $10^{-12}$.

O método retorna o vetor solução e permanece separado da rotina de validação. O procedimento de validação é descrito na seção 3.6. O código está em `src/python/thomas.py`; o [[docs/monografia/etapas/01-algoritmo-de-thomas|registro da etapa]] contém o estado da validação. A referência bibliográfica do NumPy está na [[docs/monografia/referencias|lista de referências]].

## 3.5 Implementação em Fortran

Documentar a tradução módulo a módulo somente após a validação da referência Python.

## 3.6 Casos de validação

Para cada caso, registrar solução de referência, entradas, métrica e critério de aceite. No caso do Thomas, o script monta $A$ pelas três diagonais, escolhe uma solução conhecida $x_{\mathrm{ref}}$, calcula $d=A x_{\mathrm{ref}}$, compara com `numpy.linalg.solve` e calcula o resíduo. O caso de quatro incógnitas foi executado com tolerância absoluta de $10^{-12}$ para as três normas; os valores observados constam do [[experiments/tomas/resultado-validacao|registro experimental]]. Testes separados verificam $n=1$, dimensões incompatíveis e pivôs nulos nas posições inicial, intermediária e final.

## 3.7 Refinamento de malha

Descrever malhas, passos de tempo e controle das demais variáveis quando os experimentos forem definidos.

## 3.8 Métricas de erro, convergência e desempenho

Explicitar fórmulas, unidades e procedimento de medição antes de apresentar resultados.

## 3.9 Ambiente computacional dos testes

Registrar hardware, sistema, versões, compilador, bibliotecas e opções de compilação usados nas medições.
