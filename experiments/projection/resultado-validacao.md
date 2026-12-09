# Validação numérica do método de projeção

**Microetapa 7.5 · 2026-12-09**

Validar os passos de Poisson, correção das velocidades e atualização da pressão na malha cartesiana escalonada periódica. O [CSV](resultado-validacao.csv) contém os resultados por configuração e solver, os limites em unidades da métrica e os registros de comparação. Células vazias indicam métricas não aplicáveis.

## Formulação

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seções 12.3 e 12.5, passos C–E do Algoritmo 12.1 e equações (12.44), (12.49), (12.53)–(12.55). [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] Com $G_h=(G_x,G_y)$, $D_h=\operatorname{div}_h$ e $D_hG_h=\Delta_h$, o método usa

$$
Q_{\rm orig}=\frac{D_hq^*}{\delta t},\qquad
q^{n+1}=q^*-\delta t G_h\phi,\qquad
p^{n+1}=p^n+\phi-\frac{\delta t}{2\mathrm{Re}}\Delta_h\phi.
$$

Para $r_{\rm orig}=Q_{\rm orig}-\Delta_h\phi$, a aplicação de $D_h$ à correção dá $D_hq^{n+1}=\delta t\,r_{\rm orig}$. Quando se remove uma constante $c$ do RHS, $Q_{\rm ef}=Q_{\rm orig}-c$ e $r_{\rm orig}=r_{\rm ef}+c$ em aritmética exata. A identidade da divergência usa o RHS original. O laplaciano da equação de pressão é avaliado em $\phi$.

[DERIVAÇÃO] Em T03 e T04, $\psi$ é amostrada nos vértices em $(i\Delta x,j\Delta y)$. Os campos $u_s=D_y^+\psi$ e $v_s=-D_x^+\psi$ ficam nas respectivas faces. As diferenças progressivas periódicas comutam, de modo que $D_h(u_s,v_s)=0$ em aritmética exata. Somar $\delta tG_h\phi_{\rm exata}$ gera as velocidades intermediárias em T04. Para a pressão de referência, o Laplaciano de cada modo é calculado pelo autovalor discreto

$$
\lambda_h(k_x,k_y)=
-\frac{4}{\Delta x^2}\sin^2\!\left(\frac{\pi k_x}{N_x}\right)
-\frac{4}{\Delta y^2}\sin^2\!\left(\frac{\pi k_y}{N_y}\right).
$$

## Configuração

[DECISÃO DE IMPLEMENTAÇÃO] Os campos são determinísticos em `float64`. A função de corrente é $0{,}18\sin X\cos Y+0{,}07\cos(2X)\sin Y$, com $X=2\pi x/L_x$ e $Y=2\pi y/L_y$. O potencial misto soma $\sin X\cos Y$, $0{,}25\cos(2X)\sin Y$ e $0{,}5\sin Y$, ajustando a média discreta da referência. A pressão inicial é $2+0{,}2\cos X\sin Y$, exceto no campo constante T02, em que ela vale 2. Cada solver é preparado uma vez por malha. T08 é medido nas projeções com divergência inicial acima da escala de arredondamento, T09 compara as primeiras projeções e T10 reaplica cada solver à saída do próprio T04.

| Malha | $L_x \times L_y$ | $N_x \times N_y$ | $\Delta x,\Delta y$ | Casos e parâmetros $(\delta t,\mathrm{Re})$ |
| --- | --- | --- | --- | --- |
| M01 | 1 × 1 | 16 × 16 | 0,0625 e 0,0625 | T02, T04, T10 (0,01 e 100), T07 (0,1 e 1) |
| M02 | 2 × 1 | 32 × 16 | 0,0625 e 0,0625 | T01 (operadores), T04 e T10 (0,001 e 1.000), T05 (0,01 e 100) |
| M03 | 2,3 × 1,7 | 11 × 9 | 2,3/11 e 1,7/9 | T01 (operadores), T03, T04 e T10 (0,1 e 1), T06 (0,01 e 100) |
| M04 | 8 × 1 | 64 × 8 | 0,125 e 0,125 | T11 (0,01 e 100) |
| M05 | 1 × 8 | 8 × 64 | 0,125 e 0,125 | T11 (0,001 e 1.000) |
| M06 | 1 × 1 | 64 × 64 | 0,015625 e 0,015625 | T11 (0,01 e 100) |
| M07 | 4 × 1,6e−6 | 4 × 16 | 1 e 1e−7 | T11 em dois modos (0,001 e 1.000) |

M07 reutiliza a malha anisotrópica da Etapa 6. Os RHS de referência têm modo em $x$ proporcional a $[1,1,-1,-1]$, com perfil constante ou alternado em $y$. Dividir esses modos por $\lambda_h$ produz os potenciais manufaturados da projeção. [Revisão da Etapa 6](../poisson/resultado-revisao-pos-auditoria.md)

## Critérios de aceitação

[DECISÃO DE IMPLEMENTAÇÃO] Adotar $S_D=\|u^*\|_\infty/\Delta x+\|v^*\|_\infty/\Delta y$ e $S_Q=\max(\|Q_{\rm orig}\|_\infty,\epsilon_{64}S_D/\delta t)$. A segunda parcela fornece uma escala quando o campo já é solenoidal dentro da precisão. As tolerâncias seguem as ordens de grandeza propostas para a microetapa. Os critérios de recuperação e de concordância permitem a propagação de arredondamento pelas diferenças, fatorações e transformadas em malhas distintas.

| Verificação | Limite absoluto aplicado |
| --- | --- |
| T01, compatibilidade | $10^{-12}\|\Delta_h\phi\|_\infty$ |
| Divergência inicial em T02 e T03 | $10^{-12}S_D$ |
| Divergência final | $10^{-10}S_D$ |
| Resíduo efetivo | $10^{-10}S_Q$ |
| Equilíbrio do ajuste $\|r_{\rm orig}-(r_{\rm ef}+c)\|_\infty$ | $10^{-12}S_Q$ |
| Resíduo original | Limite efetivo $+\lvert c\rvert+$ limite do equilíbrio do ajuste |
| Identidade residual | $10^{-12}S_D$ |
| Erros de $u,v,p$, diferenças entre solvers e idempotência de $u,v$ | $10^{-12}\max(1,\|f_{\rm entrada}\|_\infty)+10^{-10}\|f_{\rm ref}\|_\infty$, com $f_{\rm ref}$ igual ao campo de maior norma na comparação |
| Erro e diferença de $\phi$ | $(10^{-10}+10^{-12})\|\phi_{\rm ref}\|_\infty$, com limite absoluto de $10^{-12}$ para referência nula |
| Diferenças de divergência e de resíduo entre solvers | $10^{-10}$ vezes a maior escala do par, $S_D$ ou $S_Q$ |
| Variação da divergência em T10 | Duas vezes o limite para a divergência final |
| Média de $\phi$ e variação da média de $p$ | $10^{-12}\|\phi\|_\infty$ e $10^{-12}\max(1,\|p^n\|_\infty,\|p^{n+1}\|_\infty)$ |

Quando uma escala multiplicativa é nula, o limite correspondente é $10^{-12}$ em valor absoluto. A norma $L_2$ discreta é $\sqrt{\Delta x\Delta y\sum_{i,j}e_{ij}^2}$. O CSV omite a razão de redução se $\|D_hq^*\|_\infty\le64\epsilon_{64}S_D$ ou se a divergência final é exatamente nula. T07 também compara a contribuição viscosa com a referência analítica e exige que sua magnitude seja maior que 100 vezes o limite de erro da pressão.

## Falha inicial e correção

[RESULTADO EXPERIMENTAL] A execução com o RHS encaminhado diretamente aos solvers reproduziu quatro rejeições com as configurações finais abaixo. A sondagem inicial também encontrou rejeições de segunda projeção nas malhas M02, M03, M05 e M06 e no FFT2 da M04.

| Caso | Solver | $\|Q_{\rm orig}\|_\infty$ | Média original | Limite do solver antes da correção |
| --- | --- | ---: | ---: | ---: |
| T03 M03 | Híbrido | 9,992e−15 | +7,844e−17 | 1,420e−28 |
| T03 M03 | FFT2 | 9,992e−15 | +7,844e−17 | 1,420e−28 |
| T10 M01 | Híbrido | 4,441e−13 | +4,337e−16 | 6,311e−27 |
| T10 M01 | FFT2 | 4,441e−13 | −3,469e−16 | 6,311e−27 |

[DERIVAÇÃO] As somas das diferenças periódicas em cada eixo se cancelam exatamente. Ao computar diferenças, divisões espaciais, soma e divisão por $\delta t$ em dupla precisão, os erros absolutos são proporcionais a $\epsilon_{64}S_D/\delta t$. Esse fato fornece a escala da média espúria quando as derivadas direcionais se cancelam localmente. O critério do Poisson para RHS arbitrários usa $64\epsilon_{64}\|Q\|_\infty$ e permanece válido para seus chamadores diretos.

[DECISÃO DE IMPLEMENTAÇÃO] A correção de integração foi localizada em `projection.py`. Se $|\overline{Q}_{\rm orig}|$ exceder o limite relativo do solver, a projeção só subtrai a média se $\delta t\,|\overline{Q}_{\rm orig}|\le64\epsilon_{64}S_D$. O fator 64 conserva uma margem para as operações da divergência e o cálculo da média. Um teste com divergência incompatível injetada verifica a propagação do `ValueError` quando a média excede esse limite. Os dois solvers mantêm seu tratamento original do coeficiente constante. [Correção de integração](../../src/python/projection.py)

Para medir a correção efetiva, a validação registra $c_{\rm proj}=\operatorname{média}(Q_{\rm orig}-Q_{\rm solver})$. O auxílio de medição da Etapa 6 captura o modo constante na transformada usada pelo solver e obtém $c_{\rm solver}$. O resíduo efetivo é calculado com $Q_{\rm solver}-c_{\rm solver}$ e o equilíbrio registrado usa $c=c_{\rm proj}+c_{\rm solver}$. As diferenças entre esse equilíbrio e a expressão exata refletem arredondamento na subtração e nas médias.

## Resultados

[RESULTADO EXPERIMENTAL] **47 registros aprovados**, incluindo 2 de operadores, 26 primeiras projeções, 13 comparações e 6 reaplicações. A tabela resume as primeiras projeções com o maior valor observado entre os dois solvers. $R_o$ e $R_e$ são as normas máximas dos resíduos original e efetivo. $E_I$ é o erro da identidade residual.

| Caso | Divergente inicial | Divergente final | $R_o$ | $R_e$ | $E_I$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| T02 M01, constante | 0 | 0 | 0 | 0 | 0 |
| T03 M03, solenoidal | 9,99e−16 | 4,44e−16 | 7,84e−17 | 3,16e−30 | 4,52e−16 |
| T04 M01 | 7,97e−1 | 4,44e−15 | 2,98e−13 | 2,98e−13 | 3,27e−15 |
| T04 M02 | 4,77e−2 | 3,33e−15 | 3,69e−13 | 3,69e−13 | 3,32e−15 |
| T04 M03 | 2,02 | 2,66e−15 | 2,84e−14 | 2,84e−14 | 9,33e−16 |
| T05 M02, gradiente puro | 4,77e−1 | 3,30e−15 | 3,34e−13 | 3,34e−13 | 6,41e−16 |
| T06 M03, variação em $y$ | 1,29e−1 | 8,27e−17 | 1,07e−14 | 1,07e−14 | 5,45e−17 |
| T07 M01, pressão | 7,50 | 3,16e−14 | 3,13e−13 | 3,13e−13 | 4,00e−15 |
| T11 M04 | 3,85e−1 | 1,50e−15 | 9,95e−14 | 9,95e−14 | 1,36e−15 |
| T11 M05 | 4,17e−2 | 1,61e−15 | 9,95e−14 | 9,95e−14 | 1,60e−15 |
| T11 M06 | 8,40e−1 | 7,11e−14 | 6,84e−12 | 6,84e−12 | 1,68e−14 |
| T11 M07, modo em $x$ | 1,00e−3 | 2,17e−19 | 2,22e−16 | 2,22e−16 | 5,20e−21 |
| T11 M07, modo alternado em $y$ | 1,00e−3 | 3,23e−19 | 2,22e−16 | 2,22e−16 | 2,58e−19 |

[RESULTADO EXPERIMENTAL] T01 deu erros normalizados de $1{,}19\times10^{-15}$ na M02 e $2{,}64\times10^{-16}$ na M03. Os maiores valores normalizados de divergência final, resíduo efetivo e erro da identidade foram $2{,}18\times10^{-15}$, $8{,}13\times10^{-14}$ e $5{,}17\times10^{-16}$. O equilíbrio do ajuste foi satisfeito com erro normalizado máximo de $5{,}04\times10^{-17}$. A menor redução medida entre divergentes significativos foi de $1{,}18\times10^{13}$. O maior módulo de média de $\phi$ foi $3{,}93\times10^{-17}$.

### Campos manufaturados, pressão e concordância

[RESULTADO EXPERIMENTAL] Na principal referência T04, os máximos entre as três malhas e ambos os solvers foram $2{,}50\times10^{-16}$ em $u$, $2{,}36\times10^{-16}$ em $v$, $5{,}11\times10^{-15}$ em $p$ e $5{,}22\times10^{-15}$ em $\phi$. T05 recuperou o campo nulo com erros de até $7{,}63\times10^{-17}$ nas componentes. Em T06, o potencial exclusivamente em $y$ foi recuperado com erro de até $2{,}22\times10^{-16}$. Na M07, os erros máximos de $\phi$ foram $1{,}11\times10^{-16}$ no modo em $x$ e $3{,}94\times10^{-30}$ no produto com o modo alternado em $y$.

[RESULTADO EXPERIMENTAL] A contribuição viscosa esperada de T07 foi $3{,}749033200812191$ em norma máxima. O limite para o erro de pressão foi $6{,}74\times10^{-10}$. O termo era observável com ampla margem nesse ensaio. A média da pressão foi 2 antes e depois, em ambos os solvers.

| Solver | Norma do termo viscoso medido | Erro máximo do termo viscoso | Erro máximo de pressão |
| --- | ---: | ---: | ---: |
| Híbrido | 3,749033200812204 | 2,04e−14 | 2,09e−14 |
| FFT2 | 3,749033200812197 | 1,95e−14 | 1,95e−14 |

| Campo | Maior erro de referência $L_\infty$ | Maior erro de referência $L_2$ | Maior diferença híbrido–FFT2 $L_\infty$ | Maior diferença híbrido–FFT2 $L_2$ |
| --- | ---: | ---: | ---: | ---: |
| $u$ | 5,55e−16 | 1,96e−16 | 5,55e−16 | 1,95e−16 |
| $v$ | 5,83e−16 | 2,03e−16 | 6,45e−16 | 2,18e−16 |
| $p$ | 2,58e−14 | 2,66e−14 | 1,51e−14 | 9,31e−15 |
| $\phi$ | 2,55e−14 | 2,66e−14 | 7,11e−15 | 9,31e−15 |
| Divergência final | — | — | 9,33e−14 | 1,71e−14 |
| Resíduo original | — | — | 9,09e−12 | 1,65e−12 |
| Resíduo efetivo | — | — | 9,09e−12 | 1,65e−12 |

### Idempotência

[RESULTADO EXPERIMENTAL] A projeção reaplicada preservou as velocidades a até $2{,}22\times10^{-16}$ e alterou a divergência ponto a ponto em até $4{,}44\times10^{-15}$. O ajuste da projeção atuou em oito execuções, as duas de T03 e as seis de T10. O maior módulo do ajuste foi $1{,}95\times10^{-15}$ no RHS de T10 M02 com FFT2.

| Malha | Solver | Divergente na entrada de T10 | Divergente final | $R_o$ | $R_e$ | Erro máximo de velocidade |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| M01 | Híbrido | 4,44e−15 | 1,78e−15 | 4,34e−16 | 7,57e−29 | 1,11e−16 |
| M01 | FFT2 | 4,44e−15 | 3,55e−15 | 3,47e−16 | 1,01e−28 | 1,11e−16 |
| M02 | Híbrido | 3,33e−15 | 2,22e−15 | 2,17e−16 | 6,06e−28 | 5,55e−17 |
| M02 | FFT2 | 2,66e−15 | 1,78e−15 | 1,95e−15 | 8,08e−28 | 5,55e−17 |
| M03 | Híbrido | 2,39e−15 | 6,66e−16 | 1,01e−16 | 1,89e−29 | 2,22e−16 |
| M03 | FFT2 | 2,66e−15 | 6,66e−16 | 7,39e−17 | 9,47e−30 | 2,22e−16 |

## Reprodução e estado da revisão

Execução na raiz em Windows, com Python portátil **3.12.10** e NumPy **2.3.5**. Use `python` abaixo com as dependências instaladas. Na sessão de validação, o executável temporário foi chamado diretamente no PowerShell.

```powershell
python -B -X utf8 -W error -m unittest discover -s tests -p test_projection.py -v
python -B -X utf8 -W error -m unittest discover -s tests
python -B -X utf8 -W error -m experiments.projection.validation
git status --short --untracked-files=all
```

O diagnóstico da falha inicial foi executado por stdin com `python -B -X utf8 -W error -`. Em T03 M03 e T10 M01, substituiu temporariamente `_projection_rhs` por `divergence(u, v, grid) / dt` com `unittest.mock.patch`, para reproduzir o encaminhamento direto da 7.4. O teste permanente usa a implementação real.

[RESULTADO EXPERIMENTAL] Os **13 testes novos passaram** na execução específica. O comando geral aprovou **113 testes**, incluindo **100 testes anteriores reexecutados**, com **0 falhas, 0 erros e 0 ignorados**. Os avisos do Python foram tratados como erros. A execução experimental gravou 47 linhas de resultado, com 0 reprovações. A reexecução manteve o SHA-256 do CSV `e8c80947848fe820fa69a0d0166d7ba59d863db406078a70117b3be0a31bc605`.

O `HEAD` era `8014ffc`. As alterações preexistentes em `.obsidian/graph.json`, `.obsidian/workspace.json`, `docs/monografia/latex/IoriFernando-TCC-v1.tex` e `experiments/README.MD` foram preservadas. `src/python/projection.py` já estava sem rastreamento na entrada da 7.5 e recebeu a correção localizada. Os quatro arquivos desta validação também aparecem como não rastreados no estado final do Git.

## Visualizações gráficas da microetapa 7.5

[DECISÃO DE IMPLEMENTAÇÃO] As Figuras 01–05, 09 e 10 reproduzem apenas os casos espaciais T04/M03, T07/M01, T06/M03 e a reaplicação T10/M03. As Figuras 06–08 leem o CSV aprovado. A Figura 06 reúne as primeiras projeções e apresenta valores nulos em uma faixa linear separada. A Figura 07 compara normas máximas no mesmo caso manufaturado. Na Figura 08, o painel superior usa a escala da divergência para as três medidas e o inferior divide cada medida pelo respectivo limite do CSV, com o valor 1 como linha de aceitação.

[DECISÃO DE IMPLEMENTAÇÃO] Somente para `quiver` e `streamplot`, $u$ no centro é a média das duas faces adjacentes em $x$ e $v$ é a média das duas faces adjacentes em $y$, com índices periódicos. Para a integração gráfica de `streamplot`, um centro periódico adicional em cada borda cobre o domínio até o contorno. Os mapas escalares usam uma cor por célula. Em T10, as componentes e seus erros ficam nas posições nativas das faces, com a cópia da primeira face apenas para fechar o contorno do desenho. Os campos são transpostos na chamada de desenho para que a linha represente $y$ e a coluna represente $x$. Os operadores discretos e as métricas usam os campos nativos.

| Figura | Caso | Legenda sugerida para a monografia | Arquivos |
| --- | --- | --- | --- |
| 01 — Campos vetoriais | T04/M03, $11\times9$, $\delta t=0{,}1$, $\mathrm{Re}=1$ | Velocidades intermediárias, corrigidas pelo híbrido e pela FFT2 e solenoidais de referência. As setas, centradas para representação, têm escala comum. O padrão corrigido acompanha o campo de referência. | [PNG](figures/png/01-velocidades.png) · [PDF](figures/pdf/01-velocidades.pdf) |
| 02 — Divergência | T04/M03, $11\times9$, $\delta t=0{,}1$, $\mathrm{Re}=1$ | Divergência discreta antes e depois da projeção para os dois solvers. A escala comum na primeira fileira mostra a redução. A segunda fileira amplia os resíduos com uma escala comum da ordem de $10^{-15}$. | [PNG](figures/png/02-divergentes.png) · [PDF](figures/pdf/02-divergentes.pdf) |
| 03 — Pressão | T07/M01, $16\times16$, $\delta t=0{,}1$, $\mathrm{Re}=1$ | Pressão anterior, atualização pelo solver híbrido, referência pelo autovalor discreto e erro absoluto. O erro máximo observado é $2{,}09\times10^{-14}$. | [PNG](figures/png/03-pressao.png) · [PDF](figures/pdf/03-pressao.pdf) |
| 04 — Potencial | T04/M03, $11\times9$, $\delta t=0{,}1$, $\mathrm{Re}=1$ | Função de correção $\phi$ manufaturada e recuperada pelos dois solvers. Os mapas de erro usam a mesma escala e mostram diferenças da ordem de $10^{-16}$. | [PNG](figures/png/04-potencial.png) · [PDF](figures/pdf/04-potencial.pdf) |
| 05 — Linhas de corrente | T04/M03, $11\times9$, $\delta t=0{,}1$, $\mathrm{Re}=1$ | Linhas de corrente para o campo intermediário, a correção híbrida e o campo solenoidal de referência. A correção recupera o padrão de circulação da referência no campo interpolado para desenho. | [PNG](figures/png/05-linhas-corrente.png) · [PDF](figures/pdf/05-linhas-corrente.pdf) |
| 06 — Redução da divergência | Primeiras projeções T02–T07 e T11, malhas e parâmetros na tabela de configuração e no gráfico | Norma máxima da divergência discreta antes e depois, a partir do CSV. A faixa inferior marca os zeros exatos do caso constante. As medidas positivas usam escala logarítmica. | [PNG](figures/png/06-reducao-divergente.png) · [PDF](figures/pdf/06-reducao-divergente.pdf) |
| 07 — Concordância | T09 sobre T04/M03, $11\times9$, $\delta t=0{,}1$, $\mathrm{Re}=1$ | Erros máximos de $u$, $v$, $p$ e $\phi$ em relação à referência manufaturada e diferenças máximas entre híbrido e FFT2, em escala logarítmica. | [PNG](figures/png/07-comparacao-solvers.png) · [PDF](figures/pdf/07-comparacao-solvers.pdf) |
| 08 — Identidade residual | T08 sobre T04 nas malhas M01–M03, com parâmetros no gráfico | Normas máximas da divergência final, de $\delta t$ vezes o resíduo original de Poisson e da diferença ponto a ponto entre ambos. No painel inferior, cada métrica é dividida pelo próprio limite. As razões observadas ficam abaixo de 1. | [PNG](figures/png/08-identidade-residual.png) · [PDF](figures/pdf/08-identidade-residual.pdf) |
| 09 — Modo $k_x=0$ | T06/M03, $11\times9$, $\delta t=0{,}01$, $\mathrm{Re}=100$ | Função de correção constante em $x$ com variação em $y$. No perfil em $x=1{,}15$, os dois solvers recuperam a referência. As setas corrigidas ficam abaixo da resolução visual da escala comum. | [PNG](figures/png/09-modo-kx-zero.png) · [PDF](figures/pdf/09-modo-kx-zero.pdf) |
| 10 — Idempotência | T10/M03, $11\times9$, $\delta t=0{,}1$, $\mathrm{Re}=1$, híbrido | Componentes $u$ e $v$ após a primeira e a segunda projeções, com uma escala comum por componente. Os erros absolutos nas faces têm magnitude máxima de $2{,}22\times10^{-16}$. | [PNG](figures/png/10-idempotencia.png) · [PDF](figures/pdf/10-idempotencia.pdf) |

[INTERPRETAÇÃO] As barras ampliadas mostram a distribuição do arredondamento nos resíduos e nas diferenças entre projeções. A identificação das ordens de grandeza é necessária para interpretar essas cores. As setas e as linhas de corrente ilustram a estrutura do escoamento na resolução da malha, e a verificação quantitativa da incompressibilidade permanece associada à divergência discreta nos centros.

### Reprodução das figuras

O [script de visualização](visualization.py) foi executado na raiz com Python 3.12.10, NumPy 2.3.5 e Matplotlib 3.10.7, backend `Agg`. Execute com o Python que tem as dependências de `requirements.txt`. Na sessão de geração, o executável temporário foi chamado diretamente no PowerShell.

```powershell
python -B -X utf8 -W error -m experiments.projection.visualization
python -B -X utf8 -W error -m unittest discover -s tests
```

O script grava dez PNGs de 300 DPI em `experiments/projection/figures/png/` e dez PDFs vetoriais em `experiments/projection/figures/pdf/`, ambos com fundo branco. Os 113 testes existentes passaram na conferência desta complementação. A geração usa o CSV aprovado como entrada e preserva as tolerâncias da validação.

## Discussão e parecer

[INTERPRETAÇÃO] Os campos recuperados, a referência independente de pressão e a identidade residual sustentam a aprovação da projeção discreta nas configurações ensaiadas. A pequena média removida em T03 e T10 explica a diferença entre resíduos original e efetivo. A concordância entre solvers complementa a comparação com as referências manufaturadas. A M07 cobre dois modos na configuração anisotrópica da Etapa 6. Esse ensaio tem alcance restrito às combinações medidas e a contornos duplamente periódicos. A campanha é de robustez do componente, sem estimativa de ordem espacial ou estabilidade temporal do avanço completo.

**Parecer da microetapa 7.5 — aprovada.** As evidências completam a validação da Etapa 7 para o método de projeção isolado em Python, nos casos periódicos registrados.

| Subseção da metodologia | Registro técnico |
| --- | --- |
| 3.3 | Compatibilidade $D_hG_h=\Delta_h$, relação entre divergência e resíduo original e decomposição do termo constante. |
| 3.4 | Tratamento de arredondamento na projeção, reaproveitamento da preparação e seleção dos solvers. |
| 3.6 | Casos T01–T11, malhas M01–M07, referências manufaturadas e testes de contrato. |
| 3.8 | Escalas das normas, limites, resíduo original e efetivo, conservação da média, concordância e idempotência. |
