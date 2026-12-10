# Caso 4 — colisão frontal de dois dipolos

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12, Exercício 12.6 (p. 276), seção 12.9 (pp. 278–279) e Figura 12.8 (p. 283). O exercício pede acrescentar um segundo dipolo em sentido contrário. Os centros espelhados e os sinais usados aqui são a decisão de implementação da microetapa 9.7. $\psi_0=\pm0{,}01$ é o valor impresso; $\pm0{,}1$ é hipótese experimental, não valor confirmado pelos autores.

[DECISÃO DE IMPLEMENTAÇÃO] Ambos os ensaios usam $64^2$, $Re=Pe=1000$, CFL $0{,}4$, faixa escalar inicial de 21 colunas e passo fixo. Quatro extremos locais de vorticidade são acompanhados por sinal, com distância periódica e continuidade de posição entre passos. Um extremo adicional só é aceito se superar 10% do pico de seu sinal e estiver a mais de 0,1 do outro; caso contrário, registra-se perda de identificação, sem substituir por um extremo global duplicado.

| Configuração | Passos | $\Delta t$ | CFL máximo | Divergência máxima | Deriva máxima de massa | Extremos não identificados |
|---|---:|---:|---:|---:|---:|---:|
| 4A, $\pm0{,}01$ | 40 | 0,051345 | 0,399727 | $1{,}11\times10^{-15}$ | 0 | 0 |
| 4B, $\pm0{,}1$ | 400 | 0,0051345 | 0,399727 | $8{,}88\times10^{-15}$ | $5{,}55\times10^{-17}$ | 0 |

[RESULTADO EXPERIMENTAL] Em 4A, os centros laterais aproximam-se apenas de $x=0{,}25/0{,}75$ para $0{,}28125/0{,}71875$ até $t=2{,}0538$; não ocorre colisão frontal no intervalo. Em 4B, no tempo efetivo $t=1{,}345239$, os extremos estão perto de $x=0{,}390625$ e $0{,}609375$. No final, agrupam-se em duas linhas próximas de $y=0{,}28125$ e $0{,}71875$, com $x=0{,}40625/0{,}59375$. O padrão é compatível com a troca de parceiros e o avanço perpendicular descritos na seção 12.9. As trajetórias 4A (*arquivado*: `vortex_dipole_caso4_completo/figuras/trajetorias_xy.png`) e 4B (*arquivado*: `vortex_dipole_caso4_psi01_completo/figuras/trajetorias_xy.png`) mostram círculos no início e cruzes no fim.

[RESULTADO EXPERIMENTAL] O escalar permaneceu em $[0,1]$ em 4A. Em 4B, os extremos durante a trajetória foram $-0{,}243777$ e $1{,}150788$; a massa foi conservada. As oscilações são características possíveis do esquema centrado e não foram suprimidas. Os painéis 4A (*arquivado*: `vortex_dipole_caso4_completo/figuras/painel_vorticidade_escalar.png`) e [4B](../resultados/caso4_colisao/figuras/figura_12_8.png) reúnem as duas grandezas nos tempos solicitados, com tempos efetivos registrados em `configuracao.json`.

[INTERPRETAÇÃO] A aprovação numérica dos dois ensaios é separada da concordância física. A configuração 4B mostra qualitativamente colisão e rearranjo dos núcleos, mas o material impresso não fornece campos digitais para comparação quantitativa. A configuração publicada 4A não mostra a colisão até o tempo final solicitado; isso é resultado do intervalo, não falha numérica identificada.

> Nota da microetapa 9.10: os resultados foram reorganizados em uma pasta por caso ([README](../resultados/README.md)). Os itens marcados como *arquivado* ficavam em `experiments/solver/resultados/resultados_anteriores_etapa09.zip`, apagado por decisão do autor em 09/12/2026 por ser redundante. Os dados numéricos, os painéis e os GIFs equivalentes permanecem nas pastas atuais; os PNGs antigos não foram mantidos.
