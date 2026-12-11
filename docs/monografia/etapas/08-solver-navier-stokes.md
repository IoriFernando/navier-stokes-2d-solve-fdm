# Etapa 8 — solver de Navier–Stokes 2D (nota retrospectiva R1)

Esta síntese foi montada a partir de registros experimentais concluídos. Não houve testes, experimentos ou mudanças de código em R1. Os procedimentos completos permanecem nos registros vinculados abaixo.

## Formulação e dependências

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, capítulo 12, Algoritmo 12.1 e equações 12.9, 12.31–12.36, 12.44–12.55 e 12.58–12.60, conforme a [auditoria da etapa 9](../../../experiments/solver/registros/resultado-consolidacao-etapa09.md). Conferir a paginação no exemplar usado antes da redação definitiva.

[DERIVAÇÃO] O passo combina convecção conservativa $H^n$, extrapolação Adams–Bashforth de segunda ordem, parte difusiva de Crank–Nicolson resolvida por ADI, Poisson e correção de projeção. Com $D_hG_h=\Delta_h$, a projeção leva a divergência corrigida ao nível do resíduo discreto de Poisson. Em $H$, o primeiro avanço usa partida de Euler porque não há histórico $H^{n-1}$.

[DECISÃO DE IMPLEMENTAÇÃO] Os módulos Python separam [convecção](../../../src/python/convection.py), [integração temporal](../../../src/python/time_integration.py), [preditor](../../../src/python/predictor.py), [projeção](../../../src/python/projection.py) e [laço do solver](../../../src/python/navier_stokes.py). A pressão bruta da formulação incremental é aproximada no meio do passo; sua ordem temporal no instante final não deve ser confundida com a das velocidades ou com a pressão alinhada.

## Cadeia de validação existente

| Parte | Registro | Seções alimentadas |
| --- | --- | --- |
| Convecção conservativa (8.4) | [erros, conservação e figuras](../../../experiments/operadores/resultado-validacao-conveccao.md) | 2.4, 3.3–3.4, 4.1 |
| Adams–Bashforth (8.6) | [convergência temporal](../../../experiments/operadores/resultado-validacao-ab2.md) | 2.4, 3.3–3.4, 4.1 |
| Preditor ADI (8.8) | [difusão, fatoração e resíduos](../../../experiments/operadores/resultado-validacao-preditor.md) | 2.6, 3.3–3.4, 4.1–4.2 |
| Integração funcional (8.9) | [casos constantes, difusivos e acoplados](../../../experiments/solver/registros/resultado-validacao-integracao.md), [CSV](../../../experiments/solver/registros/resultado-validacao-integracao.csv) | 3.4, 3.6, 3.8, 4.2 |
| Taylor–Green (8.10) | [ensaio analítico, refinamentos e figuras](../../../experiments/solver/registros/resultado-validacao-taylor-green.md), [CSV](../../../experiments/solver/registros/resultado-validacao-taylor-green.csv) | 3.6–3.8, 4.2, 4.4–4.6 |

## Resultados e limites de interpretação

[RESULTADO EXPERIMENTAL] O registro 8.9 aprovou 17 testes novos e 161 na suíte completa daquele momento. No caso constante, $u=2$ e $v=-1$ foram preservados em 100 avanços. Nos casos integrados, as verificações cobriram divergência após a projeção, resíduo, conservação, histórico convectivo e preparação reutilizada.

[RESULTADO EXPERIMENTAL] O registro 8.10 aprovou 12 testes novos e 173 no total daquele momento. Para Taylor–Green periódico, as ordens espaciais e temporais das velocidades ultrapassaram 1,9 nos refinamentos registrados; a pressão bruta apresentou ordem temporal próxima de um. A maior divergência absoluta após a projeção nos 28 ensaios relatados foi $3{,}442\times10^{-15}$. O CFL máximo de 1,017365 ocorreu em um ensaio específico de passo grande.

[INTERPRETAÇÃO] Taylor–Green verifica o modo analítico estudado, mas sua convecção discreta inicial se comporta como gradiente de pressão; não demonstra sozinho a ordem temporal para todo escoamento convectivo. A conclusão de estabilidade é restrita às trajetórias executadas: o limite de estabilidade do solver completo não foi medido. Casos físicos e reprodução do livro pertencem à etapa 9; o Kelvin–Helmholtz não tem regime assintótico de convergência estabelecido nas malhas posteriores.

**🟢 CHECKPOINT — RETROSPECTIVO**
- **STATUS:** CONCLUÍDA nos casos de integração e Taylor–Green registrados.
- **IMPLEMENTADO:** solver incompressível 2D periódico em Python com convecção, AB2, ADI, Poisson e projeção.
- **VALIDADO:** casos isolados, conservação, incompressibilidade, comparação analítica e refinamentos especificados nos registros 8.4–8.10.
- **EVIDÊNCIAS:** cinco registros acima, dois CSVs do solver e [figuras vetoriais](../../../experiments/solver/figures/pdf/).
- **METODOLOGIA:** 3.1–3.4, 3.6 e 3.8; resultados em 4.1–4.6.
- **DECISÕES:** partida de Euler para AB2, pressão bruta distinguida da alinhada e CFL como diagnóstico das execuções.
- **PENDÊNCIAS:** não afirmar limite geral de estabilidade nem convergência ou fidelidade física de KH a partir de Taylor–Green.
- **PRÓXIMO PASSO:** etapa 9 — casos físicos e validação, já documentada nas quatro notas da etapa 9.
