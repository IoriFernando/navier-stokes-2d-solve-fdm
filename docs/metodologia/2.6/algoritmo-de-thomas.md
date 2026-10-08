# Algoritmo de Thomas

## Contexto e aplicação

A discretização numérica das equações diferenciais que governam problemas de transferência de calor e escoamento de fluidos produz sistemas de equações algébricas (MALISKA, 2004). Em uma malha estruturada, quando a equação discretizada em cada ponto relaciona a incógnita apenas aos seus vizinhos imediatos em uma direção coordenada, o sistema pode apresentar estrutura tridiagonal.

Neste trabalho, a aproximação das derivadas de segunda ordem por diferenças finitas centrais estabelece essa relação entre pontos adjacentes. Nas etapas unidimensionais previstas para a fatoração ADI, os sistemas tridiagonais resultantes poderão ser resolvidos pelo algoritmo de Thomas, também chamado TDMA (*Tridiagonal Matrix Algorithm*) (DANAILA et al., 2007).

## Estrutura do sistema tridiagonal

Uma matriz tridiagonal possui elementos potencialmente não nulos apenas na diagonal principal e nas diagonais imediatamente inferior e superior. Considere um sistema com $n$ incógnitas, $\phi_1,\phi_2,\ldots,\phi_n$. Para uma linha interna, com $2 \leq i \leq n-1$, a equação tem a forma

$$
a_i\phi_{i-1}+b_i\phi_i+c_i\phi_{i+1}=d_i.
$$

Os coeficientes $a_i$, $b_i$ e $c_i$ pertencem, respectivamente, às diagonais inferior, principal e superior; $\phi_i$ é a incógnita e $d_i$ é o termo do lado direito. Nas linhas extremas, os termos associados a $\phi_0$ e $\phi_{n+1}$ não aparecem. Assim, o sistema pode ser escrito como

$$
\begin{aligned}
b_1\phi_1+c_1\phi_2 &= d_1,\\
a_2\phi_1+b_2\phi_2+c_2\phi_3 &= d_2,\\
&\vdots\\
a_n\phi_{n-1}+b_n\phi_n &= d_n.
\end{aligned}
$$

Na forma matricial, $A\boldsymbol{\phi}=\mathbf{d}$ corresponde a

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

## Princípio do algoritmo de Thomas

O algoritmo de Thomas aplica a eliminação de Gauss à estrutura tridiagonal: elimina sucessivamente os coeficientes da diagonal inferior e, em seguida, calcula as incógnitas por substituição regressiva. Como cada equação envolve apenas incógnitas de posições adjacentes, a eliminação conserva somente a diagonal principal e a superior. Ford (2014) apresenta esse procedimento por meio da normalização sucessiva das linhas.

Para explicitar a primeira eliminação, considere as duas equações iniciais do sistema. Se $b_1\neq 0$, subtrair da segunda linha a primeira multiplicada por $a_2/b_1$ elimina o termo em $\phi_1$ e resulta em

$$
\left(b_2-\frac{a_2c_1}{b_1}\right)\phi_2+c_2\phi_3
=d_2-\frac{a_2d_1}{b_1}.
$$

Repetir a operação nas linhas seguintes produz a etapa de eliminação direta. Definindo $b'_1=b_1$ e $d'_1=d_1$, o multiplicador e os coeficientes modificados de cada linha são

$$
\begin{aligned}
m_i &= \frac{a_i}{b'_{i-1}},\\
b'_i &= b_i-m_ic_{i-1},\\
d'_i &= d_i-m_id'_{i-1},
\qquad i=2,\ldots,n.
\end{aligned}
$$

Ao final dessa etapa, o sistema é bidiagonal superior: para $i=1,\ldots,n-1$, cada linha contém apenas $b'_i\phi_i+c_i\phi_{i+1}=d'_i$, enquanto a última contém $b'_n\phi_n=d'_n$. A substituição regressiva começa, portanto, pela última incógnita e prossegue até a primeira:

$$
\phi_n=\frac{d'_n}{b'_n},
\qquad
\phi_i=\frac{d'_i-c_i\phi_{i+1}}{b'_i},
\quad i=n-1,\ldots,1.
$$

As divisões exigem que os pivôs modificados $b'_i$ sejam não nulos. A dominância diagonal estrita é uma condição suficiente para evitar pivôs nulos, embora não seja necessária para que o método funcione (FORD, 2014).

## Pseudocódigo

O pseudocódigo a seguir usa índices matemáticos de $1$ a $n$ e apresenta uma variante sem normalização do procedimento descrito por Ford (2014), em correspondência com a implementação em Python. A diagonal inferior é fornecida por $a_2,\ldots,a_n$, e a superior por $c_1,\ldots,c_{n-1}$. A tolerância $\tau>0$ representa o limite adotado na implementação para identificar pivôs nulos ou muito próximos de zero.

```text
Entrada: a[2..n], b[1..n], c[1..n-1], d[1..n], tolerância τ > 0
Saída: solução φ[1..n]

Verificar n ≥ 1, as dimensões das diagonais e de d, e τ > 0
b'[1] ← b[1]
d'[1] ← d[1]

Para i = 2,...,n:                  eliminação direta
    Se |b'[i-1]| < τ: interromper por pivô inválido
    m ← a[i] / b'[i-1]
    b'[i] ← b[i] − m * c[i-1]
    d'[i] ← d[i] − m * d'[i-1]

Se |b'[n]| < τ: interromper por pivô inválido
φ[n] ← d'[n] / b'[n]

Para i = n-1,...,1:                substituição regressiva
    φ[i] ← (d'[i] − c[i] * φ[i+1]) / b'[i]

Retornar φ[1..n]
```

## Complexidade computacional

Na versão com normalização das linhas apresentada por Ford (2014), a primeira linha requer duas divisões; as $n-2$ linhas internas, oito operações aritméticas cada; a última linha, cinco operações; e a substituição regressiva, duas operações para cada uma das $n-1$ incógnitas restantes. Para $n\geq 2$, essa contagem resulta em

$$
2+8(n-2)+5+2(n-1)=10n-11.
$$

O pseudocódigo deste trabalho mantém os pivôs sem normalização. Contando cada soma, subtração, multiplicação ou divisão como uma operação, a eliminação direta realiza cinco operações por linha após a primeira; o cálculo de $\phi_n$ realiza uma divisão; e cada passo da substituição regressiva realiza três operações. Assim, sua contagem aritmética é

$$
5(n-1)+1+3(n-1)=8n-7.
$$

As duas variantes têm complexidade temporal $O(n)$, pois percorrem as equações um número fixo de vezes. O armazenamento também é $O(n)$: utilizam-se as três diagonais e vetores de comprimento proporcional a $n$, sem formar uma matriz densa. Em comparação, a eliminação de Gauss aplicada a uma matriz geral densa requer $O(n^3)$ operações (FORD, 2014). Essas contagens descrevem operações aritméticas; não representam tempos de execução medidos.

## Conclusão

A implementação do algoritmo de Thomas constituiu a primeira etapa da estratégia incremental de desenvolvimento do solver numérico. Sua validação independente teve como objetivo estabelecer uma rotina confiável para a solução de sistemas tridiagonais antes da implementação de sua extensão para sistemas periódicos. Essa extensão será posteriormente empregada na solução dos sistemas lineares originados pela fatoração ADI utilizada nas equações de Helmholtz, estabelecendo a ligação entre este componente elementar e o solver bidimensional de Navier–Stokes.
