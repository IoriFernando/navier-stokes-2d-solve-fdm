# Etapa 9 — Dipolo de vórtices

## Microetapas 9.6 e 9.7 — Fundamentação e condição inicial

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.7, equações 12.65–12.66 e Figura 12.3 (p. 267), Exercício 12.6 (p. 276) e discussão da seção 12.9 (p. 279). As Figuras 12.7–12.8 (pp. 282–283) ilustram a evolução posterior, fora do escopo da microetapa 9.7.

[FONTE] O vórtice isolado usa a função corrente $\psi=\psi_0\exp(-r^2/l_v^2)$, com $r^2=(x-x_v)^2+(y-y_v)^2$. Pela convenção do livro, $u=\partial_y\psi=-2(y-y_v)\psi/l_v^2$ e $v=-\partial_x\psi=2(x-x_v)\psi/l_v^2$. O exercício fixa $l_v=0{,}4\sqrt{2}\min(x_v,y_v,L_x-x_v,L_y-y_v)$.

[DERIVAÇÃO] A vorticidade contínua de referência é $\omega=\partial_xv-\partial_yu=4\psi(1-r^2/l_v^2)/l_v^2$. No centro, $\omega=4\psi_0/l_v^2$. A soma de dois vórtices com intensidades opostas e centros $(0{,}25,0{,}55)$ e $(0{,}25,0{,}45)$ induz velocidade horizontal positiva entre eles. A simetria espelhada em $x=0{,}5$, com sinais trocados, induz velocidade negativa no segundo dipolo.

[DECISÃO DE IMPLEMENTAÇÃO] Os casos 3 e 4 usam $[0,1)^2$ com $64\times64$ células independentes, $\psi_0=0{,}01$ e separação vertical de $0{,}1$. Cada centro tem $l_v=0{,}14142135623730953$. O segundo dipolo do caso 4 tem centros $(0{,}75,0{,}55)$ e $(0{,}75,0{,}45)$ e sinais invertidos. O exercício pede um dipolo oposto, mas não fixa esses dois centros. A referência contém aparentes lapsos editoriais: na p. 268, a descrição genérica usa $L_y\pm a$, enquanto o exercício usa $L_y/2\pm0{,}05$; na p. 276, aparece $L_z$ onde o comprimento horizontal é $L_x$. Nesta implementação prevalecem os parâmetros explícitos do exercício.

[DECISÃO DE IMPLEMENTAÇÃO] `src/python/initial_conditions.py` amostra $u$ nas faces $(x_i,y_{j+1/2})$ e $v$ nas faces $(x_{i+1/2},y_j)$, soma as contribuições em `float64` e preserva os campos originais. A vorticidade discreta existente ocupa os vértices $(x_i,y_j)$. A função gaussiana contínua não é estritamente periódica e sua amostragem não impõe divergência discreta nula. A projeção inicial existente resolve $\Delta_h\phi=D_h(u^*,v^*)$ por FFT2 e retorna $(u^*-G_x\phi,v^*-G_y\phi)$, sem passo temporal nem mudança de pressão. $\phi$ é o potencial de correção, distinto da função corrente $\psi$. Não são usadas imagens periódicas, truncamentos ou velocidades de parede.

[DECISÃO DE IMPLEMENTAÇÃO] Antes dos testes, fixam-se os critérios: divergência máxima projetada menor que $10^{-12}$ em ambos os casos, variação absoluta de cada média de velocidade menor que $10^{-10}$, campos finitos `float64`, soma independente das contribuições e preservação dos campos originais. Para o vórtice isolado, comparar a vorticidade discreta e a expressão analítica numa região interior; ao passar de $32^2$ para $64^2$, exigir redução do erro RMS por fator inferior a $0{,}5$, coerente com o truncamento de segunda ordem.

[LIMITAÇÃO] A projeção torna o campo discreto solenoidal, mas não torna a gaussiana original uma extensão periódica suave. A construção não é uma solução inicial rigorosa das equações de Navier–Stokes, como observa o capítulo. Esta microetapa valida apenas $t=0$; propagação e colisão exigem integração temporal posterior. $Re=1000$, CFL de referência $0{,}4$ e $Pe=1000$ são parâmetros das simulações futuras; o escalar passivo não é construído aqui.

## Checkpoint 9.7

[RESULTADO EXPERIMENTAL] A regressão inicial aprovou 204 testes. A microetapa acrescentou 12 testes, e a regressão final aprovou 216/216. A divergência máxima após a projeção foi $8{,}1878948066\times10^{-16}$ no caso 3 e $1{,}1102230246\times10^{-15}$ no caso 4. A razão dos erros RMS interiores de vorticidade entre $64^2$ e $32^2$ foi $0{,}2554606635$, abaixo do limite prévio de $0{,}5$. Os dados completos e seis figuras estão no [registro experimental](../../../experiments/solver/registros/resultado-validacao-vortex-dipole.md).

**STATUS:** concluída para a condição inicial de $t=0$.

**IMPLEMENTADO:** escala, função corrente, velocidades gaussianas, superposição e casos 3 e 4.

**VALIDADO:** 216 testes aprovados; divergência projetada e médias dentro dos limites.

**EVIDÊNCIAS:** JSON, CSV, dois NPZ, seis PNGs e comparação analítica da vorticidade.

**METODOLOGIA:** seções 3.1, 3.3, 3.4 e 3.6.

**DECISÕES:** segundo dipolo espelhado e projeção inicial independente do tempo.

**PENDÊNCIAS:** revisão dos resultados pelo autor; propagação e colisão ainda não simuladas.

**PRÓXIMO PASSO:** microetapa 9.8 — Simulação do caso 3: propagação do dipolo de vórtices, após revisão.

## Microetapa 9.8 — Formulação e critérios anteriores à execução

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12: condição CFL na equação 12.58 (p. 264), vorticidade nas equações 12.59–12.60 (p. 265), vórtice gaussiano nas equações 12.65–12.66 (p. 267), parâmetros do caso 3 no Exercício 12.6 (p. 276), interpretação na seção 12.9 (p. 279) e evolução na coluna esquerda da Figura 12.7 (p. 282). Os instantes impressos são 0,070822, 0,92068 e 2,0538. A coluna direita é o escalar passivo, fora deste ensaio.

[DERIVAÇÃO] Em $[0,1)^2$ periódico, $Re=1000$ e força nula, o campo projetado de 9.7 inicia a equação de momento incompressível. A vorticidade avaliada nos vértices é $\omega_{ij}=(v_{ij}-v_{i-1,j})/\Delta x-(u_{ij}-u_{i,j-1})/\Delta y$. A taxa advectiva conservadora $R=\max|u|/\Delta x+\max|v|/\Delta y$ define $\Delta t_{CFL}=0,4/R_0$. Com $N=\lceil2,0538/\Delta t_{CFL}\rceil$ e $\Delta t=2,0538/N$, o avanço mantém o passo constante exigido pelo histórico AB2. Se $\Delta t R$ exceder $0,4(1+10^{-12})$ em qualquer instante, a trajetória inteira é recalculada com $N$ maior.

[DECISÃO DE IMPLEMENTAÇÃO] A pressão inicia em zero. O passo mais próximo de cada instante impresso define o snapshot; registrar tanto o tempo solicitado quanto o efetivo, sem interpolar os campos. Selecionar até 80 estados reais, inclusive os extremos, para o GIF. Identificar os núcleos pelos extremos positivo e negativo de $\omega_h$; calcular o centro pela menor distância periódica entre eles e desenrolar temporalmente sua posição para medir deslocamento. Os extremos têm resolução de uma célula e podem deixar de representar os centros físicos se a estrutura se deformar.

[DECISÃO DE IMPLEMENTAÇÃO] Antes da execução, fixar: divergência inicial $<10^{-12}$, divergência em toda a trajetória $<10^{-10}$, deriva absoluta de cada média $<10^{-10}$, campos finitos, CFL $\leq0,4(1+10^{-12})$ e erro de tempo dos extremos $<10^{-12}$. Cada instante intermediário deve diferir do solicitado por no máximo $\Delta t/2+10^{-12}$. Exigir campos finais distintos dos iniciais acima do ruído numérico, dipolo com extremos de sinais opostos e deslocamento horizontal positivo maior que $\Delta x$. A compatibilidade visual com a Figura 12.7 será avaliada separadamente dos critérios numéricos.

[LIMITAÇÃO] Uma figura impressa não fornece solução de referência quantitativa. A aproximação gaussiana inicial não é extensão periódica rigorosamente suave, e não há simulação do escalar passivo nem estudo de convergência nesta microetapa.

## Checkpoint 9.8

[RESULTADO EXPERIMENTAL] A regressão inicial aprovou 216 testes. O caso 3 avançou 40 passos constantes de $\Delta t=0{,}051345$, com CFL máximo $0{,}3990886710$ e divergência máxima $9{,}9920\times10^{-16}$. Os quatro snapshots e os 41 quadros calculados foram exportados. A posição horizontal discreta do centro passou de $0{,}25$ para $0{,}28125$; o deslocamento $0{,}03125$ é resolvível, porém bem menor que o avanço visual da Figura 12.7. Os [dados e a avaliação](../../../experiments/solver/registros/resultado-vortex-dipole-caso3.md) detalham a comparação.

[INTERPRETAÇÃO] Há propagação mensurável para a direita, dois núcleos opostos identificáveis e decaimento da vorticidade. A concordância física com a figura é parcial; os critérios numéricos foram satisfeitos. Não atribuir a diferença a uma causa específica sem investigação adicional.

[RESULTADO EXPERIMENTAL] Duas checagens exploratórias, com 80 passos em $64^2$ e 81 passos em $128^2$, conservaram o deslocamento discreto de $0{,}03125$. A diferença visual não desapareceu com essas alterações isoladas; isso não constitui prova de convergência nem identifica sua causa.

**STATUS:** parcialmente validada quanto à reprodução física da Figura 12.7; implementação e validação numérica concluídas.

**IMPLEMENTADO:** integração do caso 3, diagnósticos por passo, trajetória periódica dos núcleos, snapshots, dados, 12 PNGs e GIF.

**VALIDADO:** 7 novos testes aprovados; regressão final 223/223 aprovada, preservando os 216 anteriores; limites de CFL, continuidade, médias e tempos cumpridos.

**EVIDÊNCIAS:** JSON, dois CSVs, dois NPZs, figuras e GIF com 41 estados reais.

**METODOLOGIA:** seções 3.1, 3.3, 3.4 e 3.6.

**DECISÕES:** passo constante, seleção do estado calculado mais próximo, reexecução completa se houver violação do CFL e desenrolamento periódico da posição central.

**PENDÊNCIAS:** investigar a diferença de deslocamento em relação à Figura 12.7 e revisar a interpretação física; sem comparação quantitativa ou estudo de convergência.

**PRÓXIMO PASSO:** revisão dos resultados desta microetapa antes da 9.9 — Simulação do caso 4: colisão frontal entre dois dipolos de vórtices.

## Investigação complementar da microetapa 9.8

[RESULTADO EXPERIMENTAL] A [auditoria complementar](../../../experiments/solver/registros/investigacao-dipolo-caso3.md) conferiu as equações gaussianas, $Re=1000$, $\nu=0{,}001$, os fatores do ADI, a convecção não nula, o histórico AB2 e o tempo acumulado. A velocidade analítica em $(0{,}25,0{,}5)$ foi $0{,}08824969025845952$. Os extremos iniciais de vorticidade estão em $y=0{,}578125$ e $0{,}421875$, onde a velocidade horizontal projetada interpolada é aproximadamente $0{,}02929671$. O deslocamento subcelular do centro foi $0{,}0290798074$ em $64^2/40$, $0{,}0290793154$ em $64^2/80$ e $0{,}0292189389$ em $128^2/81$.

[INTERPRETAÇÃO] O ajuste parabólico confirma o avanço pequeno, sem indicar erro relevante de quantização do rastreador. A consistência dos fatores e a comparação de refinamentos tampouco identificaram uma falha específica do solver. A reprodução da magnitude visual da Figura 12.7 continua parcial.

[LIMITAÇÃO] Os arquivos MATLAB originais citados pela editora não estavam no repositório nem puderam ser obtidos pelo endereço antigo ou pelo arquivo complementar durante esta investigação. O resultado pseudoespectral relatado pelo autor é contextual; seu código e seus campos não foram disponibilizados para comparação integral.

**CHECKPOINT COMPLEMENTAR 9.8:** validação numérica mantida; 225/225 testes aprovados, preservando os 223 anteriores; equações e fatores auditados consistentes; propagação qualitativa para a direita confirmada; magnitude visual da Figura 12.7 não reproduzida. Nenhum arquivo do solver nem resultado anterior foi alterado. A causa da discrepância permanece indeterminada.

## Investigação aprofundada da microetapa 9.8

[RESULTADO EXPERIMENTAL] A [investigação aprofundada](../../../experiments/solver/registros/investigacao-aprofundada-dipolo-caso3.md) mediu a Figura 12.7 pelos pixels da página 282 renderizada. O centro do dipolo avança $0{,}2858$ entre $t=0{,}070822$ e $t=2{,}0538$, em média $0{,}144$, ou seja, $1{,}65$ vez a velocidade máxima inicial do caso publicado, $0{,}0874$. Com o mesmo solver e $\psi_0=0{,}1$ como hipótese diagnóstica, o avanço entre esses quadros foi $0{,}2858$ em $64^2$ e $0{,}2843$ em $128^2$. Os instantes impressos equivalem a 10, 130 e 290 passos da equação 12.58 para $\psi_0=0{,}1$, compatível com `nprint=10` numa cópia de terceiros, sem procedência verificada, de `NSE_QNS.m`.

[INTERPRETAÇÃO] A Figura 12.7 é incompatível com $\psi_0=0{,}01$ nos instantes rotulados; seu deslocamento horizontal é reproduzido com intensidade efetiva dez vezes maior. A causa mais provável é uma inconsistência do livro entre o parâmetro impresso e o programa que gerou a figura. O caso 3 permanece com $\psi_0=0{,}01$.

**CHECKPOINT APROFUNDADO 9.8:** nenhum erro de implementação encontrado; 229/229 testes aprovados, preservando os 225 anteriores; discrepância com a Figura 12.7 explicada quantitativamente. Limitação: o código MATLAB oficial não foi auditado.

## Finalização experimental da microetapa 9.8

[DECISÃO DE IMPLEMENTAÇÃO] A condição inicial aceita intensidade positiva parametrizada, com padrão $\psi_0=0{,}01$ do Exercício 12.6. A simulação alternativa $\psi_0=0{,}1$ usa o mesmo solver, $64^2$, $Re=1000$ e CFL $0{,}4$, em diretório separado. Esse valor alternativo é hipótese experimental fortemente sustentada, não parâmetro explicitamente publicado pelos autores. O [registro final](../../../experiments/solver/registros/investigacao-dipolo-caso3.md#resultados-finais-das-duas-configurações) apresenta comandos, dados, critérios e limitações.

[RESULTADO EXPERIMENTAL] O ensaio publicado preservado tem 40 passos e deslocamento subcelular de $0{,}027874$ entre o primeiro e o terceiro quadro da Figura 12.7. A alternativa completou 400 passos até $t=2{,}0538$, com deslocamento subcelular $0{,}285748$, próximo dos $0{,}285867$ medidos na figura. CFL máximo $0{,}399089$, divergência máxima $7{,}11\times10^{-15}$ e deriva das médias $<3\times10^{-18}$ satisfazem os limites fixados. Foram gerados quatro snapshots, GIF de 80 estados, séries diagnósticas e gráficos comparativos de trajetória e vorticidade absoluta e normalizada.

[INTERPRETAÇÃO] A mudança de intensidade explica a diferença de deslocamento observada sem alteração do núcleo numérico. A concordância de uma métrica cinemática não demonstra equivalência integral dos campos nem identifica com certeza como foi gerada a figura impressa. A amplitude de $0{,}1$ permanece hipótese, e a implementação de referência do caso 3 continua em $0{,}01$.

**🟢 CHECKPOINT 9.8**

- **STATUS:** concluída para validação numérica do caso 3 e comparação experimental delimitada.
- **IMPLEMENTADO:** intensidade parametrizada, ensaio alternativo completo, quatro snapshots, GIF e comparação gráfica.
- **VALIDADO:** limites de CFL, divergência, médias e tempo; regressão final 231/231 testes aprovada.
- **EVIDÊNCIAS:** configuração, CSV, NPZ, PNGs e GIF alternativos (*arquivado*: `vortex_dipole_caso3_psi01/`) e [comparação JSON](../../../experiments/solver/resultados/caso3_dipolo/investigacao_comparacao_casos.json).
- **METODOLOGIA:** seções 3.1, 3.3, 3.4 e 3.6.
- **DECISÕES:** $0{,}01$ permanece padrão da condição inicial publicada; a saída padrão da simulação usa $0{,}1$ como hipótese experimental, em uma única pasta de resultados.
- **PENDÊNCIAS:** código MATLAB oficial e campos originais da Figura 12.7 indisponíveis para comparação integral.
- **PRÓXIMO PASSO:** microetapa 9.9 — Simulação do caso 4: colisão frontal entre dois dipolos de vórtices (não iniciada).

[DECISÃO DE IMPLEMENTAÇÃO] A pedido do autor, a antiga pasta de resultados `vortex_dipole_caso3/` foi removida após a comparação. As métricas históricas do parâmetro publicado permanecem documentadas, e o comparador reproduz esse ensaio em memória, sem gravar novamente os seus campos no projeto. A pasta `vortex_dipole_caso3_psi01/` é a única saída completa mantida para o caso 3.

## Complemento: escalar passivo nos casos 3 e 4

[DECISÃO DE IMPLEMENTAÇÃO] O Exercício 12.6 de Danaila et al. (cap. 12, p. 276) define uma faixa escalar central; na malha Python de $64^2$ foram usadas as colunas 21 a 41. A configuração publicada $\psi_0=\pm0{,}01$ e a hipótese $\pm0{,}1$ foram executadas em novas pastas completas, com vorticidade e escalar. A antiga pasta de 9.8 sem escalar continua removida conforme solicitação anterior; as novas saídas não a recriam.

[RESULTADO EXPERIMENTAL] Os casos 3A e 3B conservaram a massa do escalar com deriva máxima $5{,}55\times10^{-17}$. O [painel 3B](../../../experiments/solver/resultados/caso3_dipolo/figuras/figura_12_7.png) mostra a deformação da faixa em estrutura semelhante a um cogumelo. No caso 4A, não ocorreu colisão até $t=2{,}0538$; em 4B, os quatro núcleos aproximaram-se e reorganizaram-se, com propagação sobretudo vertical. A [comparação completa](../../../experiments/solver/registros/comparacao-casos-completos.md) registra as seis métricas e as oscilações do escalar.

**🟢 CHECKPOINT DOS CASOS 3 E 4:** quatro ensaios completos, 12 GIFs, continuidade e massa dentro dos limites; a configuração $0{,}1$ permanece hipótese experimental; concordância com as Figuras 12.7–12.8 apenas qualitativa para os campos. Regressão final 245/245. A microetapa 9.10 não foi iniciada.

> Nota da microetapa 9.10: os resultados foram reorganizados em uma pasta por caso ([README](../../../experiments/solver/resultados/README.md)). Os itens marcados como *arquivado* ficavam em `experiments/solver/resultados/resultados_anteriores_etapa09.zip`, apagado por decisão do autor em 09/12/2026 por ser redundante. Os dados numéricos, os painéis e os GIFs equivalentes permanecem nas pastas atuais; os PNGs antigos não foram mantidos.
