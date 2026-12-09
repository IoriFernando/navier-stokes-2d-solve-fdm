# Microetapa 9.4 — Simulação do caso 1 de Kelvin–Helmholtz

## Formulação e configuração

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12: condição CFL (12.58, p. 264), vorticidade (12.59–12.60, p. 265), condição inicial (12.62–12.64, p. 266), Exercício 12.6 (pp. 275–276) e Figura 12.5 (p. 280). A comparação abaixo usa somente a coluna esquerda de vorticidade dessa figura.

[DECISÃO DE IMPLEMENTAÇÃO] Foi usado $L_x=2$, $L_y=1$, $N_x=N_y=64$, $Re=1000$, CFL de referência $0{,}2$, $U_0=1$, $P_j=20$, $R_j=0{,}25$, $A_x=0{,}5$ e $\lambda_x=1$. A viscosidade adimensional é $1/Re=0{,}001$. A malha contém 64 células independentes por eixo, correspondentes aos 65 pontos primários do capítulo-base. A pressão inicial foi zero; o potencial da projeção prévia não foi empregado como pressão. O escalar passivo não foi simulado.

[DECISÃO DE IMPLEMENTAÇÃO] A projeção inicial, adaptação metodológica do TCC, precede `solve_navier_stokes(..., 0)`. A partir desse estado, `advance_step` usa o histórico convectivo do próprio solver: Euler na partida e AB2 nos passos seguintes. As preparações de ADI e Poisson são reutilizadas em toda execução a passo constante. A vorticidade é avaliada nos vértices com `vorticity`.

[DERIVAÇÃO] Para compatibilidade com a escala de CFL do solver, o limite inicial usa $\max|u_0|/\Delta x+\max|v_0|/\Delta y$. O primeiro candidato, $38$ passos por intervalo de $0{,}15$, respeitou o campo inicial, mas atingiu CFL $0{,}3100326247733209$ durante a evolução. A execução definitiva repetiu toda a trajetória com $60$ passos por intervalo e $\Delta t=0{,}0025$ constante; o CFL máximo foi $0{,}19636065242153378$. O valor de referência $0{,}2$ foi mantido.

## Critérios definidos antes da execução

[DECISÃO DE IMPLEMENTAÇÃO] Exigir divergência máxima inferior a $10^{-10}$, desvio de cada média de velocidade inferior a $10^{-10}$, CFL máximo até $0{,}2$ com margem relativa $10^{-12}$ para arredondamento, campos e diagnósticos finitos e instantes retidos dentro de $10^{-12}$ dos solicitados. A avaliação da evolução física é qualitativa e separada desses critérios. A [nota da etapa](../../../docs/monografia/etapas/09-kelvin-helmholtz.md) registra a teoria e esses limites antes do código.

## Comandos e ambiente

Na raiz do repositório, com `.venv` (Python 3.10.11, NumPy 2.2.6, Matplotlib 3.10.9):

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -p test_kelvin_helmholtz_caso1.py -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.simulacao.simula_kelvin_helmholtz_caso1
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

[RESULTADO EXPERIMENTAL] A regressão inicial da microetapa 9.4 aprovou 187 testes. Após a inclusão do GIF, os dez testes dedicados aprovaram individualmente e a regressão completa aprovou 197 testes, com zero reprovações.

## Resultados da execução definitiva

| Métrica | Resultado medido |
| --- | ---: |
| Dimensão da malha | 64 × 64 |
| Reynolds | 1000 |
| CFL de referência | 0,2 |
| CFL máximo observado | 0,19636065242153378 |
| $\Delta t_{\rm CFL}$ inicial | 0,003968277715550338 |
| $\Delta t$ efetivamente utilizado | 0,0025 |
| Número de passos | 420 |
| Tempo final efetivo | 1,0499999999999887 |
| Divergência máxima inicial | 1,4921397450962104 × 10⁻¹³ |
| Maior divergência na execução | 1,4921397450962104 × 10⁻¹³ |
| Divergência máxima final | 7,105427357601002 × 10⁻¹⁵ |
| Energia cinética média inicial | 0,24523143571007291 |
| Energia cinética média final | 0,22667291532667388 |
| Enstrofia média inicial | 14,624369917434823 |
| Enstrofia média final | 6,533472345697238 |
| Média horizontal inicial | 0,5 |
| Média horizontal final | 0,5 |
| Média vertical final | 4,404571325722362 × 10⁻¹⁹ |
| Tempo computacional das duas tentativas, sem exportação gráfica | 2,5381865999988804 s |

A energia é $\operatorname{média}(u^2+v^2)/2$ com componentes em suas faces nativas; a enstrofia é $\operatorname{média}(\omega^2)/2$ nos vértices. A divergência RMS no CSV é a norma $L_2$ normalizada, ou RMS. O módulo máximo da velocidade é calculado após interpolação das componentes aos centros. O CFL usa a soma conservadora dos máximos nas faces.

| Tempo pedido | Tempo efetivo | Divergência máxima | Vorticidade mínima | Vorticidade máxima | Energia média | Enstrofia média |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0,00 | 0,0 | 1,4921397450962104 × 10⁻¹³ | −29,060134015882422 | 29,06013401588242 | 0,24523143571007291 | 14,624369917434823 |
| 0,15 | 0,15000000000000008 | 7,105427357601002 × 10⁻¹⁵ | −21,64344459974345 | 21,643444599743418 | 0,2414021733675567 | 11,33545553250756 |
| 0,45 | 0,45000000000000034 | 7,105427357601002 × 10⁻¹⁵ | −16,875863205489672 | 16,87586320548968 | 0,23556149180910477 | 8,579748188950234 |
| 1,05 | 1,0499999999999887 | 7,105427357601002 × 10⁻¹⁵ | −14,867080085164062 | 14,867080085164083 | 0,22667291532667388 | 6,533472345697238 |

## Arquivos produzidos

Os dados ficam em resultados/kelvin_helmholtz_caso1 (*arquivado*: `kelvin_helmholtz_caso1`): `configuracao.json` guarda parâmetros, tolerâncias, versões, tempos, as duas tentativas e os tempos da animação; `diagnosticos.csv` guarda 421 linhas, inclusive $t=0$; `campos.npz` guarda coordenadas, campos originais, quatro instantâneos de $u$, $v$, $p$ e $\omega$, além de 71 campos de vorticidade necessários para reproduzir o GIF. As nove figuras PNG a 300 DPI estão em figuras (*arquivado*: `kelvin_helmholtz_caso1/figuras`): quatro mapas individuais, um painel comparativo e as séries de energia, enstrofia, divergência e CFL.

[DECISÃO DE IMPLEMENTAÇÃO] A animação de vorticidade (*arquivado*: `kelvin_helmholtz_caso1/figuras/vorticidade_t000_t105.gif`) percorre $t=0$ a $1{,}05$ com 71 quadros calculados pelo solver, um a cada seis passos de $\Delta t=0{,}0025$, exibidos a 10 quadros por segundo. O campo $\omega(t)$ ocupa todo o quadro. A escala é simétrica e fixa, igual à dos mapas PNG, de modo que a redução da intensidade de vorticidade ao longo do tempo também permanece visível. A paleta `jet` aproxima as cores da coluna de vorticidade da Figura 12.5: azul para $\omega<0$, verde próximo de zero e amarelo/vermelho para $\omega>0$. Essa alteração é apenas visual; os campos e diagnósticos numéricos não mudam. O primeiro tempo efetivo foi $0$ e o último $1{,}0499999999999887$.

*Figura arquivada: `kelvin_helmholtz_caso1/figuras/vorticidade_t000_t105.gif`.*

*Figura arquivada: `kelvin_helmholtz_caso1/figuras/evolucao_vorticidade.png`.*

## Avaliação física e limites

[INTERPRETAÇÃO] Em $t=0{,}15$, as duas camadas de cisalhamento com vorticidade de sinais opostos apresentam ondulações. Em $t=0{,}45$, as ondulações aumentam. Em $t=1{,}05$, aparecem núcleos enrolados em duas ondas ao longo do domínio, com continuidade visual nas bordas periódicas. Esses aspectos são compatíveis qualitativamente com a coluna esquerda da Figura 12.5; a posição das estruturas e a intensidade das cores diferem. A escala cromática foi fixada simetricamente em todos os nossos mapas, e a projeção inicial modifica o campo de partida em relação à formulação direta do livro.

[LIMITAÇÃO] Não há campos numéricos de referência da figura para calcular erro. Uma execução não demonstra convergência espacial ou temporal, nem isola a contribuição de cada escolha metodológica para as diferenças visuais. Não se pode atribuí-las exclusivamente à projeção inicial.

## Checkpoint

**STATUS:** concluída numericamente, com comparação física qualitativa compatível.

**IMPLEMENTADO:** execução do caso 1, diagnósticos por passo, quatro snapshots, nove PNGs e GIF de vorticidade entre $t=0$ e $1{,}05$.

**VALIDADO:** 197 testes executados e aprovados; nenhum reprovado. CFL, divergência, finitude, médias e tempos atenderam aos limites definidos antes da execução; o GIF contém 71 quadros.

**EVIDÊNCIAS:** CSV de 421 registros, NPZ com quatro instantâneos e 71 quadros de vorticidade, configuração JSON, nove PNGs, um GIF e tabelas acima.

**METODOLOGIA:** seções 3.1, 3.3, 3.4 e 3.6 do Capítulo 3.

**DECISÕES:** projeção inicial própria do TCC; pressão inicial nula; passo constante reduzido de 38 para 60 passos por intervalo após observar CFL acima de 0,2 na primeira tentativa.

**PENDÊNCIAS:** comparação apenas qualitativa com a figura impressa; refinamentos e atribuição das diferenças visuais não realizados nesta microetapa.

**PRÓXIMA MICROETAPA:** 9.5 — Simulação do caso 2 de Kelvin–Helmholtz; aguardará revisão dos resultados.

> Nota da microetapa 9.10: os resultados foram reorganizados em uma pasta por caso ([README](../resultados/README.md)). Os itens marcados como *arquivado* ficavam em `experiments/solver/resultados/resultados_anteriores_etapa09.zip`, apagado por decisão do autor em 09/12/2026 por ser redundante. Os dados numéricos, os painéis e os GIFs equivalentes permanecem nas pastas atuais; os PNGs antigos não foram mantidos.
