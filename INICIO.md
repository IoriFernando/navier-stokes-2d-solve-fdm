# Projeto de monografia — Navier–Stokes por diferenças finitas

Esta é a página de entrada do repositório no Obsidian. O vault é a **pasta raiz do projeto**, que contém `README.md`, `docs/`, `src/` e `experiments/`. Assim, as notas permanecem junto das implementações e das evidências que descrevem.

## Onde começar

- [[docs/monografia/mapa-da-monografia|Mapa da monografia]] reúne os índices dos cinco capítulos, suas subseções e o material existente.
- [[docs/monografia/fluxo-de-escrita|Fluxo de escrita]]: passagem do registro técnico ao texto final.
- [[docs/monografia/etapas/01-algoritmo-de-thomas|Etapa 1 — algoritmo de Thomas]]: vínculo entre fundamentação, código e validação.
- [[docs/monografia/etapas/02-thomas-periodico|Etapa 2 — Thomas periódico]]: implementação, validação e limites da decomposição cíclica.
- [[docs/monografia/etapas/03-malha-e-operadores|Etapa 3 — malha e operadores]]: implementação Python e validação isolada concluídas nos casos registrados.
- [[docs/roteiro-de-desenvolvimento|Roteiro de desenvolvimento]]: ordem das microetapas e critérios de progressão.
- [[docs/referencias/zz-referencias|Referências reunidas]]: lista bibliográfica atual, ainda sujeita a conferência.

## Estado atual

[DECISÃO DE IMPLEMENTAÇÃO] O desenvolvimento está na implementação de referência em Python. As etapas de Thomas convencional e periódico e a etapa 3 de malha e operadores estão concluídas nos casos testados; a próxima etapa é o problema analítico da equação do calor. As rotinas validadas estão em `src/python/thomas.py`, `src/python/grid.py` e `src/python/operators.py`. A migração para Fortran depende da validação das etapas Python anteriores.

[RESULTADO EXPERIMENTAL] A validação do Thomas não periódico foi registrada em [[experiments/tomas/resultado-validacao|resultado-validacao.md]] e resumida na [[docs/monografia/etapas/01-algoritmo-de-thomas|nota da etapa]].

[RESULTADO EXPERIMENTAL] A validação do Thomas periódico foi registrada em [[experiments/tomas/resultado-validacao-periodico|resultado-validacao-periodico.md]] e resumida na [[docs/monografia/etapas/02-thomas-periodico|nota da etapa 2]].

## Uso diário

1. Abra esta pasta pelo comando **Abrir pasta como vault** do Obsidian.
2. Para uma nova microetapa, copie [[docs/modelos/registro-de-etapa|o modelo de etapa]] e relacione código, teste, evidências e seções da monografia.
3. Para cada referência utilizada, copie [[docs/modelos/ficha-de-fonte|a ficha de fonte]] e anote página, afirmação e seção apoiada.
4. Para cada execução que produza dados, copie [[docs/modelos/registro-experimental|o registro experimental]] e mantenha saídas reproduzíveis em `experiments/` e figuras em `figures/`.
5. Use o [[docs/monografia/mapa-da-monografia|mapa]] para abrir o índice do capítulo e escreva na nota da subseção correspondente. Atualize o estado no mapa quando houver texto ou evidência.

Os modelos são notas Markdown comuns. Para usar o comando **Inserir modelo**, mantenha o plugin nativo **Modelos** ativo e defina `docs/modelos` como pasta de modelos nas configurações do Obsidian.
