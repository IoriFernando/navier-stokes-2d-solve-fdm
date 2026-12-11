# Etapa 11 — Refinamento de malha

[FONTE] A estimativa de erro por malhas sucessivas parte da expansão do erro
de truncamento das diferenças finitas, apresentada em LeVeque, *Finite
Difference Methods for Ordinary and Partial Differential Equations* (2007,
cap. 1, seções 1.1–1.3), já usada na
[seção 2.8](../capitulos/2-fundamentação/2.8-erro-e-convergencia-numerica.md).
Roache (1998, *AIAA Journal* 36(5), 696–702) separa duas atividades:

- verificação do código, feita contra uma solução conhecida;
- verificação do cálculo, feita por estimativa do erro com refinamento de
  malha quando não há solução exata.

A etapa usa as duas: Taylor–Green para o código e os casos físicos para o
cálculo.

[DERIVAÇÃO] Se $q_h=q+Ch^r+o(h^r)$ para um campo suave, então:

$$
q_h-q_{h/2}\approx C\,h^r(1-2^{-r}),
\qquad
\log_2\frac{\|q_h-Rq_{h/2}\|}{\|q_{h/2}-Rq_{h/4}\|}\approx r .
$$

Aqui, $R$ é a transferência para a malha grossa. Sem solução exata, a
diferença contra a malha mais fina $q_{h_{\min}}$ subestima o erro das malhas
próximas dela. Por isso a malha mais fina não é tratada como exata, e as
diferenças sucessivas são registradas junto com a diferença contra a
referência.

[DERIVAÇÃO] Com $\delta t$ fixo em todas as malhas, o erro temporal
$O(\delta t^2)$ das velocidades é aproximadamente comum às malhas. As
diferenças entre malhas medem, então, a parte espacial. A pressão do método é
defasada de meio passo, e sua parte temporal é de primeira ordem nessa métrica
(seção 3.8). Por isso o erro espacial da pressão usa a combinação
$2p(\delta t/2)-p(\delta t)$.

## Microetapas

| Microetapa | Conteúdo | Evidência |
| --- | --- | --- |
| 11.1 — Auditoria | experimentos das etapas 9 e 10 reaproveitáveis; nenhum campo fora de $64^2$ salvo | [Registro, seção 11.1](../../../experiments/refinamento/registros/resultado-refinamento-etapa11.md) |
| 11.2 — Protocolo | malhas, $\delta t$, casos, perfil Release; restrições do KH e do dipolo | seção 11.2 do registro; `experiments/refinamento/comum/protocolo.py` |
| 11.3 — Infraestrutura | execução retomável, transferência escalonada, métricas e figuras | `experiments/refinamento/`; `tests/test_refinamento.py` (14 testes) |
| 11.4 — Taylor–Green | $16^2$–$256^2$, erros contra a solução analítica, pressão bruta e alinhada | seção 11.4; `resultados/taylor_green_erros.csv` |
| 11.5 — Casos físicos | KH $16^2$–$128^2$ e dipolo $32^2$–$256^2$; diferenças entre malhas, conservação, núcleos, $\delta t/2$, Python × Fortran | seção 11.5; `resultados/casos_*.csv` |
| 11.6 — Consolidação | CSV e JSON consolidados, figuras, metodologia 3.6–3.9 | `resultados/refinamento.json`; esta nota |

## Decisões

[DECISÃO DE IMPLEMENTAÇÃO] Decisões da etapa:

- $N$ é o número de células, de pontos primários por direção e a dimensão de
  todos os arrays da malha periódica escalonada;
- no KH, $N_x=N_y$ preserva $\Delta x=2\Delta y$;
- Taylor–Green usa $\delta t=1/160$ até $128^2$ e $1/320$ em $256^2$ (CFL
  $\approx0{,}255$), com execuções em $\delta t/2$ e $\delta t/4$ em cada malha;
- casos físicos usam um único $\delta t$ por caso, decidido pela política CFL
  da etapa 9 na malha mais fina admitida, e uma verificação $\delta t/2$ nessa
  malha;
- a transferência usa média $2\times2$ para $p$ e $\chi$, média de duas faces
  para $u$ e $v$ e injeção para $\omega$;
- a ordem dos resultados não é estimada aqui; as razões ficam marcadas como
  preliminares;
- nenhum critério das etapas anteriores foi alterado. Por isso o KH ficou em
  $128^2$ no Fortran e $64^2$ no Python, e o $\chi$ do dipolo, cuja faixa inicial
  tem 21 colunas, não é comparado entre malhas.

## Resultados principais

[RESULTADO EXPERIMENTAL] Taylor–Green:

- razões entre 1,9958 e 2,0038 para $u$, $v$, $\omega$ e a pressão alinhada;
- frações temporais $\le1{,}14\times10^{-3}$;
- divergência normalizada $\le1{,}06\times10^{-16}$;
- erros finais iguais aos das etapas 9 e 10.13 em 94 de 96 valores; os outros
  dois diferem em $\le1{,}31\times10^{-16}$ relativo;
- Python × Fortran $\le8{,}53\times10^{-14}$.

[RESULTADO EXPERIMENTAL] Dipolo ($\psi_0=0{,}1$, hipótese):

- diferença relativa contra $256^2$ de $u$: 0,0879 ($32^2$), 0,0215 ($64^2$)
  e 0,00438 ($128^2$);
- razões sucessivas de 1,955 a 1,974.

[RESULTADO EXPERIMENTAL] KH:

- diferença relativa de $\omega$ contra $128^2$: 0,771 ($16^2$), 0,431
  ($32^2$) e 0,118 ($64^2$);
- razão de 1,58 a 2,18 só na última transição.

[RESULTADO EXPERIMENTAL] Nos dois casos físicos:

- divergência $\le8{,}6\times10^{-13}$;
- deriva de massa de $\chi$ $\le4{,}4\times10^{-16}$;
- CFL dentro do alvo;
- equivalência Python × Fortran em 7 de 7 malhas comuns, com diferença
  $\le3{,}43\times10^{-14}$.

[INTERPRETAÇÃO] Taylor–Green e o dipolo indicam comportamento compatível com
segunda ordem espacial nas malhas ensaiadas. O KH só se aproxima desse regime
entre $64^2$ e $128^2$. Em $16^2$ e $32^2$, a camada de cisalhamento não é
resolvida, e aparecem oscilações e $\chi$ fora da faixa inicial. As diferenças
entre linguagens são ao menos oito ordens de grandeza menores que as
diferenças de discretização. Esta é uma conclusão preliminar: a etapa 12
estimará as ordens.

## Limitações

[LIMITAÇÃO] Limites desta etapa:

- a malha mais fina é a referência dos casos físicos, não solução exata;
- o KH não passou de $128^2$;
- $\chi$ do dipolo depende da malha;
- $\psi_0=0{,}1$ é hipótese;
- $G$ não foi recalibrado fora de $64^2$;
- tempos de parede preliminares (execução única e processos simultâneos);
- memória não medida;
- posição dos núcleos com resolução de $\Delta x$.

## Checkpoint da etapa 11

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA (11.1–11.6), com o KH limitado a $128^2$ (Fortran) e
  $64^2$ (Python) pelo critério de divergência inicial da etapa 9.
- **IMPLEMENTADO:** `experiments/refinamento/` (protocolo, retomada,
  transferência, execuções Taylor–Green e casos físicos, análise e figuras);
  `tests/test_refinamento.py`.
- **VALIDADO:**
  - 14/14 testes novos;
  - critérios da etapa 9 em todas as execuções;
  - reprodução dos erros das etapas 9 e 10.13;
  - frações temporais medidas;
  - equivalência Python × Fortran em todas as malhas comuns.
- **EVIDÊNCIAS:** `experiments/refinamento/registros/resultado-refinamento-etapa11.md`;
  `experiments/refinamento/resultados/` (JSON, 5 CSVs, 47 execuções e 10
  figuras).
- **METODOLOGIA:** 3.6, 3.7, 3.8 e 3.9.
- **DECISÕES:** $\delta t$ fixo por caso; malha mais fina como referência
  numérica; transferência escalonada; pressão alinhada; Fortran Release
  principal.
- **PENDÊNCIAS:**
  - ordens observadas definitivas (etapa 12);
  - benchmarks de tempo e memória (etapa 13);
  - decisão sobre um critério de divergência inicial escalado para o KH acima
    de $128^2$, se desejado.
- **PRÓXIMO PASSO:** Etapa 12 — Erro e convergência.
