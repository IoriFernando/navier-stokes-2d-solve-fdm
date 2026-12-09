# Casos físicos completos — vorticidade e escalar passivo

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12, equação 12.61 (p. 265), Exercício 12.6 (p. 276), seção 12.9 (pp. 278–279) e Figuras 12.5–12.8 (pp. 280–283). Os parâmetros alternativos $\psi_0=\pm0{,}1$ dos dipolos são hipóteses experimentais; o exercício imprime $\pm0{,}01$.

| Configuração | Passos | $\Delta t$ | CFL máximo | Divergência máxima | Deriva máxima de massa | Faixa de $\chi$ observada |
|---|---:|---:|---:|---:|---:|---:|
| [KH 1](../resultados/caso1_kelvin_helmholtz/) | 420 | 0,0025 | 0,196361 | $1{,}49\times10^{-13}$ | $2{,}22\times10^{-16}$ | $[-0{,}063869;1{,}499797]$ |
| [KH 2](../resultados/caso2_kelvin_helmholtz/) | 595 | 0,001470588 | 0,089060 | $1{,}71\times10^{-13}$ | $1{,}11\times10^{-16}$ | $[-0{,}000421;1{,}498926]$ |
| [Dipolo 3A](../resultados/caso3_dipolo/) $\pm0{,}01$ | 40 | 0,051345 | 0,399089 | $9{,}99\times10^{-16}$ | $5{,}55\times10^{-17}$ | $[0;1]$ |
| [Dipolo 3B](../resultados/caso3_dipolo/) $\pm0{,}1$ | 400 | 0,0051345 | 0,399089 | $7{,}11\times10^{-15}$ | $5{,}55\times10^{-17}$ | $[-0{,}244017;1{,}150764]$ |
| [Dipolo 4A](../resultados/caso4_colisao/) $\pm0{,}01$ | 40 | 0,051345 | 0,399727 | $1{,}11\times10^{-15}$ | 0 | $[0;1]$ |
| [Dipolo 4B](../resultados/caso4_colisao/) $\pm0{,}1$ | 400 | 0,0051345 | 0,399727 | $8{,}88\times10^{-15}$ | $5{,}55\times10^{-17}$ | $[-0{,}243777;1{,}150788]$ |

[RESULTADO EXPERIMENTAL] Cada pasta contém `configuracao.json`, `diagnosticos.csv`, `campos.npz` (quatro snapshots com $u,v,p,\omega,\chi$), `frames_animacao.npz` e `figuras/` com mapas individuais, painel de duas colunas, séries diagnósticas e os GIFs `evolucao_vorticidade.gif`, `evolucao_escalar_passivo.gif` e `evolucao_combinada.gif`. Cada GIF tem 80 estados reais quando a execução teve pelo menos 80 passos; os ensaios 3A e 4A têm 41 quadros. A escala cromática fica fixa ao longo de cada animação; a vorticidade usa limites simétricos. Os mapas posicionam a vorticidade nos vértices e $\chi$ nos centros da malha. Os valores fora da faixa inicial estão no CSV e são exibidos sem clipping.

[RESULTADO EXPERIMENTAL] Os snapshots hidrodinâmicos completos dos casos 1, 2 e 3B são idênticos, elemento a elemento, aos dos respectivos ensaios anteriores sem escalar. O caso 3A reproduz a evolução lenta do parâmetro impresso; 3B mostra translação e deformação da faixa em forma semelhante a um cogumelo na [Figura 12.7](../resultados/caso3_dipolo/figuras/figura_12_7.png). No caso 4A, a colisão não ocorre até $t=2{,}0538$. Em 4B, os quatro núcleos aproximam-se, reorganizam-se e avançam sobretudo em $y$, como mostra o [painel de duas colunas](../resultados/caso4_colisao/figuras/figura_12_8.png).

[RESULTADO EXPERIMENTAL] A deriva máxima das médias de velocidade entre os seis ensaios foi $4{,}14\times10^{-18}$. Os 18 GIFs foram abertos até o último quadro após a geração: 80 quadros nos casos 1, 2, 3B e 4B; 41 quadros nos casos 3A e 4A. Os seis painéis PNG também foram verificados.

[INTERPRETAÇÃO] A concordância com as Figuras 12.5–12.8 é qualitativa. Não há arquivos digitais dos campos do livro para calcular erro de reprodução. A coincidência do deslocamento do caso 3B com a Figura 12.7 continua sendo evidência forte da hipótese de intensidade, sem confirmar o parâmetro efetivo usado pelos autores. As oscilações do escalar mostram o limite de monotonicidade do esquema centrado.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.simulacao.simula_casos_completos
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

**CHECKPOINT FINAL DA ETAPA:** seis ensaios completos executados, seis séries de dados e 18 GIFs gerados; critérios numéricos aprovados; regressão final 245/245; comparação física limitada à morfologia e aos tempos impressos. A microetapa 9.10 não foi iniciada.
