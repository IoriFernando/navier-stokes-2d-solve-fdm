# 3 Metodologia

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/02-fundamentacao|2. Fundamentação teórica]] · [[docs/monografia/capitulos/04-resultados|4. Resultados e discussão]]. Descrever somente as escolhas e procedimentos realmente adotados. O [[docs/roteiro-de-desenvolvimento|roteiro de desenvolvimento]] define a ordem das etapas e os critérios de validação.

## 3.1 Problema e domínio computacional

[DECISÃO DE IMPLEMENTAÇÃO] Na etapa 3, o problema restrito é construir e validar operadores espaciais para campos suaves e periódicos no domínio retangular $\Omega=[0,L_x)\times[0,L_y)$. As grandezas consideradas são escalares amostrados na malha, pressão $p$, componentes de velocidade $u$ e $v$ e vorticidade escalar $\omega=\partial_xv-\partial_yu$. As equações de evolução, as condições iniciais e os parâmetros físicos serão especificados nas etapas em que o problema de escoamento for integrado.

## 3.2 Malha e condições de contorno

[DECISÃO DE IMPLEMENTAÇÃO] Para a etapa 3, foi definida a convenção de um domínio retangular bidimensional $\Omega=[0,L_x)\times[0,L_y)$, com $L_x,L_y>0$, dividido em $N_x\times N_y$ células cartesianas uniformes, $N_x,N_y\geq3$. Os espaçamentos são $\Delta x=L_x/N_x$ e $\Delta y=L_y/N_y$. Os intervalos são semiabertos porque o ponto $x=L_x$ representa o mesmo local periódico que $x=0$, e analogamente em $y$; não serão armazenadas cópias dos pontos finais. A rotina de malha da microetapa 3.1 implementa essa convenção espacial.

[DECISÃO DE IMPLEMENTAÇÃO] Com índices Python $i=0,\ldots,N_x-1$ e $j=0,\ldots,N_y-1$, a malha primária contém os nós $x_i^c=i\Delta x$ e $y_j^c=j\Delta y$. A malha secundária, deslocada em meio passo em cada direção, contém os centros $x_i^m=(i+1/2)\Delta x$ e $y_j^m=(j+1/2)\Delta y$. A convenção mantém $N_x$ e $N_y$ posições distintas em cada direção. Ela corresponde aos pontos independentes da malha periódica de Danaila et al. (2007, seção 12.4), que inclui os pontos finais duplicados na descrição da malha primária e usa $n_x-1$ e $n_y-1$ posições independentes.

[DERIVAÇÃO] Em $y$, $N_y$ representa o número de células e de posições periódicas distintas, de modo que $N_y\Delta y=L_y$ e $\Delta y=L_y/N_y$. Os índices armazenados vão de $j=0$ a $N_y-1$; o ponto $j=N_y$ estaria em $y=L_y$ e coincidiria periodicamente com $j=0$. Se, em vez disso, $n_y$ contasse os nós incluindo os dois extremos, haveria $n_y-1$ intervalos e $\Delta y=L_y/(n_y-1)$. Assim, o denominador depende da inclusão do extremo duplicado, não de começar a indexação em zero. O mesmo raciocínio vale para $x$.

| Variável | Posição espacial | Localização na célula |
| --- | --- | --- |
| $p_{i,j}$ | $(x_i^m,y_j^m)$ | Centro. |
| $u_{i,j}$ | $(x_i^c,y_j^m)$ | Face normal à direção $x$. |
| $v_{i,j}$ | $(x_i^m,y_j^c)$ | Face normal à direção $y$. |


Figura — Domínio periódico e detalhe de uma célula da malha escalonada. Esquema de elaboração própria, baseado na configuração de Danaila et al. (2007, seção 12.4, Fig. 12.1). A malha $4\times3$ é apenas ilustrativa; o código que gera a figura está em `scripts/gerar_figura_dominio.py`.

[DECISÃO DE IMPLEMENTAÇÃO] Cada campo terá forma $(N_x,N_y)$, com o primeiro eixo associado a $x$ e o segundo a $y$. As posições de $u$, $v$ e $p$ são escalonadas mesmo quando as formas dos arrays coincidem. Ferziger e Perić (2002, seção 7.2.2, pp. 166–167) fundamentam a escolha da disposição escalonada; a localização específica e a convenção de índices acima seguem a configuração periódica de Danaila et al. (2007, seção 12.4, pp. 255–256), adaptada aos índices de base zero.

[DECISÃO DE IMPLEMENTAÇÃO] Nas fórmulas dos operadores, $u(i,j)$ e $v(i,j)$ representam os valores dos arrays nas faces indicadas na tabela acima; essa escrita é equivalente a $u_{i,j}$ e $v_{i,j}$ usados para indicar suas posições na malha.

[DECISÃO DE IMPLEMENTAÇÃO] Considerar $u$, $v$ e $p$ periódicos nas duas direções, sem paredes, entradas ou saídas no domínio desta etapa. Para qualquer campo $q\in\{u,v,p\}$, $q(x+L_x,y)=q(x,y)$ e $q(x,y+L_y)=q(x,y)$. Na representação discreta, $q_{i+N_x,j}=q_{i,j}$ e $q_{i,j+N_y}=q_{i,j}$; assim, os vizinhos de $i=0$ e $i=N_x-1$ são ligados por módulo $N_x$, e o mesmo vale para $j$ e $N_y$. Essa escolha não introduz valores de contorno independentes nem um gradiente médio de pressão imposto. Os índices periódicos serão validados separadamente antes dos operadores, conforme a [[docs/monografia/etapas/03-malha-e-operadores|nota da etapa 3]].

## 3.3 Formulação discretizada

[DECISÃO DE IMPLEMENTAÇÃO] Na etapa 3, aproximar as derivadas de um escalar $f$ amostrado em uma mesma malha por diferenças centrais, com índices periódicos. O par $(i,j)$ identifica a posição onde o resultado é calculado, e $f_{i,j}$ é o valor amostrado nessa posição:

$$
\begin{aligned}
(D_xf)_{i,j}&=\frac{f_{i+1,j}-f_{i-1,j}}{2\Delta x},
& (D_yf)_{i,j}&=\frac{f_{i,j+1}-f_{i,j-1}}{2\Delta y},\\
(\Delta_hf)_{i,j}&=
\frac{f_{i+1,j}-2f_{i,j}+f_{i-1,j}}{\Delta x^2}
+\frac{f_{i,j+1}-2f_{i,j}+f_{i,j-1}}{\Delta y^2}.
\end{aligned}
$$

[DERIVAÇÃO] $(D_xf)_{i,j}$ e $(D_yf)_{i,j}$ são aproximações numéricas das **primeiras derivadas** $\partial_xf$ e $\partial_yf$, respectivamente. $(\Delta_hf)_{i,j}$ é o **Laplaciano discreto**: soma as aproximações das segundas derivadas $\partial_x^2f$ e $\partial_y^2f$ no mesmo ponto. O índice $h$ indica a discretização espacial. "Primeira derivada" descreve a grandeza calculada; a precisão espacial destas diferenças centrais é de segunda ordem para campos suaves, conforme a seção 2.3.

[DECISÃO DE IMPLEMENTAÇÃO] Para os campos escalonados da seção 3.2, avaliar o gradiente de $p$ nas faces, a divergência no centro e a componente da vorticidade perpendicular ao plano nos vértices:

$$
\begin{aligned}
(G_xp)_{i,j}&=\frac{p_{i,j}-p_{i-1,j}}{\Delta x},
& (G_yp)_{i,j}&=\frac{p_{i,j}-p_{i,j-1}}{\Delta y}.
\end{aligned}
$$

[DECISÃO DE IMPLEMENTAÇÃO] $(G_xp)_{i,j}$ aproxima $\partial_xp$ na face ocupada por $u$; $(G_yp)_{i,j}$ aproxima $\partial_yp$ na face ocupada por $v$. Ambos são componentes do gradiente discreto da pressão, calculados entre centros de células vizinhas.

$$
\boxed{
\operatorname{div}_h(u,v)_{i,j}
=
\frac{u(i+1,j)-u(i,j)}{\Delta x}
+
\frac{v(i,j+1)-v(i,j)}{\Delta y}
}
$$

[DECISÃO DE IMPLEMENTAÇÃO] $\operatorname{div}_h(u,v)_{i,j}$ é a **divergência discreta** da velocidade, calculada no centro da célula: a diferença de $u$ entre as faces verticais opostas aproxima $\partial_xu$, e a diferença de $v$ entre as faces horizontais opostas aproxima $\partial_yv$.

$$
\omega_{i,j}=\frac{v(i,j)-v(i-1,j)}{\Delta x}
-\frac{u(i,j)-u(i,j-1)}{\Delta y}.
$$

[DECISÃO DE IMPLEMENTAÇÃO] $\omega_{i,j}$ é a **vorticidade escalar discreta** no vértice da célula. Ela aproxima a componente perpendicular ao plano do rotacional da velocidade, $\partial_xv-\partial_yu$.

[DERIVAÇÃO] Substituir $G_xp$ e $G_yp$ na expressão de $\operatorname{div}_h(u,v)$ produz exatamente $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$ na aritmética simbólica. A seção 2.3 justifica o erro de truncamento de segunda ordem para campos periódicos suficientemente suaves. Os operadores escalares da microetapa 3.2 e os operadores escalonados da 3.3 foram verificados numericamente nos casos registrados, incluindo a identidade discreta. O avanço temporal e os termos completos do solver serão formulados em suas respectivas etapas. Para o sistema tridiagonal de Thomas, a representação pelas três diagonais está na [[docs/monografia/capitulos/02-fundamentacao#2.6 Solução de Helmholtz, Poisson, ADI, FFT e Thomas|fundamentação]].

## 3.4 Implementação de referência em Python

### Malha periódica

[DECISÃO DE IMPLEMENTAÇÃO] A função `create_grid(lx, ly, nx, ny)`, em `src/python/grid.py`, recebe comprimentos positivos e finitos e números inteiros de células maiores ou iguais a três. Retorna os espaçamentos e os vetores unidimensionais das coordenadas primárias e secundárias, sem repetir os extremos periódicos. Os pares `p`, `u` e `v` associam os vetores dos eixos às posições escalonadas da seção 3.2; cada campo correspondente terá forma $(N_x,N_y)$. A função `periodic_index(index, n)` reduz um índice inteiro módulo o número de posições distintas da direção. As funções não calculam derivadas nem armazenam campos físicos.

### Operadores escalares periódicos

[DECISÃO DE IMPLEMENTAÇÃO] Em `src/python/operators.py`, `derivative_x` e `derivative_y` aplicam diferenças centrais de primeira derivada nos eixos 0 e 1, respectivamente; `laplacian` soma as segundas diferenças centrais nas duas direções. As três funções recebem um campo escalar de forma $(N_x,N_y)$ e a malha criada por `create_grid`. `np.roll` obtém os vizinhos com retorno periódico nas bordas, de acordo com os índices da seção 3.2. A entrada é convertida para `float64`, e formas incompatíveis são rejeitadas. Os resultados têm a mesma posição e forma do campo recebido.

### Operadores escalonados periódicos

[DECISÃO DE IMPLEMENTAÇÃO] `pressure_gradient(p, grid)` recebe pressão nos centros e retorna um par: a componente em $x$ nas faces de $u$ e a componente em $y$ nas faces de $v$. `divergence(u, v, grid)` recebe velocidades nas faces e retorna a divergência nos centros. `vorticity(u, v, grid)` retorna a vorticidade escalar nos vértices. As funções usam as diferenças da seção 3.3, `np.roll` para os vizinhos periódicos, `float64` e verificação da forma $(N_x,N_y)$ de cada entrada. Os arrays têm a mesma forma, mas suas posições espaciais dependem da variável; por isso, as amostras de $p$, $u$ e $v$ são construídas separadamente nos testes.

### Algoritmo de Thomas

O algoritmo de Thomas foi implementado no método estático `Thomas.thomas(a, b, c, d)`, utilizando NumPy (NUMPY DEVELOPERS, 2026). As entradas representam as diagonais inferior, principal e superior e o vetor de termos independentes. Para um sistema com $n$ equações, as diagonais inferior e superior possuem $n-1$ elementos, enquanto a diagonal principal e o vetor independente possuem $n$.

A implementação utiliza ponto flutuante de dupla precisão e verifica a compatibilidade das dimensões. O cálculo compreende a eliminação direta e a substituição regressiva, conforme a [[docs/monografia/capitulos/02-fundamentacao#2.6 Solução de Helmholtz, Poisson, ADI, FFT e Thomas|fundamentação]]. Cópias da diagonal principal e do vetor independente armazenam os coeficientes modificados, preservando as entradas. O procedimento é interrompido quando o valor absoluto de um pivô é inferior a $10^{-12}$.

### Thomas periódico

[DECISÃO DE IMPLEMENTAÇÃO] A rotina `Thomas.cyclic_thomas(a, b, c, d)`, no mesmo módulo Python, recebe quatro vetores unidimensionais de $n\geq3$ elementos em dupla precisão. Os coeficientes de canto são `a[0]` e `c[-1]`. A rotina constrói a diagonal modificada $b_1^*=b_1-a_1$, $b_n^*=b_n-c_n$ e o vetor de correção $\mathbf v=(a_1,0,\ldots,0,c_n)^{\mathsf T}$, conforme a [[docs/monografia/capitulos/02-fundamentacao#Princípio do Thomas periódico|derivação da seção 2.6]].

As duas chamadas à rotina já validada `Thomas.thomas` resolvem $T\boldsymbol\phi^{(1)}=\mathbf d$ e $T\boldsymbol\phi^{(2)}=\mathbf v$, passando apenas as $n-1$ posições internas das subdiagonais e superdiagonais. O fator é $\phi^*=(\phi_1^{(1)}+\phi_n^{(1)})/(1+\phi_1^{(2)}+\phi_n^{(2)})$, e a solução é $\boldsymbol\phi=\boldsymbol\phi^{(1)}-\phi^*\boldsymbol\phi^{(2)}$. No código, `y`, `z` e `fator` representam, respectivamente, $\boldsymbol\phi^{(1)}$, $\boldsymbol\phi^{(2)}$ e $\phi^*$. A rotina rejeita dimensões inválidas; a rotina interna rejeita pivôs menores que $10^{-12}$ em valor absoluto, e a correção periódica rejeita denominador com valor absoluto menor que $10^{-12}$. Essa decomposição não cobre os casos em que a matriz auxiliar não pode ser resolvida pelo Thomas sem pivotamento, mesmo que a matriz cíclica original admita solução.

## 3.5 Implementação em Fortran

Documentar a tradução módulo a módulo somente após a validação da referência Python.

## 3.6 Casos de validação

[DECISÃO DE IMPLEMENTAÇÃO] Para a etapa 3, foram definidos campos periódicos analíticos no domínio unitário, como $f(x,y)=\sin(2\pi x)\sin(2\pi y)$, amostrados nas posições de cada variável. Comparar derivadas escalares, gradiente, divergência e vorticidade com as expressões analíticas avaliadas nas mesmas posições. Validar também campo constante, vizinhos nas bordas e nos cantos, formas dos arrays e a identidade $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$. Os tamanhos, métricas e limites de aceite estão na [[docs/monografia/etapas/03-malha-e-operadores#Critério de aceite definido antes da implementação|nota da etapa 3]]. As medições dos operadores escalares e escalonados estão nos registros das [[experiments/operadores/resultado-validacao-escalares|microetapas 3.2]] e [[experiments/operadores/resultado-validacao-escalonados|3.3]].

Para cada caso, registrar solução de referência, entradas, métrica e critério de aceite. No caso do Thomas, o script monta $A$ pelas três diagonais, escolhe uma solução conhecida $x_{\mathrm{ref}}$, calcula $d=A x_{\mathrm{ref}}$, compara com `numpy.linalg.solve` e calcula o resíduo. O caso de quatro incógnitas foi executado com tolerância absoluta de $10^{-12}$ para as três normas; os valores observados constam do [[experiments/tomas/resultado-validacao|registro experimental]]. Testes separados verificam $n=1$, dimensões incompatíveis e pivôs nulos nas posições inicial, intermediária e final.

Para o Thomas periódico, `experiments/tomas/valida_thomas_periodico.py` monta explicitamente os dois elementos dos cantos de uma matriz de quatro incógnitas, define $x_{\mathrm{ref}}=[1,2,3,4]$ e calcula $d=Ax_{\mathrm{ref}}$. O critério, definido antes da execução, exige valores finitos e não superiores a $10^{-12}$ para $\|x-x_{\mathrm{ref}}\|_2$, $\|x-x_{\mathrm{ref}}\|_2/\|x_{\mathrm{ref}}\|_2$, $\|Ax-d\|_2$ e $\|x-x_{\mathrm{NumPy}}\|_2$. Os valores observados estão no [[experiments/tomas/resultado-validacao-periodico|registro experimental da etapa 2]]. Testes separados verificam também o sistema mínimo com cantos diferentes, entradas inválidas, denominador nulo e falha de pivô na matriz auxiliar.

## 3.7 Refinamento de malha

[DECISÃO DE IMPLEMENTAÇÃO] Para validar os operadores espaciais da etapa 3, foram usadas malhas periódicas uniformes de $16\times16$, $32\times32$ e $64\times64$ no mesmo domínio unitário. Em cada refinamento, $\Delta x$ e $\Delta y$ foram reduzidos à metade. O campo analítico $f(x,y)=\sin(2\pi x)\sin(2\pi y)$ foi amostrado novamente nas posições de $p$, $u$ e $v$ de cada malha, e cada resultado numérico foi comparado com sua derivada analítica na posição de saída. O experimento é exclusivamente espacial: não há passo de tempo. As métricas e o cálculo da ordem estão na seção 3.8; os valores observados, na [[experiments/operadores/resultado-validacao-etapa-3|síntese da etapa 3]].

## 3.8 Métricas de erro, convergência e desempenho

[DECISÃO DE IMPLEMENTAÇÃO] Para um erro espacial $e_{i,j}$ da etapa 3 em um campo com $N_xN_y$ posições, usar $L_2=\sqrt{\sum_{i,j}e_{i,j}^2/(N_xN_y)}$, a norma discreta normalizada ou RMS, e $L_\infty=\max_{i,j}|e_{i,j}|$. Medir cada componente de um operador vetorial separadamente. Em malhas com ambos os espaçamentos reduzidos à metade, estimar a ordem por $p=\log_2(E_h/E_{h/2})$ para cada norma com erros não nulos. Os valores observados estão nos registros dos [[experiments/operadores/resultado-validacao-escalares|operadores escalares]] e [[experiments/operadores/resultado-validacao-escalonados|escalonados]]; fórmulas de tempo e desempenho serão acrescentadas nas etapas correspondentes.

## 3.9 Ambiente computacional dos testes

[RESULTADO EXPERIMENTAL] Os registros da etapa 3 foram produzidos com Python 3.10.11 e NumPy 2.2.6, conforme os comandos e resultados em [[experiments/operadores/resultado-validacao-etapa-3|experiments/operadores/]]. Hardware, compilador e opções de compilação serão registrados antes dos experimentos de desempenho e da comparação com Fortran; nenhum tempo ou consumo de memória foi medido nesta etapa.
