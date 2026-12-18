# Projeto de monografia — Navier–Stokes por diferenças finitas

Esta é a página de entrada do vault local do Obsidian, aberto na **pasta raiz do projeto**. Os links abaixo usam as notas locais de `docs/`. Para consultar essas notas no GitHub, abra a [revisão completa do projeto](https://github.com/IoriFernando/navier-stokes-2d-solve-fdm/tree/904d20c08529ccc331af34e203bd60952ea82653).

## Onde começar

- [[docs/monografia/mapa-da-monografia|Mapa da monografia]] reúne os índices dos cinco capítulos, suas subseções e o material existente.
- [[docs/monografia/fluxo-de-escrita|Fluxo de escrita]]: passagem do registro técnico ao texto final.
- A [[docs/monografia/etapas/01-algoritmo-de-thomas|implementação do algoritmo de Thomas]] relaciona fundamentação, código e validação.
- A [[docs/monografia/etapas/02-thomas-periodico|implementação de Thomas periódico]] documenta a decomposição cíclica e sua validação.
- A [[docs/monografia/etapas/03-malha-e-operadores|implementação da malha e dos operadores]] reúne as verificações dos componentes em Python.
- A [[docs/monografia/etapas/06-poisson-periodico|implementação do Poisson periódico]] compara o solver híbrido e a referência por FFT2.
- O [[docs/roteiro-de-desenvolvimento|roteiro de desenvolvimento]] registra a sequência de implementação e os critérios de verificação.
- [[docs/referencias/zz-referencias|Referências reunidas]]: lista bibliográfica atual, ainda sujeita a conferência.

## Implementações verificadas

[RESULTADO EXPERIMENTAL] Os solvers em Python e Fortran foram verificados nos
casos estudados. O [[docs/resumo-da-implementacao|resumo da implementação]]
reúne os métodos e os resultados. O
[[experiments/consolidacao/registros/resultado-auditoria-final|registro da auditoria]]
documenta os testes e a reprodução das análises.

[RESULTADO EXPERIMENTAL] Os ensaios de sistemas tridiagonais estão nos
registros de [[experiments/tomas/resultado-validacao|Thomas regular]] e de
[[experiments/tomas/resultado-validacao-periodico|Thomas periódico]].

## Uso diário

1. Abra esta pasta pelo comando **Abrir pasta como vault** do Obsidian.
2. Para documentar uma implementação, copie [[docs/modelos/registro-de-etapa|o modelo de registro técnico]] e relacione código, teste, evidências e seções da monografia.
3. Para cada referência utilizada, copie [[docs/modelos/ficha-de-fonte|a ficha de fonte]] e anote página, afirmação e seção apoiada.
4. Para cada execução que produza dados, copie [[docs/modelos/registro-experimental|o registro experimental]] e mantenha saídas reproduzíveis em `experiments/` e figuras em `figures/`.
5. Use o [[docs/monografia/mapa-da-monografia|mapa]] para abrir o índice do capítulo e escreva na nota da subseção correspondente. Atualize o estado no mapa quando houver texto ou evidência.

Os modelos são notas Markdown comuns. Para usar o comando **Inserir modelo**, mantenha o plugin nativo **Modelos** ativo e defina `docs/modelos` como pasta de modelos nas configurações do Obsidian.
