# 2 Fundamentação teórica

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/01-introducao|1. Introdução]] · [[docs/monografia/capitulos/03-metodologia|3. Metodologia]]. Registre fontes e derivações antes de transformar este roteiro em prosa final. Os textos sobre Thomas estão na seção 2.6 abaixo e se relacionam aos registros da [[docs/monografia/etapas/01-algoritmo-de-thomas|etapa 1]] e da [[docs/monografia/etapas/02-thomas-periodico|etapa 2]].

## 2.1 Computação científica e CFD

Definir o contexto da simulação numérica e delimitar o papel de CFD neste trabalho.

## 2.2 Equações de Navier–Stokes incompressíveis 2D

Apresentar conservação de massa e quantidade de movimento, hipóteses e notação adotadas.

## 2.3 Método das diferenças finitas

[FONTE] LeVeque (2007, capítulo 1, seções 1.1–1.3, pp. 5–9) apresenta as aproximações por diferenças finitas e analisa seus erros de truncamento por expansão de Taylor. Danaila et al. (2007, capítulo 12, seção 12.5, pp. 256–257) aplicam diferenças centrais e índices periódicos à malha do problema bidimensional. Nesta etapa, uma malha uniforme fornece os valores de um campo nos pontos vizinhos usados para aproximar suas derivadas espaciais.

[DERIVAÇÃO] Considere uma seção unidimensional $f(x)$ de um campo periódico, com derivadas contínuas e limitadas até a sexta ordem, e espaçamento $\Delta x>0$. A hipótese de periodicidade permite estender $f$ suavemente além dos extremos do intervalo. Em torno de $x$, as expansões são

$$
\begin{aligned}
f(x+\Delta x)&=f(x)+\Delta x f'(x)+\frac{\Delta x^2}{2}f''(x)
+\frac{\Delta x^3}{6}f^{(3)}(x)+\frac{\Delta x^4}{24}f^{(4)}(x)
+\frac{\Delta x^5}{120}f^{(5)}(x)+O(\Delta x^6),\\
f(x-\Delta x)&=f(x)-\Delta x f'(x)+\frac{\Delta x^2}{2}f''(x)
-\frac{\Delta x^3}{6}f^{(3)}(x)+\frac{\Delta x^4}{24}f^{(4)}(x)
-\frac{\Delta x^5}{120}f^{(5)}(x)+O(\Delta x^6).
\end{aligned}
$$

[DERIVAÇÃO] Subtrair $f(x)$ da expansão em $x+\Delta x$ e dividir por $\Delta x$ produz a diferença progressiva. Fazer o mesmo com $f(x)-f(x-\Delta x)$ produz a regressiva:

$$
\begin{aligned}
D_x^+f(x)&=\frac{f(x+\Delta x)-f(x)}{\Delta x}
=f'(x)+\frac{\Delta x}{2}f''(x)+O(\Delta x^2),\\
D_x^-f(x)&=\frac{f(x)-f(x-\Delta x)}{\Delta x}
=f'(x)-\frac{\Delta x}{2}f''(x)+O(\Delta x^2).
\end{aligned}
$$

[DERIVAÇÃO] $D_x^+f$ e $D_x^-f$ são, respectivamente, as diferenças progressiva e regressiva que aproximam a **primeira derivada** $f'$. As duas aproximações têm erro de truncamento de primeira ordem em geral. A ordem da derivada indica qual grandeza é calculada; a ordem do erro indica a rapidez com que a aproximação melhora quando $\Delta x$ diminui. Subtrair as expansões em $x+\Delta x$ e $x-\Delta x$ cancela os termos pares e fornece a diferença central:

$$
D_x^0f(x)=\frac{f(x+\Delta x)-f(x-\Delta x)}{2\Delta x}
=f'(x)+\frac{\Delta x^2}{6}f^{(3)}(x)+O(\Delta x^4).
$$

[DERIVAÇÃO] Somar as mesmas expansões e subtrair $2f(x)$ cancela os termos ímpares. A segunda derivada resulta em

$$
D_{xx}f(x)=\frac{f(x+\Delta x)-2f(x)+f(x-\Delta x)}{\Delta x^2}
=f''(x)+\frac{\Delta x^2}{12}f^{(4)}(x)+O(\Delta x^4).
$$

[DERIVAÇÃO] Assim, $D_x^0f$ aproxima a primeira derivada $f'$, enquanto $D_{xx}f$ aproxima a segunda derivada $f''$. Ambas as diferenças centrais têm erro de truncamento $O(\Delta x^2)$ para os campos suaves considerados. Em duas dimensões, aplicar a última fórmula separadamente em $x$ e $y$ dá o **Laplaciano discreto** $\Delta_hf$, que aproxima a soma $\partial_x^2f+\partial_y^2f$ por um estêncil de cinco pontos:

$$
\Delta_h f=\Delta f
+\frac{\Delta x^2}{12}\partial_x^4 f
+\frac{\Delta y^2}{12}\partial_y^4 f
+O(\Delta x^4+\Delta y^4).
$$

[DERIVAÇÃO] Na malha escalonada, gradiente de pressão, divergência e vorticidade usam valores a meio passo de cada lado do ponto onde a derivada é avaliada. Substituir $\Delta x$ por $\Delta x/2$ nas expansões e dividir a diferença pela separação total $\Delta x$ fornece

$$
\frac{f(x+\Delta x/2)-f(x-\Delta x/2)}{\Delta x}
=f'(x)+\frac{\Delta x^2}{24}f^{(3)}(x)+O(\Delta x^4).
$$

Essa fórmula também é de segunda ordem. Nas bordas periódicas, o vizinho oposto representa a continuação suave do mesmo campo, preservando o estêncil centrado. A ordem de truncamento caracteriza a aproximação local das derivadas; ela não demonstra, por si só, estabilidade ou convergência de um solver completo. As posições das variáveis e os operadores escolhidos para este projeto estão nas seções 3.2 e 3.3 da metodologia.

## 2.4 Discretização espacial e temporal

[FONTE] Ferziger e Perić (2002, seção 7.2.2, pp. 166–167) apresentam a disposição escalonada das variáveis em coordenadas cartesianas: a pressão é associada ao interior das células e as componentes da velocidade, às faces correspondentes. Essa disposição permite avaliar diretamente nas faces os fluxos usados na equação da continuidade e favorece o acoplamento entre pressão e velocidade. A seção 7.2 trata a escolha das posições das incógnitas; o capítulo 3 do livro aborda a discretização por diferenças finitas. O exemplar consultado está em `docs/referencias/Computational methods for fluid dynamics.pdf`.

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.4, pp. 255–256) particularizam essa ideia em um domínio retangular bidimensional com malha cartesiana uniforme e condições periódicas. Definem uma malha primária pelos nós de coordenadas $x^c$ e $y^c$ e uma secundária pelos centros das células, de coordenadas $x^m$ e $y^m$. Nessa disposição, $u$ ocupa faces normais a $x$, $v$ ocupa faces normais a $y$ e $p$ ocupa centros. A seção 12.5 apresenta o uso de índices periódicos na discretização.

[DERIVAÇÃO] Para uma partição uniforme com comprimentos $L_x,L_y$ e $N_x,N_y$ células, $\Delta x=L_x/N_x$ e $\Delta y=L_y/N_y$. As coordenadas dos centros deslocam-se em meio espaçamento em relação aos nós: $x_i^m=x_i^c+\Delta x/2$ e $y_j^m=y_j^c+\Delta y/2$. Associar cada componente da velocidade à face perpendicular à sua direção permite calcular a divergência no centro com diferenças entre fluxos de faces opostas. A identidade periódica associa os valores nas extremidades opostas; numericamente, os índices vizinhos retornam ao primeiro ou ao último valor distinto.

[DERIVAÇÃO] Para a pressão, as diferenças entre dois centros adjacentes, separados por $\Delta x$ ou $\Delta y$, aproximam seu gradiente na face intermediária pela fórmula de meio passo da seção 2.3. Da mesma forma, diferenças entre as velocidades de faces opostas aproximam cada parcela da divergência no centro da célula. Diferenças de $v$ em $x$ e de $u$ em $y$ aproximam a vorticidade no vértice. Para campos periódicos suficientemente suaves, cada parcela tem erro espacial $O(\Delta x^2)$ ou $O(\Delta y^2)$ na direção correspondente. A divergência do gradiente entre centros e faces resulta na soma das segundas diferenças centrais, isto é, no Laplaciano discreto de cinco pontos, quando se usam os mesmos espaçamentos e vizinhos em ambos os operadores.

[DECISÃO DE IMPLEMENTAÇÃO] Esses operadores fornecerão, nas etapas posteriores, a difusão viscosa pelo Laplaciano, o gradiente de pressão nas equações de movimento e a divergência na condição de incompressibilidade. A etapa 3 prepara e valida apenas as operações espaciais isoladas.

[DECISÃO DE IMPLEMENTAÇÃO] A convenção exata de índices, as coordenadas e as formas dos arrays previstos para a etapa 3 constam da [[docs/monografia/capitulos/03-metodologia#3.2 Malha e condições de contorno|metodologia 3.2]]; os estênceis adotados estão na [[docs/monografia/capitulos/03-metodologia#3.3 Formulação discretizada|seção 3.3]]. A etapa 3 limitou-se à discretização espacial.

### Equação do calor com fonte e solução analítica

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.8.2, pp. 271–273, equações (12.72)–(12.75)) usam a equação do calor bidimensional com fonte e contorno periódico como problema de validação. O Exercício 12.2 particulariza $L_x=1$ e $L_y=2$ e fornece uma solução estacionária conhecida. Nesta seção, $u$ é o campo escalar do calor, não a velocidade horizontal do escoamento.

[DECISÃO DE IMPLEMENTAÇÃO] Para $t\geq0$ e $\Omega=[0,1)\times[0,2)$, com extremos identificados periodicamente, considerar

$$
\frac{\partial u}{\partial t}=\nabla^2u+f(x,y),\qquad
u(0,x,y)=0,\qquad
f(x,y)=5\pi^2\sin(2\pi x)\cos(\pi y).
$$

[DERIVAÇÃO] Definir $g(x,y)=\sin(2\pi x)\cos(\pi y)$. Como $\partial_{xx}g=-4\pi^2g$ e $\partial_{yy}g=-\pi^2g$, segue que $\nabla^2g=-5\pi^2g$. Logo, $f=-\nabla^2g$ e a solução estacionária particular é

$$
u_{\mathrm{ex}}(x,y)=g(x,y)=\sin(2\pi x)\cos(\pi y),
\qquad -\nabla^2u_{\mathrm{ex}}=f.
$$

[DERIVAÇÃO] Para obter a evolução a partir de $u(0,x,y)=0$, escrever $u(t,x,y)=A(t)g(x,y)$. Substituir na equação produz $A'(t)=5\pi^2[1-A(t)]$, com $A(0)=0$. A solução dessa equação para a amplitude é $A(t)=1-e^{-5\pi^2t}$; portanto,

$$
u(t,x,y)=\bigl(1-e^{-5\pi^2t}\bigr)\sin(2\pi x)\cos(\pi y),
\qquad \lim_{t\to\infty}u(t,x,y)=u_{\mathrm{ex}}(x,y).
$$

[DERIVAÇÃO] No domínio periódico, a equação estacionária permite adicionar uma constante a $u_{\mathrm{ex}}$. Integrar a equação do calor em $\Omega$ elimina a integral do Laplaciano. Como a média de $f$ e a média inicial são nulas, a média de $u$ permanece zero; essa condição fixa a constante da solução estacionária alcançada neste problema.

### Avanço por Euler explícito

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.8.2, p. 272, equações (12.76)–(12.77)) usam Euler explícito com o Laplaciano de diferenças centrais e vizinhos periódicos.

[DERIVAÇÃO] Para $t_n=n\Delta t$, a expansão de Taylor da solução suave é $u(t_n+\Delta t)=u(t_n)+\Delta t\,\partial_tu(t_n)+O(\Delta t^2)$. Substituir $\partial_tu=\nabla^2u+f$ e usar o Laplaciano discreto da seção 2.3 fornece

$$
u^{n+1}_{i,j}=u^n_{i,j}+\Delta t\bigl[(\Delta_hu^n)_{i,j}+f_{i,j}\bigr],
\qquad u^0_{i,j}=0,
$$

em que todos os termos do lado direito são avaliados em $t_n$. A diferença temporal tem erro $O(\Delta t)$ e o Laplaciano central tem erro $O(\Delta x^2+\Delta y^2)$ para campos suaves; a equação discreta tem erro de truncamento $O(\Delta t+\Delta x^2+\Delta y^2)$. Estabilidade e erro observado da solução requerem verificações próprias.

[DERIVAÇÃO] Na malha periódica com $N_x$ e $N_y$ posições distintas, amostrar $g_{i,j}=\sin(2\pi x_i^c)\cos(\pi y_j^m)$. As diferenças centrais preservam esse modo e dão $(\Delta_hg)_{i,j}=-\lambda_hg_{i,j}$, com

$$
\lambda_h=\frac{4\sin^2(\pi/N_x)}{\Delta x^2}
+\frac{4\sin^2(\pi/N_y)}{\Delta y^2}.
$$

[DERIVAÇÃO] Como $f_{i,j}=5\pi^2g_{i,j}$, a amplitude numérica obedece $A_{n+1}=(1-\Delta t\lambda_h)A_n+5\pi^2\Delta t$, com $A_0=0$. Sua solução, usada como referência independente para testar o avanço discreto, é

$$
A_n=\frac{5\pi^2}{\lambda_h}\left[1-(1-\Delta t\lambda_h)^n\right],
\qquad u^n_{i,j}=A_ng_{i,j}.
$$

[DECISÃO DE IMPLEMENTAÇÃO] A [[docs/monografia/capitulos/03-metodologia#3.3 Formulação discretizada|seção 3.3]] especifica as posições e índices usados no código. A [[docs/monografia/etapas/04-equacao-do-calor|nota da etapa 4]] guarda os critérios definidos antes da implementação e os resultados dos testes.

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

![Crescimento assintótico ilustrativo do algoritmo de Thomas e da eliminação de Gauss densa](../../../figures/ComplexidadeThomas.png)

Figura X – Comparação ilustrativa do crescimento assintótico $O(n)$ e $O(n^3)$; as curvas não representam tempos medidos.

Fonte: Autor (2026)


#### Melhorar fim da seção
A implementação do algoritmo de Thomas integra a estratégia incremental de desenvolvimento do solver numérico. Sua validação independente foi registrada para um sistema de quatro incógnitas e para os casos especiais previstos em [[experiments/tomas/resultado-validacao|resultado-validacao.md]]. A extensão para sistemas periódicos foi implementada e validada separadamente nos casos do [[experiments/tomas/resultado-validacao-periodico|registro da etapa 2]]; seu emprego na fatoração ADI das equações de Helmholtz permanece previsto para uma etapa posterior.


### Algoritmo de Thomas para sistemas tridiagonais periódicos

#### Matriz tridiagonal periódica

Uma matriz tridiagonal cíclica possui, além das três diagonais usuais, dois coeficientes nos cantos superior direito e inferior esquerdo. Essa estrutura pode surgir ao discretizar uma direção com condição de contorno periódica por diferenças finitas (PRESS et al., 2007, seção 2.7.2).

Considere $n\geq 3$ incógnitas $\phi_1,\ldots,\phi_n$ e a equação $a_i\phi_{i-1}+b_i\phi_i+c_i\phi_{i+1}=d_i$. Com $\phi_0=\phi_n$ e $\phi_{n+1}=\phi_1$, a primeira e a última equações são:

$$
\begin{aligned}
b_1\phi_1+c_1\phi_2+a_1\phi_n &= d_1,\\
c_n\phi_1+a_n\phi_{n-1}+b_n\phi_n &= d_n.
\end{aligned}
$$

As linhas internas, $2\leq i\leq n-1$, conservam a forma tridiagonal. Em $A\boldsymbol{\phi}=\mathbf{d}$, os coeficientes $a_1$ e $c_n$ ocupam os cantos da matriz $A$. Para quatro incógnitas, a estrutura é:

$$
A=\begin{bmatrix}
b_1 & c_1 & 0 & a_1\\
a_2 & b_2 & c_2 & 0\\
0 & a_3 & b_3 & c_3\\
c_4 & 0 & a_4 & b_4
\end{bmatrix}.
$$

Os termos nos cantos impedem a aplicação direta do Thomas convencional, que pressupõe uma matriz estritamente tridiagonal. Press et al. (2007, seção 2.7.2) apresentam a solução cíclica por uma correção de posto um, baseada na fórmula de Sherman–Morrison.

#### Princípio do Thomas periódico

[DERIVAÇÃO] Separe $A$ em uma matriz tridiagonal $T$ e uma correção de posto um:

$$
A=T+\mathbf{v}\mathbf{w}^{\mathsf T},
\qquad
\mathbf{v}=\begin{bmatrix}a_1&0&\cdots&0&c_n\end{bmatrix}^{\mathsf T},
\qquad
\mathbf{w}=\begin{bmatrix}1&0&\cdots&0&1\end{bmatrix}^{\mathsf T}.
$$

[DECISÃO DE IMPLEMENTAÇÃO] Nesta decomposição, $T$ mantém as diagonais internas de $A$, elimina os dois cantos e altera somente $b_1$ e $b_n$:

$$
b_1^*=b_1-a_1,
\qquad
b_n^*=b_n-c_n.
$$

De fato, $\mathbf{v}\mathbf{w}^{\mathsf T}$ acrescenta $a_1$ às posições $(1,1)$ e $(1,n)$, e $c_n$ às posições $(n,1)$ e $(n,n)$. Para $n=4$, essa correção é:

$$
\mathbf{v}\mathbf{w}^{\mathsf T}=
\begin{bmatrix}
a_1&0&0&a_1\\
0&0&0&0\\
0&0&0&0\\
c_4&0&0&c_4
\end{bmatrix}.
$$

Somada a $T$, ela recupera exatamente a matriz cíclica $A$. A escolha específica de $b_1^*$ e $b_n^*$ é uma especialização da correção de posto um; Press et al. (2007, seção 2.7.2) usam um parâmetro auxiliar que permite outras escolhas de decomposição.

#### Resolução dos sistemas auxiliares

[DERIVAÇÃO] Supondo que $T$ seja invertível e que o Thomas convencional possa resolvê-la, calcule duas soluções auxiliares com a mesma matriz tridiagonal:

$$
T\boldsymbol{\phi}^{(1)}=\mathbf{d},
\qquad
T\boldsymbol{\phi}^{(2)}=\mathbf{v}.
$$

O primeiro sistema usa o lado direito original; o segundo mede a resposta de $T$ ao vetor de correção. Ambos usam as subdiagonais $a_2,\ldots,a_n$, a diagonal modificada $b_1^*,b_2,\ldots,b_{n-1},b_n^*$ e as superdiagonais $c_1,\ldots,c_{n-1}$.

#### Fator de correção e reconstrução da solução

[DERIVAÇÃO] Substituindo $A=T+\mathbf{v}\mathbf{w}^{\mathsf T}$ no sistema original e definindo o escalar $\phi^*=\mathbf{w}^{\mathsf T}\boldsymbol{\phi}$, obtém-se:

$$
T\boldsymbol{\phi}+\mathbf{v}\phi^*=\mathbf{d},
\qquad
T\boldsymbol{\phi}=\mathbf{d}-\mathbf{v}\phi^*.
$$

Pela linearidade de $T$ e pelas definições dos sistemas auxiliares,

$$
T\left(\boldsymbol{\phi}^{(1)}-\phi^*\boldsymbol{\phi}^{(2)}\right)
=\mathbf{d}-\mathbf{v}\phi^*.
$$

Como $T$ é invertível, o vetor entre parênteses é a solução $\boldsymbol{\phi}$.

Como $\mathbf{w}$ só possui valores não nulos na primeira e na última posições, $\phi^*=\phi_1+\phi_n$. Aplicar $\mathbf{w}^{\mathsf T}$ à expressão para $\boldsymbol{\phi}$ fornece:

$$
\phi^*=(\phi_1^{(1)}+\phi_n^{(1)})
-(\phi_1^{(2)}+\phi_n^{(2)})\phi^*,
\qquad
\phi^*=\frac{\phi_1^{(1)}+\phi_n^{(1)}}
{1+\phi_1^{(2)}+\phi_n^{(2)}}.
$$

Portanto, quando o denominador é não nulo, a solução do sistema periódico é:

$$
\boxed{\boldsymbol{\phi}
=\boldsymbol{\phi}^{(1)}-\phi^*\boldsymbol{\phi}^{(2)}}.
$$

Em cada posição, isso corresponde a $\phi_i=\phi_i^{(1)}-\phi^*\phi_i^{(2)}$, para $i=1,\ldots,n$.

#### Pseudocódigo

```text
Entrada: a[1..n], b[1..n], c[1..n], d[1..n], tolerância τ > 0
Saída: solução φ[1..n]
Verificar n ≥ 3, as dimensões dos quatro vetores e τ > 0
b* ← cópia de b
b*[1] ← b[1] − a[1]
b*[n] ← b[n] − c[n]
v ← vetor nulo de tamanho n
v[1] ← a[1]
v[n] ← c[n]
φ^(1) ← Thomas(a[2..n], b*, c[1..n-1], d)
φ^(2) ← Thomas(a[2..n], b*, c[1..n-1], v)
δ ← 1 + φ^(2)[1] + φ^(2)[n]
Se |δ| < τ: interromper por denominador inválido nesta decomposição
φ* ← (φ^(1)[1] + φ^(1)[n]) / δ
Para i = 1,...,n:
    φ[i] ← φ^(1)[i] − φ* × φ^(2)[i]
Retornar φ[1..n]
```

O pseudocódigo usa índices a partir de um; a rotina Python de Thomas existente recebe subdiagonal e superdiagonal com $n-1$ elementos. Por isso, as chamadas passam apenas $a_2,\ldots,a_n$ e $c_1,\ldots,c_{n-1}$: os coeficientes de canto $a_1$ e $c_n$ ficam fora das diagonais de $T$. Não é preciso criar `a_mod` e `c_mod` nem zerar `a_mod[1]` e `c_mod[n]`; enviar vetores com $n$ elementos à rotina atual causaria erro de dimensão. A implementação Python converte os índices para base zero e usa o limiar de $10^{-12}$ descrito na metodologia; sua adequação a outras escalas e condicionamentos ainda precisa ser avaliada.

#### Complexidade computacional e condições de validade

[DERIVAÇÃO] Cada uma das duas chamadas ao Thomas executa duas varreduras de comprimento proporcional a $n$. A formação de $\mathbf{v}$, o cálculo do fator $\phi^*$ e a correção de $\boldsymbol{\phi}$ acrescentam, no máximo, outra varredura linear. Assim, o custo temporal permanece $O(n)$ e o armazenamento adicional é $O(n)$.

A expressão exige que $T$ seja invertível e que $\delta=1+\phi_1^{(2)}+\phi_n^{(2)}\neq 0$. Também exige pivôs válidos nas duas resoluções por Thomas. Se $T$ for singular, esta decomposição não pode ser usada, mesmo que $A$ admita solução; outra escolha do parâmetro auxiliar pode ser necessária. Se $T$ for invertível e $\delta=0$, a matriz cíclica $A$ é singular. Em aritmética de ponto flutuante, $|\delta|$ muito pequeno pode amplificar erros de arredondamento, e o limiar numérico escolhido deve ser justificado na implementação.

[DECISÃO DE IMPLEMENTAÇÃO] A rotina Python periódica usa esta decomposição; a comparação com solução conhecida, `numpy.linalg.solve` e resíduo está registrada em [[experiments/tomas/resultado-validacao-periodico|resultado-validacao-periodico.md]]. Os resultados sustentam apenas os casos executados. O uso na fatoração ADI permanece para uma etapa posterior.

## 2.7 Estabilidade e condição CFL

[FONTE] Para o Euler explícito aplicado à equação do calor bidimensional, Danaila et al. (2007, capítulo 12, seção 12.8.2, p. 272, equação (12.79)) relacionam o passo temporal aos espaçamentos por $\Delta t(1/\Delta x^2+1/\Delta y^2)=c_{\mathrm{fl}}/2$, com $c_{\mathrm{fl}}\leq1$. Essa condição é difusiva; a restrição de advecção do futuro solver de Navier–Stokes será tratada na etapa correspondente.

[DERIVAÇÃO] Para examinar a estabilidade, comparar duas soluções discretas sob a mesma fonte. Sua diferença $v^n$ obedece à atualização sem o termo $f$. Um modo periódico $v^n_{i,j}=G^n e^{\mathrm{i}(i\theta_x+j\theta_y)}$ é autovetor de $\Delta_h$, com autovalor

$$
-4\left(\frac{\sin^2(\theta_x/2)}{\Delta x^2}
+\frac{\sin^2(\theta_y/2)}{\Delta y^2}\right).
$$

[DERIVAÇÃO] Substituir esse autovalor no passo explícito fornece o fator de amplificação

$$
G(\theta_x,\theta_y)=1-4\Delta t\left(
\frac{\sin^2(\theta_x/2)}{\Delta x^2}
+\frac{\sin^2(\theta_y/2)}{\Delta y^2}\right).
$$

[DERIVAÇÃO] Para $\Delta t>0$, temos $G\leq1$. Como $0\leq\sin^2(\theta/2)\leq1$, exigir $G\geq-1$ para todos os modos fornece a condição

$$
\boxed{\Delta t\left(\frac{1}{\Delta x^2}+\frac{1}{\Delta y^2}\right)\leq\frac12},
\qquad
\Delta t=\frac{c_{\mathrm{fl}}}{2(1/\Delta x^2+1/\Delta y^2)},
\quad 0<c_{\mathrm{fl}}\leq1.
$$

[INTERPRETAÇÃO] Em malhas com números pares de pontos nas duas direções, $c_{\mathrm{fl}}=1$ permite o modo extremo $\theta_x=\theta_y=\pi$ com $G=-1$: ele alterna de sinal a cada passo e não decai. O caso do Exercício 12.2, $N_x=20$, $N_y=50$, $\Delta x=0{,}05$ e $\Delta y=0{,}04$, dá $\Delta t=1/2050\approx0{,}000487804878$. Esses parâmetros, seu caráter limítrofe e a verificação aritmética estão na [[docs/monografia/etapas/04-equacao-do-calor#4.3 — Estabilidade e cálculo de Δt|nota da microetapa 4.3]].

## 2.8 Erro e convergência numérica

[FONTE] LeVeque, *Finite Difference Methods for Ordinary and Partial Differential Equations* (2007, capítulo 1, seções 1.1–1.3), relaciona as aproximações de diferenças finitas à expansão de Taylor e ao erro de truncamento. Para avaliar os operadores deste trabalho, as expressões analíticas do mesmo campo periódico fornecem uma referência em cada posição da malha escalonada.

[DERIVAÇÃO] Seja $q^h_{i,j}$ o resultado numérico de um operador espacial e $q(x_{i,j},y_{i,j})$ sua expressão analítica na mesma posição. O erro pontual é $e_{i,j}=q^h_{i,j}-q(x_{i,j},y_{i,j})$. Para um campo com $N_xN_y$ posições, a raiz da média dos quadrados dos erros e o maior erro absoluto são

$$
E_{\mathrm{RMS}}=\sqrt{\frac{1}{N_xN_y}\sum_{i,j}e_{i,j}^2},
\qquad E_\infty=\max_{i,j}|e_{i,j}|.
$$

[DECISÃO DE IMPLEMENTAÇÃO] Na metodologia, $E_{\mathrm{RMS}}$ recebe o nome de norma $L_2$ discreta normalizada. Essa normalização evita que a medida cresça apenas porque a malha possui mais posições. As componentes vetoriais e os operadores avaliados em posições distintas são medidos separadamente.

[FONTE] Para decidir quando parar a evolução do calor, Danaila et al. (2007, capítulo 12, seção 12.8.2, p. 272, equação (12.78)) usam a norma espacial integral da diferença entre dois estados sucessivos. Na malha periódica uniforme, sua aproximação é

$$
\varepsilon_n=\left[\Delta x\Delta y\sum_{i,j}(u^{n+1}_{i,j}-u^n_{i,j})^2\right]^{1/2}.
$$

[DERIVAÇÃO] $\varepsilon_n$ mede a mudança entre passos; o erro $E_{\mathrm{RMS}}$ compara $u^n$ com uma solução analítica no mesmo instante ou com o estado estacionário. Uma pequena mudança entre passos não determina, por si só, a precisão do resultado. No domínio da etapa 4, cuja área é 2, $\varepsilon_n=\sqrt{2}$ vezes o RMS da mudança entre passos. A metodologia 3.8 especifica qual norma é usada em cada comparação.

[DERIVAÇÃO] Se o erro de uma aproximação varia predominantemente como $E_h\approx Ch^r$ para um campo suave, reduzir os espaçamentos nas duas direções à metade dá $E_h/E_{h/2}\approx2^r$. Assim, para erros positivos e finitos, a ordem observada pode ser estimada por $r_{\mathrm{obs}}=\log_2(E_h/E_{h/2})$. Essa estimativa depende das malhas, da norma e do caso escolhido; a ordem do erro de truncamento de um operador isolado não demonstra estabilidade nem convergência de um solver temporal completo.

[DERIVAÇÃO] Para o calor avançado por Euler explícito e Laplaciano central, o erro global em tempo físico fixo, sob estabilidade e regularidade suficientes, tem contribuições $O(\Delta t)$ e $O(\Delta x^2+\Delta y^2)$. Quando $\Delta t$ segue a restrição difusiva com $c_{\mathrm{fl}}$ fixo e ambos os espaçamentos são divididos por dois, também $\Delta t$ é dividido por quatro. Nesse refinamento acoplado, ambas as contribuições podem produzir ordem observada próxima de dois. Essa medida não separa a ordem temporal da espacial; a [[docs/monografia/capitulos/03-metodologia#3.7 Refinamento de malha|metodologia 3.7]] define o experimento aplicado.

## 2.9 Desempenho computacional em Python e Fortran

Apresentar critérios de comparação e limites teóricos; deixar tempos e memória medidos para o Capítulo 4.
