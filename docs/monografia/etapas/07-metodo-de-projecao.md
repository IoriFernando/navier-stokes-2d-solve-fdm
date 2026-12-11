# Etapa 7 — método de projeção (nota retrospectiva R1)

Esta nota organiza a evidência da etapa 7 após o encerramento experimental. Não registra nova implementação ou execução. O [registro de validação](../../../experiments/projection/resultado-validacao.md) conserva as configurações, os limites, a falha inicial, a correção localizada e as saídas originais.

## Fundamentação e relação com o solver

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, capítulo 12, Algoritmo 12.1 (passos C–E) e equações 12.44, 12.49 e 12.53–12.55, conforme identificadas no registro experimental. Consultar o exemplar antes de atribuir páginas no texto final.

[DERIVAÇÃO] Na malha escalonada periódica, $D_hG_h=\Delta_h$. Para a velocidade intermediária $\mathbf q^*$ e o incremento de pressão $\phi$,

$$
\Delta_h\phi=\frac{D_h\mathbf q^*}{\delta t},\qquad
\mathbf q^{n+1}=\mathbf q^*-\delta tG_h\phi,\qquad
p^{n+1}=p^n+\phi-\frac{\delta t}{2\mathrm{Re}}\Delta_h\phi.
$$

Aplicar $D_h$ à correção dá $D_h\mathbf q^{n+1}=\delta t\,r_{\rm orig}$, onde $r_{\rm orig}=D_h\mathbf q^*/\delta t-\Delta_h\phi$. O modo constante de $\phi$ é fixado por média nula. A identidade é discreta e depende da compatibilidade dos operadores; não é uma medição de estabilidade temporal.

[DECISÃO DE IMPLEMENTAÇÃO] `src/python/projection.py` reutiliza Poisson híbrido ou FFT2 preparado. O pequeno ajuste da média do RHS é permitido apenas quando sua escala corresponde ao arredondamento da divergência. Uma média incompatível maior continua a produzir erro. O tratamento foi localizado na integração da projeção e não altera o solucionador de Poisson usado isoladamente.

## Evidências para os capítulos

| Destino | Material verificável |
| --- | --- |
| 2.5 e 2.6 | Identidade $D_hG_h=\Delta_h$, modo constante e formulação do método; fonte Danaila, capítulo 12. |
| 3.2–3.4 | Malha, operações e atualização da pressão; [código](../../../src/python/projection.py) e [procedimento](../../../experiments/projection/resultado-validacao.md). |
| 3.6 e 3.8 | Campos manufaturados T01–T11, normas $L_2$ e $L_\infty$, limites escalados e comparação híbrido–FFT2; [CSV](../../../experiments/projection/resultado-validacao.csv). |
| 4.1 e 4.2 | Tabela de divergência, resíduos, recuperação dos campos e idempotência no registro; [figuras vetoriais](../../../experiments/projection/figures/pdf/). |

## Checkpoint retrospectivo

[RESULTADO EXPERIMENTAL] O registro da microetapa 7.5 relata 47 verificações aprovadas, incluindo 26 primeiras projeções, 13 comparações e seis reaplicações. A suíte daquele momento tinha 113 testes aprovados, dos quais 13 eram novos. A maior divergência final normalizada registrada foi $2{,}18\times10^{-15}$, e a menor redução de divergência significativa, $1{,}18\times10^{13}$. Esses números pertencem às configurações testadas; não foram recalculados em R1.

**🟢 CHECKPOINT — RETROSPECTIVO**
- **STATUS:** CONCLUÍDA nos casos periódicos testados.
- **IMPLEMENTADO:** projeção das velocidades, solução de Poisson e atualização da pressão incremental.
- **VALIDADO:** campos manufaturados, divergência, resíduo, conservação da média de pressão, comparação de dois solucionadores e idempotência.
- **EVIDÊNCIAS:** [registro](../../../experiments/projection/resultado-validacao.md), [CSV](../../../experiments/projection/resultado-validacao.csv) e figuras vinculadas no registro.
- **METODOLOGIA:** 3.2–3.4, 3.6 e 3.8; resultados em 4.1–4.2.
- **DECISÕES:** permitir apenas a correção de compatibilidade compatível com arredondamento; manter a identidade residual calculada com o RHS original.
- **PENDÊNCIAS:** o ensaio isolado não estabelece o limite de estabilidade do avanço completo nem reprodução física de casos do livro.
- **PRÓXIMO PASSO:** etapa 8 — integração do solver, documentada na nota retrospectiva correspondente.
