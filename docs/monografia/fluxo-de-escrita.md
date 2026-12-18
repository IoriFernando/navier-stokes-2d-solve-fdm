# Fluxo de escrita da monografia

## Três níveis de texto

1. **Registro técnico.** Mantenha uma nota por implementação ou análise, com hipótese, formulação, teste, comando, saída e pendências. Use [[docs/modelos/registro-de-etapa|o modelo de registro técnico]].
2. **Rascunho.** Use o [[docs/monografia/mapa-da-monografia|mapa]] para abrir o índice do capítulo. Transforme os registros aprovados em parágrafos na nota da subseção numerada correspondente.
3. **Texto definitivo:** revise coerência, citações, notação, numeração de figuras e formato exigido pela instituição. Só incorpore resultados com evidência reproduzível.

## Nomenclatura comum aos capítulos

Use os símbolos abaixo de forma consistente na fundamentação, na metodologia e nos resultados. $I$ atua sobre campos; $I_N$ é sua representação matricial para $N=N_xN_y$ pontos independentes.

| Símbolo | Significado |
| --- | --- |
| $N_x,N_y$ | Quantidade de pontos independentes. |
| $L_x,L_y$ | Dimensões do domínio. |
| $\Delta x,\Delta y$ | Espaçamentos espaciais. |
| $\delta t$ | Passo temporal. |
| $\delta u$ | Variável incremental. |
| $\Delta$ | Laplaciano contínuo. |
| $\Delta_h$ | Laplaciano discreto. |
| $D_{xx,h}$ | Operador discreto horizontal. |
| $D_{yy,h}$ | Operador discreto vertical. |
| $I$ | Operador identidade. |
| $I_N$ | Matriz identidade. |
| $r_x,r_y$ | Coeficientes direcionais. |
| $a_C$ | Coeficiente central. |
| $\mathbf L_h$ | Matriz do Laplaciano discreto. |
| $\mathbf A$ | Matriz global de Helmholtz. |
| $\mathbf x$ | Vetor de incógnitas incrementais. |
| $\mathbf b$ | Vetor de termos conhecidos. |

## Origem de cada afirmação

Use as marcas do [[docs/roteiro-de-desenvolvimento|roteiro]] nos registros de trabalho:

- `[FONTE]`: afirmação de referência bibliográfica, com obra e página ou seção.
- `[DERIVAÇÃO]`: passo matemático deduzido, com hipóteses explícitas.
- `[DECISÃO DE IMPLEMENTAÇÃO]`: escolha de algoritmo, precisão, contorno ou tolerância.
- `[RESULTADO EXPERIMENTAL]`: valor obtido, ligado a comando, parâmetros e arquivo de saída.
- `[INTERPRETAÇÃO]`: conclusão extraída dos resultados, com seus limites.

Essas marcas servem para rastrear a autoria da afirmação durante a escrita. Na versão final, converta o registro em citação, demonstração, descrição metodológica ou discussão conforme o caso.

## Da implementação ao registro técnico

1. Localize a seção no mapa e leia o critério de aceite no [[docs/roteiro-de-desenvolvimento|roteiro de desenvolvimento]].
2. Registre fontes em [[docs/modelos/ficha-de-fonte|fichas]] e derive as equações antes de implementar.
3. Relacione a nota técnica aos arquivos de `src/`, `tests/` ou `experiments/`.
4. Execute a validação e registre os resultados com [[docs/modelos/registro-experimental|o modelo experimental]]. Se a execução falhar ou faltar uma dependência, registre o impedimento e mantenha a validação pendente.
5. Só então atualize o estado da seção no mapa e escreva o parágrafo da monografia correspondente.

Não duplique o código inteiro no texto de trabalho quando um caminho e a versão do repositório bastarem. Figuras legadas do calor ficam em `figures/`; as demais figuras experimentais estão nas pastas correspondentes de `experiments/`. Registros e configurações também permanecem em `experiments/`. Para localizar a evidência de cada subseção, use a [matriz de evidências](matriz-de-evidencias.md).
