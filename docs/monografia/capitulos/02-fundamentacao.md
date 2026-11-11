# 2 Fundamentação teórica

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Registre fontes e derivações antes de transformar este roteiro em prosa final. O texto mais longo sobre Thomas está em uma nota da própria monografia.

## 2.1 Computação científica e CFD

Definir o contexto da simulação numérica e delimitar o papel de CFD neste trabalho.

## 2.2 Equações de Navier–Stokes incompressíveis 2D

Apresentar conservação de massa e quantidade de movimento, hipóteses e notação adotadas.

## 2.3 Método das diferenças finitas

Explicar como derivadas são aproximadas por valores da função em pontos de uma malha. O roteiro já levantado para esta seção é: conceito de discretização e malha; expansão de Taylor; diferenças progressiva, regressiva e central; aproximação da segunda derivada; erro de truncamento e ordem de precisão; ligação com Navier–Stokes. Este ainda é um plano de redação, não uma derivação concluída.

## 2.4 Discretização espacial e temporal

Relacionar malha, operadores e avanço temporal quando a formulação estiver definida.

## 2.5 Método de projeção

Explicar a separação entre avanço provisório, solução de Poisson e correção da velocidade quando essa etapa for formulada.

## 2.6 Solução de Helmholtz, Poisson, ADI, FFT e Thomas

### Algoritmo de Thomas: TDMA - Tridiagonal Matrix Algorithm 

#### Matriz tridiagonal;

A discretização numérica das equações diferenciais que governam problemas de transferência de calor e escoamento de fluidos produz sistemas de equações algébricas (MALISKA, 2004). Em uma malha estruturada, quando a equação discretizada em cada ponto relaciona a incógnita apenas aos seus vizinhos imediatos em uma direção coordenada, o sistema pode apresentar estrutura tridiagonal.

Neste trabalho, a aproximação das derivadas de segunda ordem por diferenças finitas centrais estabelece essa relação entre pontos adjacentes. Nas etapas unidimensionais previstas para a fatoração ADI, os sistemas tridiagonais resultantes poderão ser resolvidos pelo algoritmo de Thomas, também chamado TDMA (Tridiagonal Matrix Algorithm) (DANAILA et al., 2007).

Uma matriz tridiagonal possui elementos potencialmente não nulos apenas na diagonal principal e nas diagonais imediatamente inferior e superior. Considere um sistema com $n$ incógnitas, $\phi_1,\phi_2,\ldots,\phi_n$. Para uma linha interna, com $2\leq i\leq n-1$, a equação tem a forma:

$$
a_i\phi_{i-1}+b_i\phi_i+c_i\phi_{i+1}=d_i.
$$

Os coeficientes $a_i$, $b_i$ e $c_i$ pertencem, respectivamente, às diagonais inferior, principal e superior; $\phi_i$ é a incógnita e $d_i$ é o termo do lado direito. Nas linhas extremas, os termos associados a $\phi_0$ e $\phi_{n+1}$ não aparecem. Assim, o sistema pode ser escrito como:


$$
\begin{aligned}
b_1\phi_1+c_1\phi_2 &= d_1,\\
a_2\phi_1+b_2\phi_2+c_2\phi_3 &= d_2,\\
&\vdots\\
a_n\phi_{n-1}+b_n\phi_n &= d_n.
\end{aligned}
$$


Na forma matricial, $A\boldsymbol{\phi}=\mathbf{d}$ corresponde a:

$$
\begin{bmatrix}
b_1 & c_1 & 0 & \cdots & 0\\
a_2 & b_2 & c_2 & \ddots & \vdots\\
0 & a_3 & b_3 & \ddots & 0\\
\vdots & \ddots & \ddots & \ddots & c_{n-1}\\
0 & \cdots & 0 & a_n & b_n
\end{bmatrix}
\begin{bmatrix}
\phi_1\\
\phi_2\\
\phi_3\\
\vdots\\
\phi_n
\end{bmatrix}
=
\begin{bmatrix}
d_1\\
d_2\\
d_3\\
\vdots\\
d_n
\end{bmatrix}.
$$

A relação de cada incógnita com os pontos adjacentes produz as três diagonais da matriz $A$, estrutura explorada pelo algoritmo de Thomas.

#### Princípio do Thomas; 

O algoritmo de Thomas aplica a eliminação de Gauss à estrutura tridiagonal: elimina sucessivamente os coeficientes da diagonal inferior e, em seguida, calcula as incógnitas por substituição regressiva. Como cada equação envolve apenas incógnitas de posições adjacentes, a eliminação conserva somente a diagonal principal e a superior, por meio da normalização sucessiva das linhas (Ford, 2015).

- Eliminação direta; 
Para explicitar a primeira eliminação, considere as duas equações iniciais do sistema. Se $b_1\neq 0$, subtrair da segunda linha a primeira multiplicada por $a_2/b_1$ elimina o termo em $\phi_1$ e resulta em:

$$
\left(b_2-\frac{a_2c_1}{b_1}\right)\phi_2+c_2\phi_3
=d_2-\frac{a_2d_1}{b_1}.
$$

Repetir a operação nas linhas seguintes produz a etapa de eliminação direta. Definindo $b'_1=b_1$ e $d'_1=d_1$, o multiplicador e os coeficientes modificados de cada linha são:

$$
\begin{aligned}
m_i &= \frac{a_i}{b'_{i-1}},\\
b'_i &= b_i-m_ic_{i-1},\\
d'_i &= d_i-m_id'_{i-1},
\qquad i=2,\ldots,n.
\end{aligned}
$$

Substituição regressiva; 
Ao final dessa etapa, o sistema é bidiagonal superior: para $i=1,\ldots,n-1$, cada linha contém apenas $b'_i\phi_i+c_i\phi_{i+1}=d'_i$, enquanto a última contém $b'_n\phi_n=d'_n$. A substituição regressiva começa, portanto, pela última incógnita e prossegue até a primeira:

$$
\phi_n=\frac{d'_n}{b'_n},
\qquad
\phi_i=\frac{d'_i-c_i\phi_{i+1}}{b'_i},
\quad i=n-1,\ldots,1.
$$

As duas varreduras percorrem as $n$ equações uma vez cada, de modo que o número de operações cresce linearmente com a dimensão do sistema (FORD, 2015). 
O cálculo de $m_i$ exige $b'_{i-1}\neq 0$ para $i=2,\ldots,n$, e o cálculo de $\phi_n$ exige $b'_n\neq 0$. Portanto, todos os pivôs modificados devem ser não nulos. A implementação interrompe a solução quando $|b'_i|<\tau$, critério numérico que não equivale a afirmar que a matriz não possui solução.
Uma matriz tridiagonal é estritamente dominante por linhas quando, tomando $a_1=c_n=0$,

$$
|b_i|>|a_i|+|c_i|,\qquad i=1,\ldots,n.
$$

Essa desigualdade garante que o algoritmo de Thomas não encontre pivôs nulos, mas não é necessária para seu funcionamento (FORD, 2015). Essa é uma limitação do algoritmo de Thomas sem pivotamento, e não uma prova de inexistência de solução.

#### Pseudocódigo

Algoritmo X: TDMA - Tridiagonal Matrix Algorithm  

```text
Entrada: a[2..n], b[1..n], c[1..n-1], d[1..n], tolerância τ > 0
Saída: solução φ[1..n]
Verificar n ≥ 1, as dimensões das diagonais e de d, e τ > 0
b'[1] ← b[1]
d'[1] ← d[1]
Para i = 2,...,n:		(eliminação direta)
	Se |b'[i-1]| < τ: interromper por pivô inválido
		m ← a[i] / b'[i-1]
		b'[i] ← b[i] − m * c[i-1]
		d'[i] ← d[i] − m * d'[i-1]
Se |b'[n]| < τ: interromper por pivô inválido
	φ[n] ← d'[n] / b'[n]
Para i = n-1,...,1:		(substituição regressiva)
	φ[i] ← (d'[i] − c[i] * φ[i+1]) / b'[i]
Retornar φ[1..n]
```

[DERIVAÇÃO] A primeira iteração da eliminação usa $b'_{i-1}$ e $d'_{i-1}$ com $i=2$; portanto, precisa de $b'_1=b_1$ e $d'_1=d_1$ já definidos. Inicializar apenas $b'_n$ e $d'_n$ deixa os valores da posição 1 indefinidos para $n>1$. Na implementação Python, que usa índices a partir de zero, essas condições iniciais correspondem a `b_mod[0]` e `d_mod[0]`.

Considerando o comportamento assintótico do pseudocódigo, as inicializações têm custo $O(1)$, enquanto os laços de eliminação direta e substituição regressiva executam $n-1$ iterações cada. Assim, o número total de iterações é $(n-1)+(n-1)=2n-2$.

Como cada iteração realiza um número constante de operações aritméticas, o tempo de execução cresce linearmente com a dimensão do sistema: $O(n)$. Esse comportamento torna o método eficiente para sistemas tridiagonais em comparação com a eliminação de Gauss aplicada a matrizes densas, cujo custo é $O(n^3)$ (FORD, 2015).

![Comparativo](/img/thomas-compatativo.png)

Figura X – Comparação ilustrativa do crescimento assintótico $O(n)$ e $O(n^3)$.

Fonte: Autor (2026)

A implementação do algoritmo de Thomas integra a estratégia incremental de desenvolvimento do solver numérico. Sua validação independente foi registrada para um sistema de quatro incógnitas e para os casos especiais previstos em [[experiments/tomas/resultado-validacao|resultado-validacao.md]]. A extensão para sistemas periódicos será desenvolvida posteriormente e empregada na solução dos sistemas lineares originados pela fatoração ADI das equações de Helmholtz, estabelecendo a ligação entre esse componente e o solver bidimensional de Navier–Stokes.


## 2.7 Estabilidade e condição CFL

Registrar as condições pertinentes ao esquema temporal efetivamente escolhido.

## 2.8 Erro e convergência numérica

Definir métricas e ordem de convergência separadamente dos valores que serão medidos nos experimentos.

## 2.9 Desempenho computacional em Python e Fortran

Apresentar critérios de comparação e limites teóricos; deixar tempos e memória medidos para o Capítulo 4.
