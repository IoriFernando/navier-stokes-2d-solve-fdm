# Microetapa 9.5 — Simulação do caso 2 de Kelvin–Helmholtz

## Formulação e critérios

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12: CFL (equação 12.58, p. 264), vorticidade (12.59–12.60, p. 265), condição inicial (12.62–12.64, p. 266), segundo caso do Exercício 12.6 (p. 276), discussão física (seção 12.9, p. 279) e Figura 12.6 (p. 281). A legenda da Figura 12.6 diz “Run case 1”, mas a razão $\lambda_x/L_x=0{,}25$ nela indicada corresponde ao caso 2 do exercício. Somente a coluna de vorticidade em $t=0{,}15$, $0{,}45$ e $0{,}875$ é comparada; o escalar passivo com $Pe=1000$ não foi implementado.

[DECISÃO DE IMPLEMENTAÇÃO] Usar $[0,2)\times[0,1)$, $64\times64$ células independentes, $Re=1000$, CFL de referência $0{,}1$, $U_0=1$, $P_j=20$, $R_j=0{,}25$, $A_x=0{,}5$ e $\lambda_x=0{,}5$. Assim, $\Delta x=0{,}03125$, $\Delta y=0{,}015625$, $\nu=0{,}001$ e $L_x/\lambda_x=4$. A projeção inicial é a mesma adaptação metodológica do caso 1; a pressão inicial é nula e não recebe o potencial da projeção. O primeiro passo usa a partida convectiva por Euler do solver e os seguintes usam AB2.

[DERIVAÇÃO] O limite inicial $\Delta t_{\rm CFL}=0{,}1/[\max|u_0|/\Delta x+\max|v_0|/\Delta y]$ usa os máximos globais nas faces, uma cota conservadora para o máximo local da soma na equação 12.58. O intervalo-base de $0{,}025$ e um número inteiro $m$ de passos por intervalo permitem atingir os índices $0$, $6m$, $18m$ e $35m$ sem alterar o passo durante AB2. O CFL é medido a cada passo e a trajetória completa é repetida se exceder $0{,}1(1+10^{-12})$.

[DECISÃO DE IMPLEMENTAÇÃO] Critérios prévios: divergência inicial projetada inferior a $10^{-12}$, divergência em toda a trajetória inferior a $10^{-10}$, desvio de cada média de velocidade inferior a $10^{-10}$, campos $u$, $v$ e $p$ finitos, tempos de saída com erro inferior a $10^{-12}$ e CFL máximo no limite acima. Uma figura do livro não fornece campo de referência para erro quantitativo; a comparação visual é qualitativa.

## Execução e resultados

Na raiz do repositório, com `.venv` (Python 3.10.11, NumPy 2.2.6, Matplotlib 3.10.9):

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.simulacao.simula_kelvin_helmholtz_caso2
```

[RESULTADO EXPERIMENTAL] A regressão inicial aprovou 197 testes. Os sete testes novos do caso 2 aprovaram individualmente. A regressão completa após a implementação aprovou 204 testes, com zero reprovações.

| Métrica | Resultado medido |
| --- | ---: |
| $\Delta t_{\rm CFL}$ inicial | 0,0020645814923244354 |
| Primeira tentativa: passos por $0{,}025$ e CFL máximo | 13; 0,11646482851647845 |
| Tentativa aprovada: passos por $0{,}025$ e CFL máximo | 17; 0,08906024818436427 |
| $\Delta t$ constante aprovado | 0,0014705882352941176 |
| Número de passos | 595 |
| Tempo final efetivo | 0,8749999999999972 |
| Maior divergência na execução | $1{,}7053025658242404\times10^{-13}$ |
| Energia cinética média inicial e final | 0,24124332655265288; 0,22505211780473638 |
| Enstrofia média inicial e final | 14,624369917434823; 6,938538326030246 |
| Tempo computacional das duas tentativas, sem exportação gráfica | 3,937466699999277 s |

| Tempo solicitado | Mínimo de $\omega$ | Máximo de $\omega$ |
| ---: | ---: | ---: |
| 0 | −29,060134015882422 | 29,06013401588242 |
| 0,15 | −21,62565596378758 | 21,625655963787604 |
| 0,45 | −16,781158070675044 | 16,781158070675033 |
| 0,875 | −14,024810971421246 | 14,024810971421239 |

[RESULTADO EXPERIMENTAL] O JSON (*arquivado*: `kelvin_helmholtz_caso2/configuracao.json`) guarda parâmetros, versões e as duas tentativas; o CSV (*arquivado*: `kelvin_helmholtz_caso2/diagnosticos.csv`) contém 596 registros, inclusive $t=0$; o NPZ (*arquivado*: `kelvin_helmholtz_caso2/campos.npz`) guarda os quatro instantâneos completos e 101 quadros de vorticidade. Foram gerados nove PNGs do caso e um GIF de $t=0$ a $0{,}875$ (*arquivado*: `kelvin_helmholtz_caso2/figuras/vorticidade_t000_t0875.gif`) sem isolinhas, com escala fixa. A paleta `jet` aproxima as cores da coluna de vorticidade da Figura 12.6: azul para $\omega<0$, verde próximo de zero e amarelo/vermelho para $\omega>0$. A mudança da paleta não altera os campos ou diagnósticos numéricos.

*Figura arquivada: `kelvin_helmholtz_caso2/figuras/evolucao_vorticidade.png`.*

## Comparação com o caso 1 e com a Figura 12.6

[RESULTADO EXPERIMENTAL] A figura comparativa (*arquivado*: `kelvin_helmholtz_caso2/figuras/comparacao_casos_t000_t045.png`) usa uma única escala de vorticidade para os dois casos nos tempos comuns $t=0$, $0{,}15$ e $0{,}45$. A tabela CSV (*arquivado*: `kelvin_helmholtz_caso2/comparacao_casos.csv`) reúne CFL, divergência, energia, enstrofia e vorticidade máxima absoluta nesses tempos. Os dados do caso 1 foram apenas lidos; seus arquivos não foram regravados. Os tempos finais $1{,}05$ e $0{,}875$ não são comparados como se fossem coincidentes.

| Tempo | Energia média caso 1 | Energia média caso 2 | Enstrofia média caso 1 | Enstrofia média caso 2 |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0,24523143571007291 | 0,24124332655265288 | 14,624369917434823 | 14,624369917434823 |
| 0,15 | 0,2414021733675567 | 0,23741913523190084 | 11,33545553250756 | 11,308721323229896 |
| 0,45 | 0,23556149180910477 | 0,23158103198534202 | 8,579748188950234 | 8,597448795995785 |

*Figura arquivada: `kelvin_helmholtz_caso2/figuras/comparacao_casos_t000_t045.png`.*

[INTERPRETAÇÃO] O caso 1 tem duas perturbações longitudinais no domínio e o caso 2, quatro; em $t=0{,}45$, o segundo caso apresenta quatro núcleos por camada, enquanto o primeiro apresenta dois. Na Figura 12.6, a coluna de vorticidade também mostra quatro estruturas em evolução. A distribuição geral é qualitativamente compatível, mas a posição e a intensidade das cores diferem. Os dois casos também usam CFL e passos distintos; a comparação não isola a contribuição de cada escolha metodológica.

[LIMITAÇÃO] Uma figura impressa não fornece dados para erro numérico. Uma única malha e um único passo aprovado não demonstram convergência. A escala numérica da figura do livro não está disponível; a correspondência de cores é apenas aproximada. O escalar passivo mostrado no livro não foi simulado aqui.

## Checkpoint

**STATUS:** concluída numericamente, com comparação física qualitativa compatível.

**IMPLEMENTADO:** configuração e simulação do caso 2, diagnósticos por passo, quatro snapshots, nove PNGs, um GIF e comparação nos três tempos comuns.

**VALIDADO:** critérios numéricos atendidos na execução; sete testes específicos e 204 testes na regressão completa aprovados.

**EVIDÊNCIAS:** JSON, CSV de 596 registros, NPZ com quatro instantâneos e 101 quadros de vorticidade, dez PNGs e um GIF.

**METODOLOGIA:** seções 3.3, 3.4 e 3.6 do Capítulo 3.

**DECISÕES:** infraestrutura compartilhada parametrizada; passo constante menor após exceder CFL; projeção inicial e pressão nula como no caso 1; comparação apenas nos tempos comuns.

**PENDÊNCIAS:** comparação apenas qualitativa com a figura impressa; refinamento espacial e temporal não realizado nesta microetapa.

**PRÓXIMO PASSO:** microetapa 9.6 — próximo caso físico, após definição de seus critérios.

> Nota da microetapa 9.10: os resultados foram reorganizados em uma pasta por caso ([README](../resultados/README.md)). Os itens marcados como *arquivado* ficavam em `experiments/solver/resultados/resultados_anteriores_etapa09.zip`, apagado por decisão do autor em 09/12/2026 por ser redundante. Os dados numéricos, os painéis e os GIFs equivalentes permanecem nas pastas atuais; os PNGs antigos não foram mantidos.
