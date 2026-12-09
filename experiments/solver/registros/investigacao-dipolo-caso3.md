# Microetapa 9.8 — Investigação complementar do caso 3

## Formulação e procedimento fixados antes da auditoria

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12: equações 12.31–12.36 (convecção e avanço), 12.58 (CFL), 12.59–12.60 (vorticidade), 12.65–12.66 (vórtice gaussiano), Exercício 12.6 (parâmetros) e Figura 12.7 (comparação visual). Conferir os programas originais, se acessíveis, antes de atribuir a discrepância a detalhes da implementação do livro.

[DERIVAÇÃO] Para os vórtices de intensidades opostas, centros $(0{,}25,0{,}5\pm0{,}05)$ e $l_v^2=0{,}02$, a velocidade horizontal original no ponto médio é $u(0{,}25,0{,}5)=4a\psi_0 l_v^{-2}\exp(-a^2/l_v^2)$, com $a=0{,}05$ e $\psi_0=0{,}01$. A viscosidade adimensional é $1/Re=0{,}001$. A convenção é $u=\partial_y\psi$, $v=-\partial_x\psi$ e $\omega=\partial_xv-\partial_yu$.

[DECISÃO DE IMPLEMENTAÇÃO] Comparar os campos iniciais original e projetado sem alterar nenhum deles. Conferir separadamente a taxa CFL, os coeficientes ADI, a convecção inicial, o histórico AB2, o tempo acumulado e a localização dos extremos. Para estimar posições subcelulares, ajustar uma parábola nos três valores adjacentes a cada extremo em cada eixo, com índices periódicos. O deslocamento da estimativa será comparado ao deslocamento por índices inteiros nos mesmos estados. Repetir as configurações $64^2/40$, $64^2/80$ e $128^2/81$ passos apenas porque os campos completos dos dois refinamentos não haviam sido armazenados. Comparar nos tempos de referência pelos estados calculados mais próximos, sempre declarando o tempo efetivo.

[LIMITAÇÃO] O ajuste parabólico local mede a posição do extremo da amostra discreta; não é um rastreador material nem estima necessariamente o centro físico de uma estrutura deformada. O resultado pseudoespectral citado pelo autor, com posição final discreta $x=0{,}28125$, é evidência contextual fornecida externamente; sem código e campos correspondentes, não equivale a comparação integral independente.

## Auditoria matemática e da condição inicial

[RESULTADO EXPERIMENTAL] A avaliação direta das equações 12.65–12.66 em $(0{,}25,0{,}5)$ forneceu $u=0{,}08824969025845952$, concordando com a expressão independente $4a\psi_0l_v^{-2}e^{-a^2/l_v^2}=0{,}08824969025845951$. Foram confirmados $\psi_0=\pm0{,}01$, centros $(0{,}25,0{,}55)$ e $(0{,}25,0{,}45)$, $l_v=0{,}14142135623730953$, $Re=1000$ e $\nu=1/Re=0{,}001$. As fórmulas implementadas usam $u=\partial_y\psi$, $v=-\partial_x\psi$; a vorticidade usa $\partial_xv-\partial_yu$ nos vértices. As faces e centros da malha correspondem ao arranjo escalonado do capítulo.

| Métrica inicial, malha $64^2$ | Original | Projetada |
|---|---:|---:|
| $\max|u|$ | 0,087510787985647 | 0,087414197635615 |
| $\max|v|$ | 0,0338098650060884 | 0,0340340540853142 |
| $\omega_{\max}$ | 1,682767686718884 | 1,682767686718884 |
| $\omega_{\min}$ | -1,682767686718885 | -1,682767686718885 |
| Energia cinética média | 0,000130546571803653 | 0,000130505022211154 |
| Enstrofia média | 0,0369426424706780 | 0,0369426424706779 |

[RESULTADO EXPERIMENTAL] As correções máximas da projeção foram 0,001709460403292 em $u$ e 0,001601063386880 em $v$. A diferença máxima entre vorticidades original e projetada foi $6{,}66\times10^{-16}$, coerente com o rotacional nulo de um gradiente discreto. O máximo positivo de vorticidade inicial está em $y=0{,}578125$ e o mínimo em $y=0{,}421875$, afastados dos centros gaussianos especificados. A velocidade horizontal projetada interpolada nesses vértices é aproximadamente $0{,}02929671$, menor que a velocidade no ponto médio, aproximadamente $0{,}08741420$.

[INTERPRETAÇÃO] A velocidade $0{,}08824969$ é a do ponto entre os vórtices; não é a velocidade dos extremos de vorticidade. O deslocamento dos extremos já no estado inicial e a velocidade local menor ajudam a interpretar uma propagação mais lenta do que a estimativa ingênua $u(0{,}25,0{,}5)T$. Isso não explica, por si só, a diferença com a figura impressa.

## Auditoria do avanço e dos fatores

[RESULTADO EXPERIMENTAL] O primeiro estado tem iteração 1 e tempo $\Delta t=0{,}051345$; o segundo, iteração 2 e tempo $2\Delta t=0{,}10269$. Em todos os registros, $|t_n-n\Delta t|<10^{-12}$. O histórico armazenado após o primeiro passo coincide exatamente com os termos convectivos calculados a partir do estado inicial; após o segundo, coincide com os termos recalculados a partir do primeiro estado. Os campos após dois passos coincidem com uma chamada direta `solve_navier_stokes(..., 2)`. Os quatro snapshots e os quadros de animação têm tempos e índices distintos, derivados de estados avançados.

| Diagnóstico de magnitude inicial | Valor máximo |
|---|---:|
| Termo convectivo em $u$ | 0,0331351015097224 |
| Termo convectivo em $v$ | 0,0231921427435616 |
| Parcela solenoidal do termo convectivo em $u$ | 0,0105454222423506 |
| Parcela solenoidal do termo convectivo em $v$ | 0,0100816161045154 |
| Termo viscoso $\Delta_hu/Re$ | 0,0324115589263856 |
| Termo viscoso $\Delta_hv/Re$ | 0,0267179246970755 |

[RESULTADO EXPERIMENTAL] A preparação ADI usa $\kappa=0{,}001$. O coeficiente direcional esperado $\beta=\Delta t/(2Re\,\Delta x^2)$ é $0{,}10515456$ em ambas as direções; um modo de Fourier discreto aplicado ao ADI preparado recuperou $0{,}10515455999998738$. O coeficiente observado confere com a fatoração das equações 12.34–12.36. A convecção possui parcela solenoidal não nula e o histórico mudou após o primeiro passo. Esses ensaios não detectaram anulação indevida da convecção, fator incorreto da viscosidade ou normalização temporal errada.

## Rastreamento e refinamentos

[DECISÃO DE IMPLEMENTAÇÃO] Cada componente subcelular ajusta uma parábola aos valores do extremo discreto e seus dois vizinhos periódicos. O ajuste foi testado em um campo quadrático com extremo conhecido atravessando a junção periódica. As posições são derivadas da vorticidade efetivamente simulada, sem modificar os campos.

| Execução | $N$ | $\Delta t$ | CFL máximo | $x_f$ discreto | $x_f$ subcelular | $\Delta x$ subcelular |
|---|---:|---:|---:|---:|---:|---:|
| $64^2$, original | 40 | 0,051345 | 0,3990886710 | 0,28125 | 0,2790798074 | 0,0290798074 |
| $64^2$, meio passo | 80 | 0,0256725 | 0,1995443355 | 0,28125 | 0,2790793154 | 0,0290793154 |
| $128^2$, CFL compatível | 81 | 0,0253555556 | 0,3960363893 | 0,28125 | 0,2792189389 | 0,0292189389 |

[RESULTADO EXPERIMENTAL] Em todas as execuções, o centro subcelular iniciou em $x=0{,}25$. No caso principal, os núcleos positivo e negativo terminaram em $x=0{,}2790798004$ e $x=0{,}2790798144$, com deslocamentos $0{,}0290798004$ e $0{,}0290798144$. A velocidade média estimada pelo centro subcelular foi $0{,}0141590259$. A diferença entre deslocamento discreto (0,03125) e subcelular (0,02908) é 0,00217, insuficiente para explicar a discrepância visual com a Figura 12.7. Os dois extremos continuam fisicamente identificáveis e se movem juntos para a direita.

| Tempo pedido | Efetivo $64^2/40$ | $x$ subcelular | Efetivo $64^2/80$ | $x$ subcelular | Efetivo $128^2/81$ | $x$ subcelular |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0,250000 | 0 | 0,250000 | 0 | 0,250000 |
| 0,070822 | 0,051345 | 0,251206 | 0,0770175 | 0,251760 | 0,0760667 | 0,251701 |
| 0,92068 | 0,92421 | 0,265992 | 0,92421 | 0,265982 | 0,9128 | 0,266079 |
| 2,0538 | 2,0538 | 0,279080 | 2,0538 | 0,279079 | 2,0538 | 0,279219 |

[LIMITAÇÃO] Os tempos efetivos intermediários variam porque cada trajetória usa passo constante. A tabela compara estados próximos dos mesmos tempos físicos, sem interpolação. Os ensaios de refinamento limitados não demonstram ordem de convergência.

## Código MATLAB original e interpretação

[FONTE] A [página oficial da Springer](https://link.springer.com/book/10.1007/978-0-387-49159-2) informa que os programas MATLAB do livro foram disponibilizados no antigo endereço `www.ann.jussieu.fr/AI2SC` e indica o [arquivo de materiais complementares](https://extras.springer.com/). A busca no repositório não encontrou `NSE_init_KH`, `NSE_init_vortex`, `NSE_QNS` nem arquivos `.m`. O endereço antigo não ficou acessível e não foi possível obter um pacote identificável do capítulo 12 pelo arquivo complementar nesta investigação. Portanto, os parâmetros e o procedimento do programa MATLAB original **não foram auditados diretamente**. Cópias de código de terceiros sem procedência verificada não foram tratadas como fonte primária.

[FONTE] O autor informou que uma simulação independente por transporte de vorticidade pseudoespectral e Runge–Kutta de quarta ordem encontrou a mesma posição final discreta $x=0{,}28125$ nas malhas $64^2$ e $128^2$. O código, campos e métricas dessa simulação não estão neste repositório e não foram verificados nesta auditoria.

[INTERPRETAÇÃO] A formulação inicial, os sinais, os fatores de $1/Re$ e de $\Delta t$, a convecção, a atualização AB2 e o rastreamento passaram nas conferências descritas. Há propagação para a direita, porém a magnitude do avanço continua inferior à que a coluna esquerda da Figura 12.7 sugere visualmente. Sem os campos de referência nem o código MATLAB oficial, a causa dessa diferença permanece **não confirmada**. Nenhum parâmetro, tolerância ou módulo numérico foi alterado para aproximar a figura.

## Reprodutibilidade e checkpoint

[RESULTADO EXPERIMENTAL] O script [`investiga_vortex_dipole_caso3.py`](../analise/investiga_vortex_dipole_caso3.py) gerou [`auditoria.json`](../resultados/caso3_dipolo/investigacao_auditoria.json) e [`trajetorias.csv`](../resultados/caso3_dipolo/investigacao_trajetorias.csv) em um diretório próprio. O experimento original e seus arquivos permaneceram preservados. Comandos:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.analise.investiga_vortex_dipole_caso3
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -p 'test_investiga_vortex_dipole_caso3.py' -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

**Validação numérica:** mantida nos critérios da microetapa 9.8; regressão final 225/225, incluindo os 223 testes anteriores e dois testes novos do ajuste subcelular. **Consistência das equações implementadas:** conferida nos fatores, sinais e termos auditados; não é prova formal de correção de todo o solver. **Propagação física qualitativa:** confirmada para a direita, com núcleos identificáveis. **Reprodução da magnitude da Figura 12.7:** não confirmada. **Pendência científica:** comparar com o programa MATLAB e seus campos, caso um pacote verificável seja obtido.
# Plano de finalização da microetapa 9.8

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12, Exercício 12.6 (p. 276) publica $\psi_0=\pm0{,}01$ para o caso 3; a Figura 12.7 (p. 282) mostra a propagação em $t=0{,}070822$, $0{,}92068$ e $2{,}0538$.

[DERIVAÇÃO] Como $\psi=\psi_0\exp(-r^2/l_v^2)$, as velocidades iniciais $u=\partial_y\psi$ e $v=-\partial_x\psi$ são lineares em $\psi_0$. A projeção inicial é linear. A evolução posterior combina transporte não linear e difusão; portanto, a trajetória alternativa deve ser calculada, não obtida pela multiplicação da trajetória publicada.

[DECISÃO DE IMPLEMENTAÇÃO] A intensidade positiva será um parâmetro da condição inicial, com $0{,}01$ como padrão. O ensaio $0{,}1$ será guardado em diretório próprio e interpretado como hipótese experimental fortemente sustentada, sem atribuir esse valor aos autores. Ambos usarão a mesma malha, $Re$, solver, CFL, tempos solicitados e critérios numéricos já definidos para 9.8.

[DECISÃO DE IMPLEMENTAÇÃO] Antes da execução, exigir para a alternativa campos finitos, divergência $<10^{-10}$, conservação das médias $<10^{-10}$, CFL $\leq0{,}4(1+10^{-12})$, $t_{final}=2{,}0538$ com erro $<10^{-12}$ e quatro snapshots em passos reais. Comparar centros e deslocamentos por método discreto e subcelular; mostrar campos de vorticidade com escala absoluta compartilhada. A proximidade do deslocamento da Figura 12.7, isoladamente, não prova reprodução quantitativa integral.

## Resultados finais das duas configurações

[RESULTADO EXPERIMENTAL] A configuração publicada, cujos campos podem ser recalculados em memória, usa $\psi_0=\pm0{,}01$, 40 passos de $0{,}051345$ e tem CFL máximo $0{,}399088671$. A saída mantida em `vortex_dipole_caso3_psi01/` (*arquivado*: `vortex_dipole_caso3_psi01/`) usa $\psi_0=\pm0{,}1$, 400 passos de $0{,}0051345$, CFL máximo $0{,}399088671$, divergência máxima $7{,}1054\times10^{-15}$ e deriva das médias menor que $3\times10^{-18}$. O erro do tempo final foi $1{,}16\times10^{-14}$. Os critérios numéricos definidos acima foram satisfeitos.

| Tempo solicitado | Tempo efetivo $\pm0{,}01$ | Centro subcelular $\pm0{,}01$ | Tempo efetivo $\pm0{,}1$ | Centro subcelular $\pm0{,}1$ | Figura 12.7, centroide de pixels |
|---:|---:|---:|---:|---:|---:|
| $0{,}070822$ | $0{,}051345$ | $0{,}251206$ | $0{,}071883$ | $0{,}266450$ | $0{,}275582$ |
| $0{,}92068$ | $0{,}924210$ | $0{,}265992$ | $0{,}919076$ | $0{,}392402$ | $0{,}400335$ |
| $2{,}0538$ | $2{,}053800$ | $0{,}279080$ | $2{,}053800$ | $0{,}552198$ | $0{,}561449$ |
| Deslocamento, 1º ao 3º quadro | | $0{,}027874$ | | $0{,}285748$ | $0{,}285867$ |

[RESULTADO EXPERIMENTAL] A vorticidade máxima absoluta no ensaio publicado diminuiu de $1{,}682768$ para $0{,}744887$; na alternativa, de $16{,}827677$ para $7{,}060639$. Os mapas absolutos (*arquivado*: `vortex_dipole_caso3_psi01/figuras/comparacao_vorticidade_absoluta.png`) compartilham uma escala de cor entre os casos e evidenciam a diferença de intensidade. Os mapas normalizados (*arquivado*: `vortex_dipole_caso3_psi01/figuras/comparacao_vorticidade_normalizada.png`) dividem cada caso pelo seu próprio máximo inicial para expor a geometria e a translação. O gráfico das trajetórias (*arquivado*: `vortex_dipole_caso3_psi01/figuras/comparacao_trajetorias.png`) mostra a posição discreta em cada passo, os centros subcelulares nos snapshots e os três centroides medidos da figura. Os valores estão em [`comparacao_casos.json`](../resultados/caso3_dipolo/investigacao_comparacao_casos.json).

[RESULTADO EXPERIMENTAL] A alternativa produziu quatro snapshots de vorticidade (*arquivado*: `vortex_dipole_caso3_psi01/figuras/`) em $t=0$, $0{,}071883$, $0{,}919076$ e $2{,}0538$, e o GIF (*arquivado*: `vortex_dipole_caso3_psi01/figuras/propagacao_dipolo_caso3.gif`) contém 80 estados calculados, de $t=0$ ao tempo final, com escala de cor fixa. A configuração original e seus arquivos não foram reexecutados nem sobrescritos nesta finalização.

[INTERPRETAÇÃO] O deslocamento da hipótese $\psi_0=\pm0{,}1$ coincide com o medido na Figura 12.7 até cerca de $1{,}2\times10^{-4}$, ao passo que o caso publicado avança aproximadamente dez vezes menos. As posições absolutas têm diferença de cerca de $0{,}009$, dependente também do método de localizar o centro nos pixels impressos e na malha. A hipótese de intensidade efetiva dez vezes maior é fortemente sustentada pelos experimentos, mas não foi publicada explicitamente pelos autores. Essa coincidência de deslocamento não comprova reprodução quantitativa integral dos campos; o código MATLAB oficial e os dados originais da figura seguem indisponíveis para tal confronto.

## Reexecução da finalização

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.simulacao.simula_vortex_dipole_caso3 --psi0 0.1
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.analise.investiga_vortex_dipole_caso3 --compare
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -q
```

[DECISÃO DE IMPLEMENTAÇÃO] A condição inicial `vortex_dipole` mantém $0{,}01$ como padrão bibliográfico. O comando de simulação sem `--psi0` executa a hipótese $0{,}1$ na única pasta de resultados mantida. Para simular outra intensidade, inclusive $0{,}01$, é obrigatório informar `--output`. A comparação `--compare` recalcula o caso publicado em memória e não recria a pasta removida.

[RESULTADO EXPERIMENTAL] A regressão da finalização anterior aprovou **231/231 testes** com `-W error`: os 229 existentes e dois testes novos de parametrização e exportação do ensaio alternativo. Naquela execução, os dados publicados ainda estavam guardados no diretório anterior.

[DECISÃO DE IMPLEMENTAÇÃO] Posteriormente, a pedido do autor, a pasta `resultados/vortex_dipole_caso3/` foi removida. Os valores históricos do ensaio publicado permanecem nesta nota e na investigação aprofundada; os únicos campos completos e animação do caso 3 mantidos no projeto são os da hipótese $\psi_0=\pm0{,}1$.

> Nota da microetapa 9.10: os resultados foram reorganizados em uma pasta por caso ([README](../resultados/README.md)). Os itens marcados como *arquivado* ficavam em `experiments/solver/resultados/resultados_anteriores_etapa09.zip`, apagado por decisão do autor em 09/12/2026 por ser redundante. Os dados numéricos, os painéis e os GIFs equivalentes permanecem nas pastas atuais; os PNGs antigos não foram mantidos.
