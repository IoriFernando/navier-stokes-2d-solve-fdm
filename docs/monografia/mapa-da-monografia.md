# Mapa da monografia — organização R1

As implementações e os experimentos estão documentados. Em R2, o Capítulo 1 foi redigido e seus objetivos foram restaurados conforme o pré-TCC. A [matriz de evidências](matriz-de-evidencias.md) liga os objetivos, as implementações e as subseções às fontes, equações, algoritmos, tabelas e figuras. A [auditoria documental](auditoria-documental-r1.md) registra as lacunas e os limites das afirmações, e o [roteiro sequencial](roteiro-de-redacao-r1.md) ordena o trabalho restante.

| Capítulo | Índice real de subseções | Situação editorial |
| --- | --- | --- |
| 1. Introdução | [1.1–1.6](capitulos/1-introdução/01-introducao.md) | Objetivo geral e seis objetivos específicos do pré-TCC preservados em R2; alinhar a pergunta à resposta e aos limites. |
| 2. Fundamentação teórica | [2.1–2.9](capitulos/2-fundamentação/02-fundamentacao.md) | R3 redigiu 2.1, 2.2 e 2.5, completou Poisson/FFT em Markdown, alinhou escalar passivo e revisou estabilidade, erro e desempenho. [Pendências bibliográficas](capitulos/2-fundamentação/pendencias-bibliograficas-r3.md) permanecem registradas. |
| 3. Metodologia | [3.1–3.9](capitulos/3-metodologia/03-metodologia.md) | Estrutura reorganizada pela sequência de implementação e verificação, dos componentes isolados ao solver integrado. O [roteiro por seção](capitulos/3-metodologia/03-metodologia.md#roteiro-por-seção) orienta a redação. O [registro da reorganização](capitulos/3-metodologia/03-metodologia.md#registro-da-reorganização) relaciona a divisão anterior à atual. |
| 4. Resultados e discussão | [4.1–4.9](capitulos/4-Resultados/04-resultados.md) | R5 redigiu e alinhou Markdown e LaTeX com os dados das verificações e simulações. [Pendências R5](capitulos/4-Resultados/pendencias-bibliograficas-r5.md) e limites de KH, pressão, dipolos e desempenho permanecem explícitos. |
| 5. Conclusão | [5.1–5.4](capitulos/5-conclusão/05-conclusao.md) | R6 redigiu e alinhou Markdown e LaTeX: síntese de E1–E14, resposta individual aos seis objetivos originais, limites e propostas futuras. O objetivo de estabilidade e convergência é parcialmente atendido; permanecem as [pendências R5](capitulos/4-Resultados/pendencias-bibliograficas-r5.md). |
| Elementos complementares | [pré-textuais](elementos-complementares/pre-textuais.md) e [pós-textuais](elementos-complementares/pos-textuais.md) | R7 redigiu resumo, *abstract*, palavras-chave, siglas, símbolos e apêndices A–C, revisou o BibTeX e concluiu que não há anexos. Ford, Danaila e Ferziger–Perić foram conferidos; a edição de Metcalf e a ordem dos símbolos seguem nas [pendências R7](elementos-complementares/pendencias-bibliograficas-r7.md). |

## Registros de implementação e análise

| Assunto | Notas |
| --- | --- |
| Sistemas tridiagonais e discretização espacial | [Thomas](etapas/01-algoritmo-de-thomas.md), [Thomas periódico](etapas/02-thomas-periodico.md), [malha e operadores](etapas/03-malha-e-operadores.md) |
| Calor, difusão e Poisson | [calor](etapas/04-equacao-do-calor.md), [ADI/Helmholtz](etapas/05-adi-helmholtz.md), [Poisson](etapas/06-poisson-periodico.md) |
| Integração do solver | [projeção](etapas/07-metodo-de-projecao.md) e [solver Python](etapas/08-solver-navier-stokes.md), notas retrospectivas R1 |
| Casos físicos e transporte passivo | [KH](etapas/09-kelvin-helmholtz.md), [dipolos](etapas/09-dipolo-vortices.md), [escalar](etapas/09-escalar-passivo.md), [consolidação](etapas/09-consolidacao-final.md) |
| Implementação em Fortran e avaliação numérica | [Fortran](etapas/10-implementacao-fortran.md), [refinamento](etapas/11-refinamento-malha.md), [erro/convergência](etapas/12-erro-convergencia.md), [desempenho](etapas/13-desempenho-computacional.md), [ambiente](etapas/14-ambiente-computacional.md) |

As notas de Thomas a Poisson receberam checkpoints retrospectivos. As menções a implementações pendentes registram o estado do projeto na data de cada nota. A auditoria final documentou as lacunas de notas e checkpoints anteriores a R1.

## Regra de redação

Use as notas de `etapas/` e os arquivos de `experiments/` como fonte de dados. Atribua cada afirmação à fonte bibliográfica, derivação, decisão, resultado ou interpretação. Redija primeiro no arquivo Markdown da subseção e só depois transponha a versão revisada para `monografia-latex/Textuais/`. Não trate aproximação visual, ordem aparente ou monitoramento de CFL como demonstração quantitativa integral.
