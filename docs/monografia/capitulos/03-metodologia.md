# 3 Metodologia

Voltar ao [[docs/monografia/mapa-da-monografia|mapa da monografia]]. Capítulos: [[docs/monografia/capitulos/02-fundamentacao|2. Fundamentação teórica]] · [[docs/monografia/capitulos/04-resultados|4. Resultados e discussão]]. Descrever somente as escolhas e procedimentos realmente adotados. O [[docs/roteiro-de-desenvolvimento|roteiro de desenvolvimento]] define a ordem das etapas e os critérios de validação.

## 3.1 Problema e domínio computacional

[DECISÃO DE IMPLEMENTAÇÃO] Na etapa 3, o problema restrito é construir e validar operadores espaciais para campos suaves e periódicos no domínio retangular $\Omega=[0,L_x)\times[0,L_y)$. As grandezas consideradas são escalares amostrados na malha, pressão $p$, componentes de velocidade $u$ e $v$ e vorticidade escalar $\omega=\partial_xv-\partial_yu$. As equações de evolução, as condições iniciais e os parâmetros físicos serão especificados nas etapas em que o problema de escoamento for integrado.

[DECISÃO DE IMPLEMENTAÇÃO] Na etapa 4, o problema de teste é o campo escalar $u$ da equação do calor $\partial_tu=\nabla^2u+f$ em $\Omega=[0,1)\times[0,2)$, com contorno periódico, $u(0,x,y)=0$ e $f=5\pi^2\sin(2\pi x)\cos(\pi y)$. A solução estacionária de referência é $u_{\mathrm{ex}}=\sin(2\pi x)\cos(\pi y)$; a solução transiente analítica e sua derivação estão na [[docs/monografia/etapas/04-equacao-do-calor|nota da etapa 4]]. Nesta etapa, $u$ é um escalar e não a velocidade horizontal do escoamento.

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

[DECISÃO DE IMPLEMENTAÇÃO] Os três resultados permanecem na posição de $f_{i,j}$. A derivação e a ordem de truncamento dessas diferenças estão na seção 2.3.

[DECISÃO DE IMPLEMENTAÇÃO] Para a equação do calor da etapa 4, $u^n_{i,j}$ representa o campo escalar em $(x_i^c,y_j^m)$ no instante $t_n=n\Delta t$. Reutilizar o Laplaciano escalar acima e a fonte $f_{i,j}=5\pi^2\sin(2\pi x_i^c)\cos(\pi y_j^m)$ no esquema explícito

$$
u^{n+1}_{i,j}=u^n_{i,j}+\Delta t\bigl[(\Delta_hu^n)_{i,j}+f_{i,j}\bigr],
\qquad u^0_{i,j}=0.
$$

[DECISÃO DE IMPLEMENTAÇÃO] A atualização usa somente valores de $u^n$ no lado direito e calcula todo o novo campo antes da substituição. A fundamentação do esquema e de sua estabilidade está nas seções [[docs/monografia/capitulos/02-fundamentacao#2.4 Discretização espacial e temporal|2.4]] e [[docs/monografia/capitulos/02-fundamentacao#2.7 Estabilidade e condição CFL|2.7]]; a [[docs/monografia/etapas/04-equacao-do-calor#4.2 — Discretização por Euler explícito|nota da microetapa 4.2]] conserva o pseudocódigo. Para o Exercício 12.2, $N_x=20$, $N_y=50$, $\Delta x=0{,}05$, $\Delta y=0{,}04$ e $c_{\mathrm{fl}}=1$ dão $\Delta t=1/[2(1/\Delta x^2+1/\Delta y^2)]=1/2050$. O passo permanecerá constante durante a simulação.

[DECISÃO DE IMPLEMENTAÇÃO] Para os campos escalonados da seção 3.2, avaliar o gradiente de $p$ nas faces, a divergência no centro e a componente da vorticidade perpendicular ao plano nos vértices:

$$
\begin{aligned}
(G_xp)_{i,j}&=\frac{p_{i,j}-p_{i-1,j}}{\Delta x},
& (G_yp)_{i,j}&=\frac{p_{i,j}-p_{i,j-1}}{\Delta y}.
\end{aligned}
$$

[DECISÃO DE IMPLEMENTAÇÃO] $(G_xp)_{i,j}$ é calculado na face de $u$ e $(G_yp)_{i,j}$ na face de $v$, entre centros de células vizinhas.

$$
\boxed{
\operatorname{div}_h(u,v)_{i,j}
=
\frac{u(i+1,j)-u(i,j)}{\Delta x}
+
\frac{v(i,j+1)-v(i,j)}{\Delta y}
}
$$

[DECISÃO DE IMPLEMENTAÇÃO] $\operatorname{div}_h(u,v)_{i,j}$ é calculada no centro da célula a partir dos valores nas faces opostas.

$$
\omega_{i,j}=\frac{v(i,j)-v(i-1,j)}{\Delta x}
-\frac{u(i,j)-u(i,j-1)}{\Delta y}.
$$

[DECISÃO DE IMPLEMENTAÇÃO] $\omega_{i,j}$ é calculada no vértice da célula.

[DECISÃO DE IMPLEMENTAÇÃO] Com os índices e espaçamentos adotados, esses estênceis satisfazem $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$. A identidade e os operadores foram verificados nos casos registrados na seção 3.6. A fundamentação das aproximações espaciais está nas seções 2.3–2.4.

## 3.4 Implementação de referência em Python

### Malha periódica

[DECISÃO DE IMPLEMENTAÇÃO] A função `create_grid(lx, ly, nx, ny)`, em `src/python/grid.py`, recebe comprimentos positivos e finitos e números inteiros de células maiores ou iguais a três. Retorna os espaçamentos e os vetores unidimensionais das coordenadas primárias e secundárias, sem repetir os extremos periódicos. Os pares `p`, `u` e `v` associam os vetores dos eixos às posições escalonadas da seção 3.2; cada campo correspondente terá forma $(N_x,N_y)$. A função `periodic_index(index, n)` reduz um índice inteiro módulo o número de posições distintas da direção. As funções não calculam derivadas nem armazenam campos físicos.

### Operadores escalares periódicos

[DECISÃO DE IMPLEMENTAÇÃO] Em `src/python/operators.py`, `derivative_x` e `derivative_y` aplicam diferenças centrais de primeira derivada nos eixos 0 e 1, respectivamente; `laplacian` soma as segundas diferenças centrais nas duas direções. As três funções recebem um campo escalar de forma $(N_x,N_y)$ e a malha criada por `create_grid`. `np.roll` obtém os vizinhos com retorno periódico nas bordas, de acordo com os índices da seção 3.2. A entrada é convertida para `float64`, e formas incompatíveis são rejeitadas. Os resultados têm a mesma posição e forma do campo recebido.

### Equação do calor por Euler explícito

[DECISÃO DE IMPLEMENTAÇÃO] Em `src/python/heat_explicit.py`, `stable_time_step(grid, cfl)` calcula $\Delta t=c_{\mathrm{fl}}/[2(1/\Delta x^2+1/\Delta y^2)]$, com $0<c_{\mathrm{fl}}\leq1$. `heat_step(u, source, grid, dt)` aplica a fórmula da seção 3.3 usando `laplacian(u, grid)`, sem modificar o campo nem a fonte recebidos. As entradas devem ter forma $(N_x,N_y)$, valores finitos e um passo positivo dentro do limite estável. Os cálculos usam `float64`; a criação da fonte e a avaliação de erros ficam fora do módulo numérico.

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

[DECISÃO DE IMPLEMENTAÇÃO] Antes do código da microetapa 4.4, foram fixados na [[docs/monografia/etapas/04-equacao-do-calor#4.4 — Implementação Python: critérios definidos antes do código|nota da etapa 4]] os critérios para o passo $\Delta t=1/2050$, a primeira atualização a partir de zero e dez passos comparados com a amplitude discreta analítica do modo senoidal. Também foram exigidas entradas preservadas, rejeição de formas e valores inválidos e regressão dos testes anteriores. Os quatro testes específicos e os 30 testes totais passaram em 2026-11-19.

[DECISÃO DE IMPLEMENTAÇÃO] Na microetapa 4.5, `experiments/calor/valida_calor_explicit.py` usa o caso periódico de Danaila et al. (2007, seção 12.8.2). Após 100 passos, compara o campo com a solução analítica transiente no mesmo tempo simulado. A evolução prossegue até $\varepsilon_n<10^{-6}$, limitada a 1000 passos; a solução final é comparada com o estado estacionário contínuo e com o equilíbrio da equação discreta. Os limites de erro e os resultados estão na [[experiments/calor/resultado-validacao-explicito|validação experimental]].

[DECISÃO DE IMPLEMENTAÇÃO] No complemento visual da etapa 4, o mesmo laço guarda um valor de $\varepsilon_n$ por atualização. `scripts/plot_heat_validation.py` recebe os campos e o histórico do experimento e gera dois PNGs: um sobrepõe os isocontornos em níveis iguais sobre um degradê do campo analítico; o outro mostra a convergência em eixo vertical logarítmico. A visualização fica separada de `src/python/heat_explicit.py`; os arquivos gerados vão para `figures/`. A configuração e os critérios estão no [[experiments/calor/resultado-figura-12-4|registro das figuras]].

[DECISÃO DE IMPLEMENTAÇÃO] Para a etapa 3, foram definidos campos periódicos analíticos no domínio unitário, como $f(x,y)=\sin(2\pi x)\sin(2\pi y)$, amostrados nas posições de cada variável. Comparar derivadas escalares, gradiente, divergência e vorticidade com as expressões analíticas avaliadas nas mesmas posições. Validar também campo constante, vizinhos nas bordas e nos cantos, formas dos arrays e a identidade $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$. Os tamanhos, métricas e limites de aceite estão na [[docs/monografia/etapas/03-malha-e-operadores#Critério de aceite definido antes da implementação|nota da etapa 3]]. As medições dos operadores escalares e escalonados estão nos registros das [[experiments/operadores/resultado-validacao-escalares|microetapas 3.2]] e [[experiments/operadores/resultado-validacao-escalonados|3.3]].

Para cada caso, registrar solução de referência, entradas, métrica e critério de aceite. No caso do Thomas, o script monta $A$ pelas três diagonais, escolhe uma solução conhecida $x_{\mathrm{ref}}$, calcula $d=A x_{\mathrm{ref}}$, compara com `numpy.linalg.solve` e calcula o resíduo. O caso de quatro incógnitas foi executado com tolerância absoluta de $10^{-12}$ para as três normas; os valores observados constam do [[experiments/tomas/resultado-validacao|registro experimental]]. Testes separados verificam $n=1$, dimensões incompatíveis e pivôs nulos nas posições inicial, intermediária e final.

Para o Thomas periódico, `experiments/tomas/valida_thomas_periodico.py` monta explicitamente os dois elementos dos cantos de uma matriz de quatro incógnitas, define $x_{\mathrm{ref}}=[1,2,3,4]$ e calcula $d=Ax_{\mathrm{ref}}$. O critério, definido antes da execução, exige valores finitos e não superiores a $10^{-12}$ para $\|x-x_{\mathrm{ref}}\|_2$, $\|x-x_{\mathrm{ref}}\|_2/\|x_{\mathrm{ref}}\|_2$, $\|Ax-d\|_2$ e $\|x-x_{\mathrm{NumPy}}\|_2$. Os valores observados estão no [[experiments/tomas/resultado-validacao-periodico|registro experimental da etapa 2]]. Testes separados verificam também o sistema mínimo com cantos diferentes, entradas inválidas, denominador nulo e falha de pivô na matriz auxiliar.

## 3.7 Refinamento de malha

[DECISÃO DE IMPLEMENTAÇÃO] Para validar os operadores espaciais da etapa 3, foram usadas malhas periódicas uniformes de $16\times16$, $32\times32$ e $64\times64$ no mesmo domínio unitário. Em cada refinamento, $\Delta x$ e $\Delta y$ foram reduzidos à metade. O campo analítico $f(x,y)=\sin(2\pi x)\sin(2\pi y)$ foi amostrado novamente nas posições de $p$, $u$ e $v$ de cada malha, e cada resultado numérico foi comparado com sua derivada analítica na posição de saída. O experimento é exclusivamente espacial: não há passo de tempo. As métricas e o cálculo da ordem estão na seção 3.8; os valores observados, na [[experiments/operadores/resultado-validacao-etapa-3|síntese da etapa 3]].

[DECISÃO DE IMPLEMENTAÇÃO] Na etapa 4.6, o calor foi avançado nas malhas periódicas independentes $20\times50$, $40\times100$ e $80\times200$, no mesmo domínio e com $c_{\mathrm{fl}}=1$. Para o alvo $t_*=0{,}05$, foram feitos $n=\lceil t_*/\Delta t\rceil$ passos. Cada campo foi comparado com a solução transiente analítica no seu tempo efetivo $t_n=n\Delta t$. O experimento reutiliza `heat_step` e `stable_time_step`; a configuração, os critérios prévios e os resultados estão no [[experiments/calor/resultado-refinamento|registro de refinamento]].

## 3.8 Métricas de erro, convergência e desempenho

[DECISÃO DE IMPLEMENTAÇÃO] Para um erro espacial $e_{i,j}$ da etapa 3 em um campo com $N_xN_y$ posições, usar $L_2=\sqrt{\sum_{i,j}e_{i,j}^2/(N_xN_y)}$, a norma discreta normalizada ou RMS, e $L_\infty=\max_{i,j}|e_{i,j}|$. Medir cada componente de um operador vetorial separadamente. Em malhas com ambos os espaçamentos reduzidos à metade, estimar a ordem por $p=\log_2(E_h/E_{h/2})$ para cada norma com erros não nulos. Os valores observados estão nos registros dos [[experiments/operadores/resultado-validacao-escalares|operadores escalares]] e [[experiments/operadores/resultado-validacao-escalonados|escalonados]]; fórmulas de tempo e desempenho serão acrescentadas nas etapas correspondentes.

[DECISÃO DE IMPLEMENTAÇÃO] Na etapa 4.5, manter as mesmas normas $L_2$ discreta normalizada e $L_\infty$ para os erros contra as referências analíticas. O critério de parada usa outra medida: $\varepsilon_n=[\Delta x\Delta y\sum_{i,j}(u^{n+1}_{i,j}-u^n_{i,j})^2]^{1/2}$, aproximação da norma integral empregada por Danaila et al. (2007, equação (12.78)). No domínio de área 2, $\varepsilon_n$ é $\sqrt{2}$ vezes o RMS da mudança entre passos. Registrar o tempo simulado $t_n=n\Delta t$ e o número de passos separadamente do erro da solução.

[DECISÃO DE IMPLEMENTAÇÃO] No refinamento do calor, calcular $p=\log_2(E_h/E_{h/2})$ separadamente para $L_2$ normalizado e $L_\infty$, nas duas transições com espaçamentos divididos por dois. Contar $N_xN_yn$ atualizações de célula como indicador reproduzível do custo do avanço. A ordem observada combina os erros espacial e temporal porque $\Delta t\propto h^2$; o indicador de custo não é tempo de execução nem memória consumida.

[DECISÃO DE IMPLEMENTAÇÃO] Na figura da etapa 4, informar também o erro $E_{L_2}=[\Delta x\Delta y\sum_{i,j}(u_{i,j}-u_{\mathrm{ex},i,j})^2]^{1/2}$ solicitado para a comparação estacionária. Como $L_xL_y=2$, esse valor é $\sqrt{2}$ vezes o $L_2$ normalizado informado nas validações anteriores. O erro máximo mantém a mesma definição.

## 3.9 Ambiente computacional dos testes

[RESULTADO EXPERIMENTAL] Os registros das etapas 3 e 4 foram produzidos com Python 3.10.11 e NumPy 2.2.6, conforme os comandos e resultados em [[experiments/operadores/resultado-validacao-etapa-3|experiments/operadores/]] e [[experiments/calor/resultado-refinamento|experiments/calor/]]. Hardware, compilador e opções de compilação serão registrados antes dos experimentos de desempenho e da comparação com Fortran; nenhum tempo de parede ou consumo de memória foi medido nessas etapas.
