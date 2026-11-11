# Projeto de monografia — Navier–Stokes por diferenças finitas

Esta é a página de entrada do repositório no Obsidian. O vault é a **pasta raiz do projeto**, que contém `README.md`, `docs/`, `src/` e `experiments/`. Assim, as notas permanecem junto das implementações e das evidências que descrevem.

## Onde começar

- [[docs/monografia/mapa-da-monografia|Mapa da monografia]]: cinco notas de capítulo, subtópicos e material existente.
- [[docs/monografia/fluxo-de-escrita|Fluxo de escrita]]: passagem do registro técnico ao texto final.
- [[docs/monografia/etapas/01-algoritmo-de-thomas|Etapa 1 — algoritmo de Thomas]]: vínculo entre fundamentação, código e validação.
- [[docs/roteiro-de-desenvolvimento|Roteiro de desenvolvimento]]: ordem das microetapas e critérios de progressão.
- [[docs/monografia/referencias|Referências reunidas]]: lista bibliográfica atual, ainda sujeita a conferência.

## Estado atual

[DECISÃO DE IMPLEMENTAÇÃO] O desenvolvimento está na implementação de referência em Python, na etapa do algoritmo de Thomas. O código está em `src/python/thomas.py`; o roteiro de validação está em `experiments/tomas/valida_thomas.py`. A migração para Fortran depende da validação das etapas Python anteriores.

[RESULTADO EXPERIMENTAL] Ainda não há, neste vault, evidência numérica registrada que aprove a etapa. Uma tentativa de executar a validação neste ambiente parou na importação porque o NumPy não estava instalado; veja [[docs/monografia/etapas/01-algoritmo-de-thomas|o registro da etapa]].

## Uso diário

1. Abra esta pasta pelo comando **Abrir pasta como vault** do Obsidian.
2. Para uma nova microetapa, copie [[docs/modelos/registro-de-etapa|o modelo de etapa]] e relacione código, teste, evidências e seções da monografia.
3. Para cada referência utilizada, copie [[docs/modelos/ficha-de-fonte|a ficha de fonte]] e anote página, afirmação e seção apoiada.
4. Para cada execução que produza dados, copie [[docs/modelos/registro-experimental|o registro experimental]] e mantenha saídas reproduzíveis em `experiments/` e figuras em `figures/`.
5. Escreva sob o subtópico da nota de capítulo indicada no [[docs/monografia/mapa-da-monografia|mapa]] e atualize seu estado quando houver texto ou evidência correspondente.

Os modelos são notas Markdown comuns. Para usar o comando **Inserir modelo**, mantenha o plugin nativo **Modelos** ativo e defina `docs/modelos` como pasta de modelos nas configurações do Obsidian.
