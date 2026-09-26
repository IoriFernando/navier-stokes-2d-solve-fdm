# Sistemas tridiagonais

## Definição

Um sistema tridiagonal é um sistema de equações lineares cuja matriz de
coeficientes possui elementos diferentes de zero em, no máximo, três diagonais:
a diagonal principal, a diagonal imediatamente inferior e a diagonal
imediatamente superior.

Considere o sistema

$$
\begin{aligned}
b_1x_1+c_1x_2 &= d_1,\\
a_2x_1+b_2x_2+c_2x_3 &= d_2,\\
a_3x_2+b_3x_3+c_3x_4 &= d_3,\\
a_4x_3+b_4x_4 &= d_4.
\end{aligned}
$$

Na forma matricial,

$$
\begin{bmatrix}
b_1 & c_1 & 0   & 0\\
a_2 & b_2 & c_2 & 0\\
0   & a_3 & b_3 & c_3\\
0   & 0   & a_4 & b_4
\end{bmatrix}
\begin{bmatrix}
x_1\\x_2\\x_3\\x_4
\end{bmatrix}
=
\begin{bmatrix}
d_1\\d_2\\d_3\\d_4
\end{bmatrix}.
$$

De forma geral, uma equação associada a uma linha interna $i$ é escrita como

$$
a_ix_{i-1}+b_ix_i+c_ix_{i+1}=d_i.
$$

Portanto, cada incógnita interna $x_i$ está relacionada apenas com a incógnita
anterior, com ela própria e com a incógnita seguinte. Essa relação local produz
a estrutura tridiagonal da matriz.

## Origem em diferenças finitas

Sistemas tridiagonais aparecem com frequência na solução numérica de equações
diferenciais. Considere, por exemplo, a equação unidimensional

$$
\frac{d^2u}{dx^2}=f(x).
$$

Para obter uma aproximação numérica, o domínio é dividido em pontos igualmente
espaçados:

$$
x_0,x_1,x_2,\ldots,x_n,
$$

com espaçamento $\Delta x$. A segunda derivada no ponto $x_i$ pode ser
aproximada por uma diferença finita central:

$$
\frac{d^2u}{dx^2}\bigg|_{x_i}
\approx
\frac{u_{i-1}-2u_i+u_{i+1}}{\Delta x^2}.
$$

Essa expressão utiliza apenas o valor no ponto atual e os valores nos dois
pontos vizinhos. Substituindo-a na equação diferencial, obtém-se

$$
\frac{u_{i-1}-2u_i+u_{i+1}}{\Delta x^2}=f_i.
$$

Multiplicando por $\Delta x^2$,

$$
u_{i-1}-2u_i+u_{i+1}=f_i\Delta x^2.
$$

Nesse caso, os coeficientes das linhas internas são

$$
a_i=1,\qquad b_i=-2,\qquad c_i=1.
$$

Após aplicar a aproximação em todos os pontos internos e incorporar as
condições de contorno ao vetor do lado direito, o sistema resultante possui a
forma

$$
\begin{bmatrix}
-2 & 1 & 0 & 0\\
1 & -2 & 1 & 0\\
0 & 1 & -2 & 1\\
0 & 0 & 1 & -2
\end{bmatrix}
\begin{bmatrix}
u_1\\u_2\\u_3\\u_4
\end{bmatrix}
=
\begin{bmatrix}
d_1\\d_2\\d_3\\d_4
\end{bmatrix}.
$$

Assim, a estrutura tridiagonal não é escolhida arbitrariamente: ela surge da
dependência entre cada ponto da malha e seus vizinhos imediatos.

## Importância computacional

Uma matriz tridiagonal contém apenas três diagonais relevantes. Por isso, não é
necessário armazenar nem processar todos os elementos de uma matriz densa.

Se o sistema fosse tratado como uma matriz densa genérica, a eliminação de
Gauss teria custo computacional da ordem de $O(n^3)$. O algoritmo de Thomas
explora especificamente a estrutura tridiagonal e reduz esse custo para
$O(n)$.

O algoritmo de Thomas pode, portanto, ser entendido como uma adaptação da
eliminação de Gauss para sistemas tridiagonais. Essa eficiência torna o método
útil em problemas de computação científica nos quais sistemas desse tipo
precisam ser resolvidos repetidamente.

## Relação com este projeto

No método das diferenças finitas, aproximações de derivadas relacionam pontos
vizinhos da malha. Durante o desenvolvimento do solver das equações de
Navier–Stokes, essa característica pode produzir sistemas tridiagonais em
subproblemas unidimensionais e em etapas de métodos implícitos.

A compreensão dessa estrutura é, portanto, o ponto de partida para estudar o
algoritmo de Thomas, implementá-lo e validá-lo antes de integrá-lo a métodos
numéricos mais complexos.

## Referências

As obras utilizadas como orientação para esta etapa estão relacionadas no
arquivo [refs.md](./refs.md).
