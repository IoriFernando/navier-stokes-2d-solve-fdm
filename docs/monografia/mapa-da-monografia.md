# Mapa da monografia

O mapa reúne o sumário de trabalho da monografia. A organização mantém **uma nota por capítulo**, com um título para cada subtópico. Crie uma nota separada apenas quando um assunto exigir derivação, fontes ou registros próprios. As notas de implementação e experimento seguem [[docs/roteiro-de-desenvolvimento|o roteiro de desenvolvimento]] e alimentam os capítulos.

| Capítulo | Roteiro de subtópicos | Situação |
| --- | --- | --- |
| 1. Introdução | [[docs/monografia/capitulos/01-introducao|1.1–1.6]] | Estrutura de escrita; texto a desenvolver. |
| 2. Fundamentação teórica | [[docs/monografia/capitulos/02-fundamentacao|2.1–2.9]] | Thomas, diferenças finitas, malha escalonada e métricas da etapa 3 fundamentados; demais tópicos avançam por etapa. |
| 3. Metodologia | [[docs/monografia/capitulos/03-metodologia|3.1–3.9]] | Implementação Python e validação isolada de Thomas, malha e operadores documentadas. |
| 4. Resultados e discussão | [[docs/monografia/capitulos/04-resultados|4.1–4.9]] | Validações isoladas de Thomas e dos operadores espaciais registradas; solver e casos físicos pendentes. |
| 5. Conclusão | [[docs/monografia/capitulos/05-conclusao|5.1–5.4]] | Depende dos resultados. |

## Material detalhado existente

- Fundamentação: [[docs/monografia/capitulos/02-fundamentacao#2.3 Método das diferenças finitas|diferenças finitas]], [[docs/monografia/capitulos/02-fundamentacao#2.6 Solução de Helmholtz, Poisson, ADI, FFT e Thomas|Thomas]] e [[docs/monografia/capitulos/02-fundamentacao#2.8 Erro e convergência numérica|métricas de erro]].
- Metodologia: [[docs/monografia/capitulos/03-metodologia#3.4 Implementação de referência em Python|descrição da implementação Python]].
- Desenvolvimento: [[docs/monografia/etapas/01-algoritmo-de-thomas|registro da etapa 1]], [[docs/monografia/etapas/02-thomas-periodico|registro da etapa 2]] e [[docs/monografia/etapas/03-malha-e-operadores|checkpoint da etapa 3]].
- Referências: [[docs/referencias/zz-referencias|lista bibliográfica atual]] e PDFs em `docs/referencias/`.

A figura `figures/ComplexidadeThomas.png` ilustra crescimento assintótico; não representa medição de desempenho.

## Regra de crescimento

Escreva primeiro sob o título numerado da nota do capítulo. Se o trecho exigir muitas equações, várias fontes ou revisão independente, crie uma nota em `docs/monografia/secoes/` e deixe no capítulo um resumo e um link para ela. Registros de experimentos permanecem em `experiments/`; o Capítulo 4 usa seus resultados depois de verificados.
