# Mapa da monografia

O mapa reúne o sumário de trabalho da monografia. A organização mantém **uma nota por capítulo**, com um título para cada subtópico. Crie uma nota separada apenas quando um assunto exigir derivação, fontes ou registros próprios. As notas de implementação e experimento seguem [[docs/roteiro-de-desenvolvimento|o roteiro de desenvolvimento]] e alimentam os capítulos.

| Capítulo | Roteiro de subtópicos | Situação |
| --- | --- | --- |
| 1. Introdução | [[docs/monografia/capitulos/01-introducao|1.1–1.6]] | Estrutura de escrita; texto a desenvolver. |
| 2. Fundamentação teórica | [[docs/monografia/capitulos/02-fundamentacao|2.1–2.9]] | Roteiro de diferenças finitas e texto de Thomas incorporados. |
| 3. Metodologia | [[docs/monografia/capitulos/03-metodologia|3.1–3.9]] | Descrição da implementação Python incorporada; validação do Thomas pendente. |
| 4. Resultados e discussão | [[docs/monografia/capitulos/04-resultados|4.1–4.9]] | Roteiro sem resultados numéricos registrados. |
| 5. Conclusão | [[docs/monografia/capitulos/05-conclusao|5.1–5.4]] | Depende dos resultados. |

## Material detalhado existente

- Fundamentação: [[docs/monografia/capitulos/02-fundamentacao#2.3 Método das diferenças finitas|roteiro de diferenças finitas]] e [[docs/monografia/secoes/algoritmo-de-thomas|texto do algoritmo de Thomas]].
- Metodologia: [[docs/monografia/capitulos/03-metodologia#3.4 Implementação de referência em Python|descrição da implementação Python]].
- Desenvolvimento: [[docs/monografia/etapas/01-algoritmo-de-thomas|registro da etapa 1]].
- Referências: [[docs/monografia/referencias|lista bibliográfica atual]] e PDFs em `docs/referencias/`.

A figura `figures/ComplexidadeThomas.png` ilustra crescimento assintótico; não representa medição de desempenho.

## Regra de crescimento

Escreva primeiro sob o título numerado da nota do capítulo. Se o trecho exigir muitas equações, várias fontes ou revisão independente, crie uma nota em `docs/monografia/secoes/` e deixe no capítulo um resumo e um link para ela. Registros de experimentos permanecem em `experiments/`; o Capítulo 4 usa seus resultados depois de verificados.
