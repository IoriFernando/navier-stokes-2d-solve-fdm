# Resultados das simulações de Navier–Stokes

Uma pasta por caso físico do capítulo 12 de Danaila et al.

| Pasta | Figura do livro | Configurações (sufixo dos arquivos) |
|---|---|---|
| [caso1_kelvin_helmholtz](caso1_kelvin_helmholtz/) | [Fig. 12.5](caso1_kelvin_helmholtz/figuras/figura_12_5.png) | única |
| [caso2_kelvin_helmholtz](caso2_kelvin_helmholtz/) | [Fig. 12.6](caso2_kelvin_helmholtz/figuras/figura_12_6.png) | única |
| [caso3_dipolo](caso3_dipolo/) | [Fig. 12.7](caso3_dipolo/figuras/figura_12_7.png) | `_psi001` ($\psi_0=\pm0{,}01$, publicado) e `_psi01` ($\pm0{,}1$, hipótese) |
| [caso4_colisao](caso4_colisao/) | [Fig. 12.8](caso4_colisao/figuras/figura_12_8.png) | `_psi001` e `_psi01` |
| [consolidacao_etapa09](consolidacao_etapa09/) | — | tabelas de validação, convergência e inventário |
| [taylor_green](taylor_green/) | — | GIFs da vorticidade e do escalar passivo (64², $Re=10$, $Pe=1000/(2\pi)$, mesmo Péclet de malha dos casos físicos, $\Delta t=0{,}01$, $t\le10$; faixa central inicial, escolha de visualização), gerado por `experiments.solver.simulacao.anima_taylor_green` para o aplicativo desktop |

A pasta [figuras da consolidação](consolidacao_etapa09/figuras/) reúne cópias das quatro figuras de comparação com o livro e os seis painéis de quatro instantes. Os painéis incluem $t=0$ e mostram vorticidade à esquerda e escalar à direita:

| Configuração | Painel de quatro instantes |
|---|---|
| Caso 1 | [Painel](consolidacao_etapa09/figuras/painel_4_instantes_caso1.png) |
| Caso 2 | [Painel](consolidacao_etapa09/figuras/painel_4_instantes_caso2.png) |
| Caso 3A, $\psi_0=\pm0{,}01$ | [Painel](consolidacao_etapa09/figuras/painel_4_instantes_caso3_001.png) |
| Caso 3B, $\psi_0=\pm0{,}1$ | [Painel](consolidacao_etapa09/figuras/painel_4_instantes_caso3_01.png) |
| Caso 4A, $\psi_0=\pm0{,}01$ | [Painel](consolidacao_etapa09/figuras/painel_4_instantes_caso4_001.png) |
| Caso 4B, $\psi_0=\pm0{,}1$ | [Painel](consolidacao_etapa09/figuras/painel_4_instantes_caso4_01.png) |

Conteúdo de cada pasta de caso:

- `configuracao*.json`, `diagnosticos*.csv` (todos os passos) e `campos*.npz` ($u,v,p,\omega,\chi$ em $t=0$ e nos três instantes do livro);
- `figuras/figura_12_x.png`: arranjo do livro (três instantes, vorticidade e escalar). Nos casos 3 e 4, usa $\psi_0=\pm0{,}1$;
- `figuras/evolucao_*.png`: séries temporais de energia, enstrofia, divergência, CFL, massa/variância e extremos do escalar; `trajetorias_vorticais*.png` nos casos 3 e 4;
- `figuras/evolucao_vorticidade*.gif`, `evolucao_escalar_passivo*.gif` e `evolucao_combinada*.gif`.

No caso 3, os arquivos `investigacao_*` guardam a auditoria e o estudo da intensidade do dipolo.

A intensidade $\pm0{,}1$ é hipótese experimental; o Exercício 12.6 publica $\pm0{,}01$. Nas figuras do livro, cada painel tem escala própria, como no MATLAB. Nos GIFs, a escala é fixa ao longo da animação. O escalar nunca sofre *clipping*.

O arquivo `resultados_anteriores_etapa09.zip`, com os 201 arquivos anteriores à reorganização, foi apagado em 09/12/2026 por ser redundante. O consolidador não depende mais dele.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.simulacao.simula_casos_completos            # recalcula os seis ensaios e as figuras
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.analise.consolida_etapa09 [p283-200dpi.png]  # audita sem simular
```
