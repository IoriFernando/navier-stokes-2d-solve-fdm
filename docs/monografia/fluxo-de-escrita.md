# Fluxo de escrita da monografia

## Três níveis de texto

1. **Registro técnico:** mantenha uma nota por microetapa, com hipótese, formulação, implementação, teste, comando, saída e pendências. Use [[docs/modelos/registro-de-etapa|o modelo de etapa]].
2. **Rascunho:** transforme registros aprovados em parágrafos sob o subtópico da nota de capítulo indicada em [[docs/monografia/mapa-da-monografia|o mapa]]. Assuntos extensos podem ter uma nota em `docs/monografia/secoes/`, ligada ao capítulo correspondente.
3. **Texto definitivo:** revise coerência, citações, notação, numeração de figuras e formato exigido pela instituição. Só incorpore resultados com evidência reproduzível.

## Origem de cada afirmação

Use as marcas do [[docs/roteiro-de-desenvolvimento|roteiro]] nos registros de trabalho:

- `[FONTE]`: afirmação de referência bibliográfica, com obra e página ou seção.
- `[DERIVAÇÃO]`: passo matemático deduzido, com hipóteses explícitas.
- `[DECISÃO DE IMPLEMENTAÇÃO]`: escolha de algoritmo, precisão, contorno ou tolerância.
- `[RESULTADO EXPERIMENTAL]`: valor obtido, ligado a comando, parâmetros e arquivo de saída.
- `[INTERPRETAÇÃO]`: conclusão extraída dos resultados, com seus limites.

Essas marcas servem para rastrear a autoria da afirmação durante a escrita. Na versão final, converta o registro em citação, demonstração, descrição metodológica ou discussão conforme o caso.

## Ciclo de uma microetapa

1. Localize a seção no mapa e leia o critério de aceite no [[docs/roteiro-de-desenvolvimento|roteiro de desenvolvimento]].
2. Registre fontes em [[docs/modelos/ficha-de-fonte|fichas]] e derive as equações antes de implementar.
3. Relacione a nota técnica aos arquivos de `src/`, `tests/` ou `experiments/`.
4. Execute a validação e registre os resultados com [[docs/modelos/registro-experimental|o modelo experimental]]. Se a execução falhar ou faltar dependência, anote a falha sem aprovar a etapa.
5. Só então atualize o estado da seção no mapa e escreva o parágrafo da monografia correspondente.

Não duplique o código inteiro no texto de trabalho quando um caminho e a versão do repositório bastarem. Figuras ficam em `figures/`; registros e configurações de experimentos ficam em `experiments/`.
