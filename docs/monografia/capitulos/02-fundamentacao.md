# 2 Fundamentação teórica

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/01-introducao|1. Introdução]] · [[docs/monografia/capitulos/03-metodologia|3. Metodologia]]. Registre fontes e derivações antes de transformar este roteiro em prosa final. O texto sobre Thomas está na seção 2.6 abaixo e se relaciona ao [[docs/monografia/etapas/01-algoritmo-de-thomas|registro da etapa 1]].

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


#### Melhorar fim da seção
A implementação do algoritmo de Thomas integra a estratégia incremental de desenvolvimento do solver numérico. Sua validação independente foi registrada para um sistema de quatro incógnitas e para os casos especiais previstos em [[experiments/tomas/resultado-validacao|resultado-validacao.md]]. A extensão para sistemas periódicos será desenvolvida posteriormente e empregada na solução dos sistemas lineares originados pela fatoração ADI das equações de Helmholtz, estabelecendo a ligação entre esse componente e o solver bidimensional de Navier–Stokes.


### Algoritmo de Thomas para sistemas tridiagonais periódicos

#### Matriz tridiagonal periódica
Um sistema tridiagonal cíclico é matriz tridiagonal acrescida de dois coeficientes nos cantos. Essa estrutura pode surgir da discretização por diferenças finitas com condições de contorno periódicas (Press et al, 2007).

Considerando $n\geq 3$ incógnitas $\phi_1,\ldots,\phi_n$ e a equação $a_i\phi_{i-1}+b_i\phi_i+c_i\phi_{i+1}=d_i$. No fechamento periódico, $\phi_0=\phi_n$ e $\phi_{n+1}=\phi_1$. Portanto, a primeira e a última equações tornam-se:

$$
\begin{aligned}
b_1\phi_1+c_1\phi_2+a_1\phi_n &= d_1,\\
c_n\phi_1+a_n\phi_{n-1}+b_n\phi_n &= d_n.
\end{aligned}
$$

Para as linhas internas, $2\leq i\leq n-1$, permanece a relação tridiagonal usual. Assim, $C\boldsymbol{\phi}=\mathbf{d}$ tem a forma

$$
C=\begin{bmatrix}
b_1 & c_1 & 0 & \cdots & 0 & a_1\\
a_2 & b_2 & c_2 & \ddots & & 0\\
0 & a_3 & b_3 & \ddots & \ddots & \vdots\\
\vdots & \ddots & \ddots & \ddots & c_{n-2} & 0\\
0 & & \ddots & a_{n-1} & b_{n-1} & c_{n-1}\\
c_n & 0 & \cdots & 0 & a_n & b_n
\end{bmatrix}.
$$



#### Princípio do Thomas periódico

Para aplicar a resolução de uma matrix tridiagonal periódica é necessário as uma variável auxiliar a fim de retirar os termos que causam a sua periodicidade sendo:

b1* = b1 - a1
bn = bn - cn

Que após essa modificações chamamos a nova matrix de M* e com ela é possivel fazer o cálculo da solução mas é necessário os valores originais da matriz para correção para isso considerenado o sistema do resultado:

Ax = d sendo:

A a matriz tridiagonal periodica 
x matriz de icognitas 
d solução

definiar a matriz de correção como:
A = M* + C Logo:
C = A - M*

Demostração:
A = 
[b1 c1 0 a1]
[a2 b2 c2 0]
[0 a3 b3 c3]
[cn 0 an bn]

M*
[b1-a1 c1 0 0]
[a2 b2 c2 0]
[0 a3 b3 c3]
[0 0 an bn-cn]


sendo C = 

[a1 0 0 a1]
[0 0 0 0]
[0 0 0 0]
[cn 0 0 cn]

que por conversão é descrito como:

C = vw^t

onde:
v = 
[a1]
[0]
[0]
[cn]

w^t = [1 0 0 1]


Logo: A = M* + vw^t

Como o problema inical Ax = d podemos considerar

(M* -vw^t)x = d
 
fazendo a distributiva:

M*x -vw^tx = d 

resolvendo w^t*x obtem:

w^t*x = [1 0 0 1] x [x1]
					[x2]
					[x3]
					[x4]

Que resulta em X* = x1 + x4 definido das definições de perídiocidade o que resulta:

M*x + vX* = d

logo:  M*x = d - + vX*


#### Resolução dos sistemas auxiliares

Dedução dos dois sistemas resolvidos pelo TDMA convencional.



#### Fator de correção e reconstrução da solução

Dedução da expressão de $(phi^*)$ e obtenção da solução original.


#### Pseudocódigo
```text

ThommasPeriodico(a,b,c,d) --> X

n = Tamanho de d

// 1 - Guarda valores períodicos

alpha = a[1]
beta = c[n]

// 2 - Construir os coeficientes modificados

a_mod = copia a[n]
b_mod = copia b[n]
c_mod = copia c[n]

// Remoção da peridiocidade

b_mod[1] = b[1] - alpha
c_mod[n] = c[n] - beta

a_mod[1] = 0
c_mod[n] = 0

// 3 - Contruir o vetor de correção

v[n] = vetor zerado de tamanho n
v[1] = alpha
v[n] = beta

// 4 - Resolver os sistemas auxiliares

x1 = thomas(a_mod,b_mod,c_mod,d)
x2 = thomas(a_mod,b_mod,c_mod,v)

// 5 - Calcular o fator de correção

denominador = 1 + x2[1] + x2[n]

Se denominador == 0
	informar ERRO
Fim se

Se denominador < tolerância
	informar ERRO
fim se

x_star = ( x1[1] + x2[n] ) / denominador

// 6 -  Reconstruir solução original

Faça de i até n
	x[i] = x[i] - x_star * x2[i]
Fim para

retornar X
```




#### Complexidade computacional e condições de validade

#### Custo temporal, armazenamento, pivôs e singularidade.

## 2.7 Estabilidade e condição CFL

Registrar as condições pertinentes ao esquema temporal efetivamente escolhido.

## 2.8 Erro e convergência numérica

Definir métricas e ordem de convergência separadamente dos valores que serão medidos nos experimentos.

## 2.9 Desempenho computacional em Python e Fortran

Apresentar critérios de comparação e limites teóricos; deixar tempos e memória medidos para o Capítulo 4.
