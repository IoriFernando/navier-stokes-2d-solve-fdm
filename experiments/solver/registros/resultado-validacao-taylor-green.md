# Microetapa 8.10 — Validação integrada com Taylor–Green

## Fundamentação e método

[FONTE] O esquema integrado segue Danaila et al., *An Introduction to Scientific Computing*, capítulo 12. O vórtice periódico bidimensional é um caso analítico complementar, descrito em [Fambri e Dumbser, seção 3.4.2](https://arxiv.org/pdf/1602.05806#page=22).

[DERIVAÇÃO] No quadrado periódico $[0,2\pi]^2$, com $a=\exp(-2t/Re)$, a velocidade é $(u,v)=a(\sin x\cos y,-\cos x\sin y)$ e a pressão cinemática de média nula é $p=a^2(\cos 2x+\cos 2y)/4$. A divergência contínua se anula e $-(\mathbf q\cdot\nabla)\mathbf q=\nabla p$. Como $\Delta\mathbf q=-2\mathbf q$, a equação de quantidade de movimento dá $a'=-2a/Re$. Da definição $\omega=\partial_x v-\partial_y u$ e da integração de $(u^2+v^2)/2$, seguem $\omega=2a\sin x\sin y$ e $E=\pi^2 a^2$. Os momentos são nulos pela periodicidade.

[DECISÃO DE IMPLEMENTAÇÃO] Avaliar $u$ nas faces oeste, $v$ nas faces sul, $p$ nos centros e $\omega$ nos vértices $(x_i,y_j)$. Nessa posição, usar $\omega_{ij}=(v_{ij}-v_{i-1,j})/\Delta x-(u_{ij}-u_{i,j-1})/\Delta y$. Verificar a divergência discreta amostrada antes do avanço, com o limite da 8.9. A norma integral é $\|e\|_{2,h}=(\Delta x\Delta y\sum_{ij}|e_{ij}|^2)^{1/2}$. Subtrair a média de ambas as pressões na comparação.

[DERIVAÇÃO] Na malha quadrada, a inserção do modo analítico nos fluxos conservativos dá $\mathbf H_h=G_h p_h$, onde $p_h=\cos^2(h/2)p$ e $G_h$ é o gradiente discreto. Os inversos fatorados do ADI preservam o caráter de gradiente desse modo, cancelado pela projeção. Para a velocidade, cada Laplaciano direcional tem autovalor $\lambda_h=-4\sin^2(h/2)/h^2$ e o ganho ADI por passo é $g=1+2\Delta t\,\lambda_h/[Re(1-\Delta t\lambda_h/(2Re))^2]$. A comparação com $g^n\mathbf q^0$ testa se a velocidade calculada segue a difusão do modo discreto.

[DERIVAÇÃO] Cada uma das duas parcelas da pressão depende de uma direção. Nesses modos, o fator ADI da outra direção é a identidade e o fator em sua própria direção cancela com $I-\Delta t\Delta_h/(2Re)$ na atualização da pressão. Após a partida, a pressão bruta registrada em $t_{n+1}$ é, portanto, $\tfrac32p_h(\mathbf q^n)-\tfrac12p_h(\mathbf q^{n-1})$, onde $p_h(\mathbf q^n)=\cos^2(h/2)g^{2n}p^0$. Por Taylor, essa expressão aproxima $p_h$ no meio do avanço e apresenta diferença de primeira ordem ao ser comparada em $t_{n+1}$. O limite semidiscreto no instante $t$ é $\cos^2(h/2)\exp(4\lambda_h t/Re)p^0$. A extrapolação $p_R(\Delta t)=2p_{\Delta t/2}-p_{\Delta t}$ cancela o termo temporal de primeira ordem sem modificar a pressão calculada pelo solver.

## Critérios e ajuste do protocolo após o diagnóstico da pressão

[DECISÃO DE IMPLEMENTAÇÃO] Definiram-se antes do ensaio a faixa assintótica espacial, o limiar de ordem e a margem de 1% para a separação dos efeitos espacial e temporal. A primeira rodada falhou nessa margem para a pressão bruta. As comparações de A e B passaram a incluir extrapolação no pós-processamento da pressão, e a triagem em C incluiu um limite específico para a defasagem prevista. A pressão bruta permanece no CSV e no relatório.

- **A, espaço.** Em $t=1$ e $Re=10$, refinar de $16^2$ a $128^2$ com $\Delta t=1/160$. Em todas as malhas, exigir diferença entre $\Delta t$ e $\Delta t/2$ de até 1% do erro contínuo de $u$, $v$ e $\omega$. Para $p$, usar $p_R(\Delta t)$ e verificar a mesma margem por comparação com $p_R(\Delta t/2)$, o que acrescenta o passo $1/640$. A faixa assintótica predefinida para as velocidades cobre $32^2\to64^2$ e $64^2\to128^2$, com ordem acima de 1,9. Todas as malhas e ordens são relatadas.
- **B, tempo.** Em $64^2$, $Re=10$ e $t=1$, usar $\Delta t=1/20,1/40,1/80,1/160,1/320$. Para as velocidades, usar a referência em $1/5120$ e verificar se a diferença em relação a $1/10240$ fica em até 1% do menor erro medido. Para a pressão, comparar a saída bruta com a referência extrapolada usando esses dois passos e verificar a referência contra o limite semidiscreto com a mesma margem. Considerar mensuráveis os pares cujos erros em ambas as pontas superem cem vezes a incerteza da referência e cem épsilons de máquina vezes a norma da referência. Exigir ordem acima de 1,9 para as velocidades nos pares mensuráveis e reportar todos os pares e a pressão separadamente.
- **C, evolução.** Antes dos ensaios longos, comparar $\Delta t=0{,}01$ e $0{,}005$ até $t=1$ em $64^2$ nos três Reynolds. Exigir diferenças relativas $L_2$ de até $10^{-4}$ para $u$, $v$ e $\omega$ e de $1{,}1\Delta t/Re$ para a pressão bruta, dado o efeito de meia etapa. Usar CFL máximo de até 0,25 como triagem. Para $t\leq10$, exigir energia decrescente à margem de arredondamento e erro relativo máximo de $5\times10^{-3}$, margem compatível com a estimativa espacial $\exp(4(\lambda_h+1)t/Re)-1$. Registrar cinco instantâneos sem reiniciar AB2.
- **D, diagnósticos.** Reutilizar os critérios da [microetapa 8.9](resultado-validacao-integracao.md) para divergência normalizada ($10^{-12}$), momento ($64\epsilon_{64}(n+1)L_xL_y\max(1,\|u^0\|_\infty,\|v^0\|_\infty)$) e média da pressão ($64\epsilon_{64}\max(1,\|p^0\|_\infty)$). Monitorar divergência intermediária e corrigida, resíduo de Poisson, CFL e finitude em cada avanço. O CFL serve como diagnóstico do caso.

## Reprodução

Na raiz do repositório, com as dependências de `requirements.txt` instaladas, executar os módulos com o Python do ambiente.

```powershell
python -B -X utf8 -W error -m unittest discover -s tests
python -B -X utf8 -W error -m experiments.solver.validacao.valida_taylor_green
python -B -X utf8 -W error -m unittest discover -s tests
```

[RESULTADO EXPERIMENTAL] Ambiente de execução em Windows com Python 3.12.10, NumPy 2.3.5 e Matplotlib 3.10.7, backend Agg. A suíte de base aprovou 161 testes. A suíte expandida aprovou 173, dos quais 12 são dedicados a Taylor–Green, com zero reprovações.

O [CSV experimental](resultado-validacao-taylor-green.csv) contém 24.388 registros de 28 execuções. Campos vazios correspondem a medições aplicáveis apenas no passo final ou nos instantâneos. Em $t=0$, ainda não se calculam a divergência intermediária e o resíduo de Poisson. Os erros contínuos, os dados para verificação das referências e as ordens observadas são registrados por grandeza. Os campos dos instantâneos são retidos durante a execução e usados na geração das figuras.

[RESULTADO EXPERIMENTAL] As duas execuções produziram os mesmos 19 arquivos de saída por SHA-256. Os nove PNGs têm 300 DPI. A inspeção dos nove PDFs com `pdfinfo`, `pdfimages -list` e renderização com `pdftoppm` confirmou uma página sem imagens rasterizadas por figura e permitiu verificar rótulos, escalas e legendas.

## A — Convergência espacial

[RESULTADO EXPERIMENTAL] Erro $L_2$ integral e ordem no refinamento anterior, em $t=1$. As velocidades coincidem à precisão mostrada. A coluna $p_R$ usa a extrapolação temporal e a coluna $p$ bruta usa o estado final original.

| Malha | $L_2(u)$ e $L_2(v)$ | Ordem $u,v$ | $L_2(p_R)$ | Ordem $p_R$ | $L_2(p)$ bruta | $L_2(\omega)$ | Ordem $\omega$ | Máx. $\|D_h\mathbf q\|_\infty$ após projeção | Erro relativo final em $E$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $16^2$ | $6{,}58539\times10^{-3}$ | — | $3{,}48811\times10^{-2}$ | — | $3{,}36272\times10^{-2}$ | $1{,}99044\times10^{-2}$ | — | $4{,}44\times10^{-16}$ | $5{,}12715\times10^{-3}$ |
| $32^2$ | $1{,}65111\times10^{-3}$ | 1,9958 | $8{,}77584\times10^{-3}$ | 1,9908 | $7{,}47730\times10^{-3}$ | $4{,}96270\times10^{-3}$ | 2,0039 | $7{,}77\times10^{-16}$ | $1{,}28427\times10^{-3}$ |
| $64^2$ | $4{,}13064\times10^{-4}$ | 1,9990 | $2{,}19684\times10^{-3}$ | 1,9981 | $8{,}86964\times10^{-4}$ | $1{,}23986\times10^{-3}$ | 2,0010 | $1{,}44\times10^{-15}$ | $3{,}21212\times10^{-4}$ |
| $128^2$ | $1{,}03272\times10^{-4}$ | 1,9999 | $5{,}48804\times10^{-4}$ | 2,0011 | $7{,}63918\times10^{-4}$ | $3{,}09936\times10^{-4}$ | 2,0001 | $3{,}39\times10^{-15}$ | $8{,}03028\times10^{-5}$ |

[RESULTADO EXPERIMENTAL] A maior alteração relativa ao erro contínuo foi de 0,0122% para cada velocidade, 0,00810% para a vorticidade e 0,114% para $p_R$. A pressão bruta variou até 85,9% do respectivo erro contínuo quando o passo foi dividido por dois.

[INTERPRETAÇÃO] A separação de erros foi confirmada para as velocidades, a vorticidade e a pressão com extrapolação. A pressão bruta em $64^2$ e $128^2$ sofre cancelamento parcial entre a defasagem temporal e o erro espacial. A queda de seu erro entre essas duas malhas, sozinha, seria enganosa para estimar uma ordem espacial.

## B — Convergência temporal

[RESULTADO EXPERIMENTAL] Erro $L_2$ integral em $64^2$, $Re=10$ e $t=1$. Usou-se o resultado de $1/5120$ como referência para as velocidades e a extrapolação a partir de $1/5120$ e $1/10240$ como referência para a pressão bruta avaliada no instante declarado.

| $\Delta t$ | $L_2(u)$ e $L_2(v)$ | Ordem $u,v$ | $L_2(p)$ | Ordem $p$ | $L_2(p)$ com referência bruta |
| --- | ---: | ---: | ---: | ---: | ---: |
| $1/20$ | $1{,}06930\times10^{-6}$ | — | $1{,}03896\times10^{-2}$ | — | $1{,}03486\times10^{-2}$ |
| $1/40$ | $2{,}67311\times10^{-7}$ | 2,0001 | $5{,}22259\times10^{-3}$ | 0,9923 | $5{,}18158\times10^{-3}$ |
| $1/80$ | $6{,}68155\times10^{-8}$ | 2,0003 | $2{,}61807\times10^{-3}$ | 0,9963 | $2{,}57706\times10^{-3}$ |
| $1/160$ | $1{,}66916\times10^{-8}$ | 2,0011 | $1{,}31071\times10^{-3}$ | 0,9982 | $1{,}26970\times10^{-3}$ |
| $1/320$ | $4{,}16067\times10^{-9}$ | 2,0042 | $6{,}55769\times10^{-4}$ | 0,9991 | $6{,}14760\times10^{-4}$ |

[RESULTADO EXPERIMENTAL] A diferença entre as referências foi $1{,}224\times10^{-11}$ em ambas as velocidades, 0,294% do menor erro. Para a pressão, a diferença bruta entre as referências foi $2{,}050\times10^{-5}$ e o erro da referência de $1/5120$ frente ao limite semidiscreto foi $4{,}101\times10^{-5}$. A referência extrapolada diferiu do limite por $8{,}072\times10^{-10}$, cerca de 0,000123% do menor erro de pressão. Todos os pares foram mensuráveis pelos critérios definidos.

[RESULTADO EXPERIMENTAL] Na malha $64^2$, o maior erro $L_2$ ao representar a convecção inicial por $G_h p_h$ foi $9{,}10\times10^{-15}$. Para os cinco passos do teste temporal, a maior diferença $L_2$ de uma velocidade com a evolução puramente difusiva do ganho ADI foi $7{,}43\times10^{-15}$.

[INTERPRETAÇÃO] A ordem temporal próxima de dois nas velocidades descreve a evolução difusiva deste modo com pressão e convecção em equilíbrio. A pressão bruta aproxima o valor no meio do avanço e mostra ordem próxima de um em relação ao instante final. O ensaio de Taylor–Green não estabelece a ordem temporal das velocidades para escoamentos em que a convecção projetada é diferente de zero.

## C — Evolução física

[RESULTADO EXPERIMENTAL] A comparação prévia entre $\Delta t=0{,}01$ e $0{,}005$ até $t=1$ resultou nas diferenças relativas abaixo. O CFL máximo foi 0,203473 para os três Reynolds no passo proposto e o menor passo o reduziu pela metade. Os ensaios longos mantiveram $\Delta t=0{,}01$ e armazenaram campos em $t=0$, $2{,}5$, $5$, $7{,}5$ e $10$.

| $Re$ | Máx. diferença relativa entre $u$, $v$ e $\omega$ | Diferença relativa de $p$ | Limite adotado para $p$ |
| --- | ---: | ---: | ---: |
| 10 | $1{,}247\times10^{-8}$ | $9{,}952\times10^{-4}$ | $1{,}1\times10^{-3}$ |
| 100 | $1{,}247\times10^{-11}$ | $9{,}988\times10^{-5}$ | $1{,}1\times10^{-4}$ |
| 1000 | $1{,}511\times10^{-14}$ | $9{,}992\times10^{-6}$ | $1{,}1\times10^{-5}$ |

[RESULTADO EXPERIMENTAL] A energia cinética decaiu monotonamente nos três ensaios. Ela partiu de $\pi^2$ e atingiu os valores abaixo. A evolução dos erros dos campos nos cinco instantes está no CSV, nas colunas `l2_cont_u`, `l2_cont_v`, `l2_cont_p` e `l2_cont_omega`.

| $Re$ | $E(10)$ analítica | $E(10)$ numérica | Maior erro relativo em $E$ | $L_2(u)$ e $L_2(v)$ em $t=10$ | $L_2(p)$ em $t=10$ | $L_2(\omega)$ em $t=10$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 0,1807681 | 0,1813496 | 0,32166% | $6{,}83241\times10^{-4}$ | $8{,}04744\times10^{-5}$ | $1{,}02448\times10^{-3}$ |
| 100 | 6,6157937 | 6,6179188 | 0,03212% | $4{,}13080\times10^{-4}$ | $1{,}98774\times10^{-3}$ | $1{,}23982\times10^{-3}$ |
| 1000 | 9,4826117 | 9,4829162 | 0,00321% | $4{,}94512\times10^{-5}$ | $3{,}55517\times10^{-3}$ | $2{,}37417\times10^{-3}$ |

[INTERPRETAÇÃO] A dissipação diminuiu com o aumento de $Re$. O pequeno erro energético positivo é coerente com o módulo do autovalor discreto menor que o contínuo. O erro de vorticidade inclui a aproximação do rotacional na malha e já vale $2{,}523\times10^{-3}$ no instante inicial em $64^2$, mesmo com velocidades analíticas amostradas. A pressão dos instantâneos corresponde à saída bruta.

## D — Incompressibilidade e conservação

[RESULTADO EXPERIMENTAL] A maior divergência inicial em módulo foi $1{,}865\times10^{-14}$, com máximo normalizado de $5{,}334\times10^{-16}$. Os máximos abaixo cobrem as 28 execuções, inclusive as verificações de passo. Nenhum estado, histórico convectivo ou diagnóstico calculado apresentou valores não finitos.

| Indicador | Maior valor observado | Critério ou escala |
| --- | ---: | --- |
| Divergência antes da projeção | $2{,}908\times10^{-3}$ | Máximo absoluto em B |
| Divergência após a projeção | $3{,}442\times10^{-15}$ | Máximo absoluto |
| Divergência normalizada após projeção | $1{,}073\times10^{-16}$ | Limite $10^{-12}$ |
| Resíduo de Poisson | $2{,}111\times10^{-14}$ | Máximo absoluto contra $D_h\mathbf q^*/\Delta t$ |
| Desvio de $M_x$ | $3{,}402\times10^{-15}$ | Maior razão desvio/limite para qualquer componente de $1{,}647\times10^{-5}$ |
| Desvio de $M_y$ | $3{,}089\times10^{-15}$ | Limite mínimo entre as execuções de $1{,}178\times10^{-11}$ |
| Módulo da pressão média | $2{,}082\times10^{-17}$ | Limite $1{,}421\times10^{-14}$ |
| CFL máximo | 1,017365 | Ocorreu em B com $\Delta t=1/20$. A triagem de 0,25 aplica-se a C. |

[INTERPRETAÇÃO] A projeção reduziu a divergência a valores compatíveis com arredondamento. Os desvios dos momentos também permaneceram na escala do arredondamento, coerentes com o cancelamento dos fluxos periódicos. O CFL de B indica a escala advectiva do maior passo avaliado. O fato de o ensaio ter completado esse avanço cobre a trajetória específica de Taylor–Green.

## Figuras e interpretação

### Convergência espacial

![Erros espaciais dos campos na malha escalonada](../figures/png/taylor_green_convergencia_espacial.png)

As velocidades, a vorticidade e a pressão extrapolada acompanham a inclinação de segunda ordem. A pressão bruta perde essa tendência nas malhas mais finas com o passo mantido fixo. [PDF vetorial](../figures/pdf/taylor_green_convergencia_espacial.pdf)

### Convergência temporal

![Erros temporais das velocidades e da pressão](../figures/png/taylor_green_convergencia_temporal.png)

As curvas de $u$ e $v$ se sobrepõem à escala do gráfico. A inclinação da pressão bruta é compatível com ordem um no instante final. [PDF vetorial](../figures/pdf/taylor_green_convergencia_temporal.pdf)

### Velocidades

![Soluções analíticas, numéricas e erros das duas velocidades](../figures/png/taylor_green_velocidades.png)

Comparação em $t=10$ para $Re=10$. Cada componente é avaliada em sua própria família de faces, com escala comum para as duas soluções. [PDF vetorial](../figures/pdf/taylor_green_velocidades.pdf)

### Pressão

![Soluções analítica, numérica e erro absoluto de pressão](../figures/png/taylor_green_pressao.png)

Comparação da pressão bruta de média nula nos centros das células em $t=10$, $Re=10$. A pressão analítica e a numérica compartilham a mesma escala de cores. [PDF vetorial](../figures/pdf/taylor_green_pressao.pdf)

### Vorticidade

![Campos temporais de vorticidade com isolinhas analíticas](../figures/png/taylor_green_vorticidade.png)

As cores mostram a vorticidade numérica nos vértices com uma escala comum. As isolinhas analíticas marcam os níveis de $\pm50\%$ da amplitude analítica em cada instante. Os vórtices preservam sua posição e decaem mais depressa em $Re=10$. [PDF vetorial](../figures/pdf/taylor_green_vorticidade.pdf)

### Energia cinética

![Energia cinética analítica, numérica e erro relativo](../figures/png/taylor_green_energia.png)

O painel à direita explicita as diferenças entre as soluções que se sobrepõem visualmente à esquerda. [PDF vetorial](../figures/pdf/taylor_green_energia.pdf)

### Divergência

![Divergência antes e depois da projeção para os três números de Reynolds](../figures/png/taylor_green_divergencia.png)

A divergência corrigida permanece no nível de arredondamento durante o decaimento. [PDF vetorial](../figures/pdf/taylor_green_divergencia.pdf)

### Quantidade de movimento

![Desvios dos momentos horizontal e vertical](../figures/png/taylor_green_momento.png)

Os desvios em relação ao instante inicial estão na escala de $10^{-15}$ ou abaixo. [PDF vetorial](../figures/pdf/taylor_green_momento.pdf)

### CFL

![Evolução do número de CFL nos ensaios longos](../figures/png/taylor_green_cfl.png)

O CFL em C diminui à medida que as amplitudes das velocidades decaem. A linha horizontal indica o limite da triagem deste ensaio. [PDF vetorial](../figures/pdf/taylor_green_cfl.pdf)

## Checkpoint

[RESULTADO EXPERIMENTAL] Microetapa 8.10 aprovada para o problema periódico bidimensional de Taylor–Green e para as configurações registradas. A ordem espacial e temporal das velocidades superou 1,9, a energia ficou dentro da margem definida e os diagnósticos de incompressibilidade, momento e pressão média atenderam aos critérios da integração. A validade dessas conclusões está circunscrita às malhas, aos passos e ao modo de escoamento estudados.
