# Etapa 9 — Kelvin–Helmholtz, microetapa 9.3

## Fundamentação antes da implementação

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, equações 12.62–12.64, definem um jato bidimensional com perfil hiperbólico e perturbação senoidal longitudinal. A formulação aqui empregada é a das equações transcritas no enunciado desta microetapa. A evolução temporal pertence à microetapa 9.4.

[DERIVAÇÃO] No domínio periódico $[0,L_x)\times[0,L_y)$, o campo original é $u^*(x,y)=u_1(y)[1+u_2(x)]$, $v^*(x,y)=0$, com

$$
u_1(y)=\frac{U_0}{2}\left[1+\tanh\left(\frac{P_j}{2}\left(1-\frac{|L_y/2-y|}{R_j}\right)\right)\right],
\qquad u_2(x)=A_x\sin\left(\frac{2\pi x}{\lambda_x}\right).
$$

[DECISÃO DE IMPLEMENTAÇÃO] A malha de `create_grid` armazena apenas $N_xN_y$ pontos independentes: $u^*$ em $(x_i^c,y_j^m)$ e $v^*$ em $(x_i^m,y_j^c)$, ambos com forma $(N_x,N_y)$ e precisão dupla. Os casos do livro com 65 pontos primários por eixo correspondem a 64 células por eixo nesta convenção. A compatibilidade periódica longitudinal exige $L_x/\lambda_x$ inteiro; os dois casos de referência satisfazem essa condição. No eixo transversal, o perfil tem valores coincidentes nas duas bordas, mas sua extensão periódica apresenta uma pequena descontinuidade de derivada devido à forma com valor absoluto. Isso delimita o alcance da periodicidade analítica.

[DERIVAÇÃO] A divergência original na célula é $D_h\mathbf u^*=(u^*_{i+1,j}-u^*_{i,j})/\Delta x$. Para obter velocidades discretamente incompressíveis, resolver $\Delta_h\psi=D_h\mathbf u^*$, usar o gradiente escalonado $G_h\psi$ e definir $\mathbf u_0=\mathbf u^*-G_h\psi$. Como $D_hG_h=\Delta_h$ para os operadores existentes, $D_h\mathbf u_0$ se anula até o erro numérico. A soma periódica de cada componente de $G_h\psi$ é zero, portanto a projeção preserva as médias espaciais. O potencial tem média zero fixada pelo solver FFT2; ele não representa atualização de pressão.

[DECISÃO DE IMPLEMENTAÇÃO] Essa projeção prévia é uma adaptação metodológica do TCC para alimentar o solver já validado, que exige velocidade inicial solenoidal. Não há passo temporal, Reynolds ou CFL na inicialização. `src/python/initial_conditions.py` conterá as três funções de construção e a projeção; os operadores e o solver de Poisson existentes serão reutilizados.

## Validação definida antes do código

[DECISÃO DE IMPLEMENTAÇÃO] Em ambos os casos de $64\times64$ células, $L_x=2$, $L_y=1$, $U_0=1$, $P_j=20$, $R_j=0{,}25$, $A_x=0{,}5$ e $\lambda_x=1$ ou $0{,}5$, exigir campos finitos em `float64`, divergência original igual à diferença longitudinal esperada, divergência projetada máxima inferior a $10^{-12}$, médias preservadas até erro de arredondamento e entradas inalteradas. Testar também perfil, valores analíticos, periodicidade das amostras, caso sem perturbação e malha retangular. Os 173 testes anteriores devem permanecer aprovados.

[INTERPRETAÇÃO] O critério verifica apenas a preparação espacial do estado inicial; não estabelece estabilidade, evolução da instabilidade nem fidelidade física do escoamento em tempos posteriores.

## Microetapa 9.4 — Caso 1: formulação e critérios antes do código

[FONTE] Danaila et al., capítulo 12: seção 12.5 e equação 12.58 (p. 264), vorticidade das equações 12.59–12.60 (p. 265), condição inicial das equações 12.62–12.64 (p. 266), Exercício 12.6 (pp. 275–276) e Figura 12.5 (p. 280). A coluna esquerda da figura mostra vorticidade em $t=0{,}15$, $0{,}45$ e $1{,}05$ para $\lambda_x/L_x=0{,}5$.

[DECISÃO DE IMPLEMENTAÇÃO] Usar o caso 1 em $[0,2)\times[0,1)$, $64\times64$ células, $Re=1000$, CFL de referência $0{,}2$, $U_0=1$, $P_j=20$, $R_j=0{,}25$, $A_x=0{,}5$ e $\lambda_x=1$. A pressão inicial será nula e de média zero; o potencial da projeção inicial não será tratado como pressão. O solver validado inicia o histórico convectivo como `None` e usa Euler para a contribuição convectiva do primeiro passo antes de AB2. A força externa é nula no solver existente.

[DERIVAÇÃO] O limite advectivo inicial é $\Delta t_{\rm CFL}=0{,}2/[\max|u_0|/\Delta x+\max|v_0|/\Delta y]$, a mesma escala conservadora registrada por `_diagnostics` do solver. Como as velocidades ocupam faces distintas, a soma de máximos é uma cota para qualquer soma local. Definir $m=\lceil0{,}15/\Delta t_{\rm CFL}\rceil$ e $\Delta t=0{,}15/m$ constante; então os índices $0,m,3m,7m$ correspondem aos tempos solicitados. Se o CFL medido exceder $0{,}2$ além do arredondamento, executar novamente com $m$ maior e registrar ambas as tentativas. Não variar o passo dentro de uma execução AB2.

[DERIVAÇÃO] A vorticidade nos vértices é $\omega_{i,j}=(v_{i,j}-v_{i-1,j})/\Delta x-(u_{i,j}-u_{i,j-1})/\Delta y$. A divergência RMS é $[\operatorname{média}((D_h\mathbf u)^2)]^{1/2}$. Energia e enstrofia médias são, respectivamente, $\operatorname{média}(u^2+v^2)/2$ e $\operatorname{média}(\omega^2)/2$. O módulo máximo da velocidade para diagnóstico visual será calculado após interpolar as duas componentes aos centros; o CFL continuará usando as componentes nas faces, conforme o solver.

[DECISÃO DE IMPLEMENTAÇÃO] Antes da execução completa, fixar: divergência inicial e durante o avanço abaixo de $10^{-10}$; CFL máximo até $0{,}2$ com margem relativa de $10^{-12}$ para arredondamento; desvio máximo de cada velocidade média até $10^{-10}$; campos e diagnósticos finitos; quatro instantes retidos dentro de $10^{-12}$ dos solicitados; 187 testes anteriores aprovados e novos testes aprovados. Esses limites são de triagem numérica para este caso, não prova de convergência. A avaliação física será qualitativa e separada.

[DECISÃO DE IMPLEMENTAÇÃO] Guardar diagnósticos escalares em cada passo e apenas os quatro campos solicitados em NPZ. Gerar PNGs com a mesma escala de vorticidade, eixos físicos e extensão periódica apenas para visualização. A evolução temporal usa `solve_navier_stokes(..., n_steps=0)`, `prepare_navier_stokes` e `advance_step`, como no ensaio Taylor–Green, sem duplicar o solver.

## Checkpoint da microetapa 9.4

[RESULTADO EXPERIMENTAL] A execução definitiva usou $420$ passos de $\Delta t=0{,}0025$, alcançou $t=1{,}0499999999999887$, teve CFL máximo $0{,}19636065242153378$ e divergência máxima $1{,}4921397450962104\times10^{-13}$. A primeira tentativa de 38 passos por intervalo atingiu CFL $0{,}3100326247733209$; por isso, a trajetória completa foi repetida com 60 passos por intervalo. Um GIF adicional percorre $t=0$ a $1{,}05$ em 71 quadros calculados. A regressão final aprovou 197 testes. O [registro experimental](../../../experiments/solver/registros/resultado-kelvin-helmholtz-caso1.md) contém tabelas, arquivos exportados e figuras.

[INTERPRETAÇÃO] As duas camadas de cisalhamento se deformam e formam núcleos enrolados até $t=1{,}05$, em acordo qualitativo com a coluna de vorticidade da Figura 12.5. A comparação não mede erro nem demonstra convergência.

## Microetapa 9.5 — Caso 2: formulação e critérios antes do código

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, equação 12.58 (p. 264), equações 12.59–12.60 (p. 265), equações 12.62–12.64 (p. 266), Exercício 12.6 (p. 276), seção 12.9 (p. 279) e Figura 12.6 (p. 281). O segundo caso do exercício usa CFL de referência $0{,}1$ e $\lambda_x/L_x=0{,}25$. A legenda da Figura 12.6 diz “Run case 1”, embora indique $\lambda_x/L_x=0{,}25$; essa razão corresponde ao caso 2 do exercício. Serão comparadas apenas as imagens de vorticidade em $t=0{,}15$, $0{,}45$ e $0{,}875$. O escalar passivo com $Pe=1000$ permanece fora do escopo.

[DERIVAÇÃO] Em $[0,2)\times[0,1)$ com $64\times64$ células periódicas independentes, $\Delta x=0{,}03125$ e $\Delta y=0{,}015625$. Com $Re=1000$, $\nu=0{,}001$. A condição inicial conserva $U_0=1$, $P_j=20$, $R_j=0{,}25$ e $A_x=0{,}5$, mas usa $\lambda_x=0{,}5$. Logo, $L_x/\lambda_x=4$ ondas iniciais. A vorticidade nos vértices continua $\omega_{i,j}=(v_{i,j}-v_{i-1,j})/\Delta x-(u_{i,j}-u_{i,j-1})/\Delta y$.

[DERIVAÇÃO] O passo inicial usa $R=\max|u_0|/\Delta x+\max|v_0|/\Delta y$ e $\Delta t_{\rm CFL}=0{,}1/R$. Essa soma dos máximos globais é uma estimativa conservadora da expressão da equação 12.58 baseada no máximo local da soma; ela mantém a definição de CFL já empregada no caso 1 e pelo solver. Escolher $m=\lceil0{,}025/\Delta t_{\rm CFL}\rceil$ e $\Delta t=0{,}025/m$ constante. Os passos $0$, $6m$, $18m$ e $35m$ atingem $t=0$, $0{,}15$, $0{,}45$ e $0{,}875$. Se o CFL medido exceder $0{,}1(1+10^{-12})$, repetir toda a trajetória com $m$ maior; não alterar $\Delta t$ durante AB2.

[DECISÃO DE IMPLEMENTAÇÃO] Reutilizar a projeção inicial com Poisson FFT2, mantendo $p_0=0$ em vez de usar seu potencial como pressão. O solver existente inicia a contribuição convectiva com Euler e usa AB2 após o primeiro passo. Isolar preparação, avanço, diagnósticos, exportação e visualização comuns aos dois casos em um módulo de experimento parametrizado, preservando a interface pública do caso 1 e seus arquivos já produzidos. Validar explicitamente a finitude de $u$, $v$ e $p$ a cada passo.

[DECISÃO DE IMPLEMENTAÇÃO] Antes da execução definitiva, exigir divergência inicial projetada inferior a $10^{-12}$, divergência durante a integração inferior a $10^{-10}$, CFL máximo até $0{,}1(1+10^{-12})$, desvio de cada média de velocidade inferior a $10^{-10}$, campos e diagnósticos finitos, passo constante e tempos de saída com erro absoluto inferior a $10^{-12}$. Comparar a partida da infraestrutura com um passo direto do solver e manter a regressão do caso 1. A comparação com a Figura 12.6 e entre os casos será qualitativa; não há campo numérico de referência para medir erro nem uma sequência de malhas para concluir convergência.

## Checkpoint da microetapa 9.5

[RESULTADO EXPERIMENTAL] A regressão inicial aprovou 197 testes. A infraestrutura compartilhada reproduziu exatamente os campos $u$, $v$, $p$ e $\omega$ dos quatro instantâneos já exportados do caso 1, sem regravá-los. A regressão final aprovou 204 testes. No caso 2, a tentativa com 13 passos por intervalo-base atingiu CFL $0{,}11646482851647845$; a execução repetida com 17 passos, $595$ passos totais e $\Delta t=0{,}0014705882352941176$ terminou em $t=0{,}8749999999999972$. O CFL máximo foi $0{,}08906024818436427$ e a divergência máxima $1{,}7053025658242404\times10^{-13}$. O [registro experimental](../../../experiments/solver/registros/resultado-kelvin-helmholtz-caso2.md) contém os campos, diagnósticos, figuras e a comparação com o caso 1.

[INTERPRETAÇÃO] As quatro perturbações longitudinais do caso 2 evoluem em quatro estruturas por camada, compatíveis qualitativamente com a coluna de vorticidade da Figura 12.6. A comparação entre os casos foi feita somente em $t=0$, $0{,}15$ e $0{,}45$. Não há erro quantitativo contra a figura nem evidência de convergência.

## Complemento: escalar passivo nos casos 1 e 2

[DECISÃO DE IMPLEMENTAÇÃO] A condição inicial do escalar é o perfil analítico de $u$ avaliado nos centros, conforme o Exercício 12.6 de Danaila et al. (cap. 12, p. 276). As saídas completas estão em [caso 1](../../../experiments/solver/resultados/caso1_kelvin_helmholtz/) e [caso 2](../../../experiments/solver/resultados/caso2_kelvin_helmholtz/), preservando os resultados anteriores sem escalar.

[RESULTADO EXPERIMENTAL] Os snapshots hidrodinâmicos são idênticos aos antigos em ambos os casos. As derivas máximas de massa foram $2{,}22\times10^{-16}$ e $1{,}11\times10^{-16}$. O esquema centrado produziu extremos negativos de $-0{,}063869$ no caso 1 e $-0{,}000421$ no caso 2; os valores foram registrados sem clipping. Os [painéis de duas colunas](../../../experiments/solver/registros/comparacao-casos-completos.md) dão a comparação qualitativa com as Figuras 12.5 e 12.6.
