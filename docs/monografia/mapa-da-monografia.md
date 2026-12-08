# Mapa da monografia

O mapa reúne o sumário de trabalho da monografia. Cada pasta de capítulo, de `cap1` a `cap5`, contém um índice com links para as notas das subseções numeradas. As notas de implementação e experimento seguem [[docs/roteiro-de-desenvolvimento|o roteiro de desenvolvimento]] e alimentam os capítulos.

| Capítulo | Índice de subseções | Situação |
| --- | --- | --- |
| 1. Introdução | [[docs/monografia/capitulos/cap1/01-introducao\|1.1–1.6]] | Estrutura de escrita; texto a desenvolver. |
| 2. Fundamentação teórica | [[docs/monografia/capitulos/cap2/02-fundamentacao\|2.1–2.9]] | Thomas, diferenças finitas, malha escalonada, métricas da etapa 3 e estabilidade do Euler explícito fundamentados; demais tópicos avançam por etapa. |
| 3. Metodologia | [[docs/monografia/capitulos/cap3/03-metodologia\|3.1–3.9]] | Implementação Python e validação isolada de Thomas, malha, operadores e passo explícito do calor documentadas. |
| 4. Resultados e discussão | [[docs/monografia/capitulos/cap4/04-resultados\|4.1–4.9]] | Validações de Thomas, operadores espaciais e calor explícito registradas; solver e casos físicos pendentes. |
| 5. Conclusão | [[docs/monografia/capitulos/cap5/05-conclusao\|5.1–5.4]] | Depende dos resultados. |

## Material detalhado existente

- Fundamentação: [[docs/monografia/capitulos/cap2/2.3-metodo-das-diferencas-finitas|diferenças finitas]], [[docs/monografia/capitulos/cap2/2.4-discretizacao-espacial-e-temporal|equação do calor e Euler explícito]], [[docs/monografia/capitulos/cap2/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas|Thomas]], [[docs/monografia/capitulos/cap2/2.7-estabilidade-e-condicao-cfl|estabilidade]] e [[docs/monografia/capitulos/cap2/2.8-erro-e-convergencia-numerica|métricas de erro]].
- Metodologia: [[docs/monografia/capitulos/cap3/3.4-implementacao-de-referencia-em-python|descrição da implementação Python]].
- Desenvolvimento: [[docs/monografia/etapas/01-algoritmo-de-thomas|registro da etapa 1]], [[docs/monografia/etapas/02-thomas-periodico|registro da etapa 2]], [[docs/monografia/etapas/03-malha-e-operadores|checkpoint da etapa 3]], [[docs/monografia/etapas/04-equacao-do-calor|etapa 4 validada]] e [[docs/monografia/etapas/05-adi-helmholtz|plano e checkpoint da etapa 5]].
- Referências: [[docs/referencias/zz-referencias|lista bibliográfica atual]] e PDFs em `docs/referencias/`.

A figura `figures/ComplexidadeThomas.png` ilustra crescimento assintótico; não representa medição de desempenho.

## Regra de crescimento

Escreva na nota da subseção numerada. Se ela precisar de uma divisão adicional, mantenha as novas notas na pasta do capítulo e inclua os links na subseção correspondente. Os registros em `experiments/` sustentam os resultados discutidos no Capítulo 4.
