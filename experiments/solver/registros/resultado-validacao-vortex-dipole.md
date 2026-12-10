# Microetapa 9.7 — Validação das condições iniciais dos dipolos

## Fonte, configuração e critérios

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12: Figura 12.3 e equações 12.65–12.66 (p. 267), ressalva sobre a construção do dipolo (p. 268), Exercício 12.6 (p. 276) e interpretação física da seção 12.9 (p. 279). As Figuras 12.7 e 12.8 (pp. 282–283) não são comparadas nesta microetapa, que termina em $t=0$.

[DECISÃO DE IMPLEMENTAÇÃO] Os dois casos usam $L_x=L_y=1$, $N_x=N_y=64$, $\Delta x=\Delta y=0{,}015625$, $\psi_0=0{,}01$ e $a=0{,}05$. O caso 3 contém $(+0{,}01,0{,}25,0{,}55)$ e $(-0{,}01,0{,}25,0{,}45)$; o caso 4 acrescenta $(-0{,}01,0{,}75,0{,}55)$ e $(+0{,}01,0{,}75,0{,}45)$. As coordenadas do segundo dipolo são uma escolha do TCC: o exercício determina o sentido oposto, mas não as fixa. A escala de todos os vórtices é $l_v=0{,}14142135623730953$. $Re=1000$, $\nu=0{,}001$ e CFL $0{,}4$ são registrados para o ensaio temporal futuro; não entram na construção de $t=0$.

[DECISÃO DE IMPLEMENTAÇÃO] Antes da execução, os critérios foram fixados em: divergência máxima projetada $<10^{-12}$, variação absoluta de cada média $<10^{-10}$, campos finitos `float64`, preservação das entradas e superposição exata das contribuições na mesma ordem. Para o vórtice isolado, o erro RMS interior de $\omega_h$ em $64^2$ deve ser menor que metade daquele em $32^2$. A comparação usa a expressão analítica derivada das equações 12.65–12.66 e afasta a região avaliada da junção periódica. Os testes de simetria também excluem essa junção, pois a gaussiana original não é estritamente periódica.

## Procedimento

[DECISÃO DE IMPLEMENTAÇÃO] `vortex_dipole` retorna as velocidades originais nas faces. `project_initial_velocity` aplica o Poisson FFT2 e retorna os campos solenoidais. `divergence` e `vorticity` são os operadores discretos existentes. A projeção não altera a pressão nem usa passo temporal. As métricas são calculadas nas posições próprias dos campos. Para os vetores desenhados, $u$ e $v$ são interpoladas para os centros por média das duas faces adjacentes; os mapas de vorticidade permanecem nos vértices e usam uma escala simétrica comum aos campos original e projetado de cada caso. Não foram acrescentados pontos periódicos aos arrays computacionais.

[RESULTADO EXPERIMENTAL] A regressão inicial executou 204 testes, todos aprovados. Os 12 testes novos passaram. A primeira execução dos testes novos revelou uma comparação incorreta de simetria na própria junção periódica; a comparação foi limitada aos pontos interiores, conforme a hipótese já registrada, e então passou. A regressão final aprovou 216 testes, sem falhas.

Comandos executados a partir da raiz do repositório com `.venv`:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -p "test_vortex_initial_conditions.py" -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.validacao.valida_vortex_dipole
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

## Resultados medidos

[RESULTADO EXPERIMENTAL] Os valores abaixo são arredondados apenas para leitura. O [CSV](../resultados/vortex_dipole_initial/metricas.csv) contém os valores completos.

| Métrica | Caso 3 | Caso 4 |
| --- | ---: | ---: |
| Malha | $64\times64$ | $64\times64$ |
| Número de vórtices | 2 | 4 |
| Escala espacial $l_v$ | 0,14142135623730953 | 0,14142135623730953 |
| $u^*$ mínimo | −0,03950811625 | −0,08751046186 |
| $u^*$ máximo | 0,08751078799 | 0,08751046186 |
| $v^*$ mínimo | −0,03380986501 | −0,03388918650 |
| $v^*$ máximo | 0,03380986501 | 0,03388918650 |
| Divergência máxima original | 0,2460771637 | 0,4927965081 |
| Divergência máxima projetada | $8{,}187894807\times10^{-16}$ | $1{,}110223025\times10^{-15}$ |
| Divergência RMS original | 0,01156516633 | 0,02315663235 |
| Divergência RMS projetada | $9{,}253183212\times10^{-17}$ | $1{,}493839323\times10^{-16}$ |
| Correção máxima em $u$ | 0,001709460403 | 0,003393165976 |
| Correção máxima em $v$ | 0,001601063387 | 0,003206245257 |
| Média de $u^*$ | $1{,}946882910\times10^{-7}$ | $5{,}358530798\times10^{-10}$ |
| Média de $u^0$ | $1{,}946882910\times10^{-7}$ | $5{,}358530798\times10^{-10}$ |
| Média de $v^*$ | $-2{,}717426741\times10^{-10}$ | $-5{,}434853482\times10^{-10}$ |
| Média de $v^0$ | $-2{,}717426741\times10^{-10}$ | $-5{,}434853481\times10^{-10}$ |
| Variação da média de $u$ | $1{,}392310407\times10^{-20}$ | $2{,}207765734\times10^{-20}$ |
| Variação da média de $v$ | $4{,}381162114\times10^{-21}$ | $2{,}333807380\times10^{-20}$ |
| Energia cinética original | 0,0001305465718 | 0,0002622492440 |
| Energia cinética projetada | 0,0001305050222 | 0,0002620828173 |
| Enstrofia original | 0,03694264247 | 0,07294499172 |
| Enstrofia projetada | 0,03694264247 | 0,07294499172 |
| $\omega^0$ mínimo | −1,682767687 | −1,682810911 |
| $\omega^0$ máximo | 1,682767687 | 1,682810911 |
| Mudança máxima de vorticidade | $6{,}661338148\times10^{-16}$ | $8{,}881784197\times10^{-16}$ |
| Mudança RMS de vorticidade | $7{,}178296475\times10^{-17}$ | $1{,}015391677\times10^{-16}$ |
| Incompressibilidade após projeção | Aprovada | Aprovada |

[RESULTADO EXPERIMENTAL] Na face de $u$ em $y=0{,}4921875$, o caso 3 deu $u^*(0{,}25,y)=0{,}08751078799>0$. No caso 4, $u^*(0{,}25,y)=0{,}08751046186>0$ e $u^*(0{,}75,y)=-0{,}08751046186<0$. Isso confirma as direções induzidas inicialmente, sem medir deslocamento temporal.

[RESULTADO EXPERIMENTAL] Para um vórtice isolado em $(0{,}5,0{,}5)$, o erro RMS de $\omega_h$ contra a expressão analítica na região interior foi $5{,}6761694313\times10^{-4}$ em $32^2$ e $1{,}4500380089\times10^{-4}$ em $64^2$; razão $0{,}2554606635<0{,}5$. Essa redução é compatível com o truncamento espacial de segunda ordem neste teste, sem demonstrar convergência do solver completo.

## Arquivos e figuras

[RESULTADO EXPERIMENTAL] [Configuração JSON](../resultados/vortex_dipole_initial/configuracao.json), [CSV de métricas](../resultados/vortex_dipole_initial/metricas.csv), campos completos do [caso 3](../resultados/vortex_dipole_initial/campos_caso3.npz) e [caso 4](../resultados/vortex_dipole_initial/campos_caso4.npz), todos em precisão dupla. Os NPZ contêm coordenadas primárias e secundárias, velocidades e vorticidades originais e projetadas e a matriz numérica $(\psi_0,x_v,y_v,l_v)$ de cada vórtice.

| Caso | Velocidade original | Velocidade projetada | Vorticidade antes e depois |
| --- | --- | --- | --- |
| 3 | [PNG](../resultados/vortex_dipole_initial/figuras/caso3_velocidade_original.png) | [PNG](../resultados/vortex_dipole_initial/figuras/caso3_velocidade_projetada.png) | [PNG](../resultados/vortex_dipole_initial/figuras/caso3_vorticidade_comparacao.png) |
| 4 | [PNG](../resultados/vortex_dipole_initial/figuras/caso4_velocidade_original.png) | [PNG](../resultados/vortex_dipole_initial/figuras/caso4_velocidade_projetada.png) | [PNG](../resultados/vortex_dipole_initial/figuras/caso4_vorticidade_comparacao.png) |

![Vorticidade original e projetada do caso 3](../resultados/vortex_dipole_initial/figuras/caso3_vorticidade_comparacao.png)

![Vorticidade original e projetada do caso 4](../resultados/vortex_dipole_initial/figuras/caso4_vorticidade_comparacao.png)

## Interpretação, custo e limites

[DERIVAÇÃO] Se $N=N_xN_y$ e $M$ é o número de vórtices, a avaliação vetorizada dos campos tem custo $O(MN)$; a projeção FFT2 acrescenta $O(N\log N)$. Para $M=2$ ou $4$ fixo, o custo assintótico esperado é $O(N\log N)$. Trata-se de análise algorítmica, não de medição de desempenho.

[INTERPRETAÇÃO] A correção de projeção remove a divergência discreta sem alterar de forma apreciável a vorticidade, como esperado de uma subtração de gradiente consistente com os operadores da malha. A energia sofre pequena redução. Essas observações se referem somente aos campos de $t=0$.

[LIMITAÇÃO] A projeção não transforma a gaussiana original numa função estritamente periódica e não demonstra compatibilidade plena da condição inicial com Navier–Stokes. Não foram simuladas propagação, colisão, escalar passivo ou convergência temporal. A p. 268 da referência usa $L_y\pm a$ em sua descrição genérica, enquanto o exercício da p. 276 usa $L_y/2\pm0{,}05$; a mesma página usa $L_z$ para o comprimento horizontal. Aqui prevalecem os parâmetros explícitos do exercício.

## 🟢 CHECKPOINT 9.7

**STATUS:** concluída para a condição inicial em $t=0$.

**IMPLEMENTADO:** funções analíticas, superposição, configurações 3 e 4, validação e exportação de $t=0$.

**VALIDADO:** 204 testes prévios preservados; regressão final de 216/216 testes aprovados; divergência e médias dentro dos limites.

**EVIDÊNCIAS:** JSON, CSV, dois NPZ, seis PNGs e tabela de métricas acima.

**METODOLOGIA:** seções 3.1, 3.3, 3.4 e 3.6.

**DECISÕES:** segundo dipolo espelhado; projeção inicial independente do tempo; sem periodização artificial.

**PENDÊNCIAS:** revisão dos resultados pelo autor; evolução temporal fora da microetapa.

**PRÓXIMO PASSO:** microetapa 9.8 — Simulação do caso 3: propagação do dipolo de vórtices, após revisão.
