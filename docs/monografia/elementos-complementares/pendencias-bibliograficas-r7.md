# R7 — referências, apêndices e anexos

Registro editorial da etapa R7. Resolve as pendências bibliográficas de [R2](../capitulos/1-introdução/pendencias-bibliograficas-r2.md), [R3](../capitulos/2-fundamentação/pendencias-bibliograficas-r3.md), [R4](../capitulos/3-metodologia/pendencias-bibliograficas-r4.md) e [R5](../capitulos/4-Resultados/pendencias-bibliograficas-r5.md) até onde os exemplares locais e os registros de DOI permitiram. R6 não abriu pendência bibliográfica própria. Não houve compilação, teste, experimento nem alteração de código.

## Fontes de conferência

- Exemplares em `docs/referencias/`: folha de rosto e página de créditos lidas diretamente (Ford, Metcalf) ou por imagem das páginas digitalizadas (Ferziger e Perić).
- Registros Crossref dos DOI `10.1007/978-0-387-49159-2` (Danaila et al.), `10.1016/C2011-0-07533-6` (Ford), `10.1093/oso/9780198876571.001.0001` (Metcalf et al.) e `10.1016/j.apnum.2016.07.014` (Fambri e Dumbser), consultados em 10 dez. 2026.

## Pendências resolvidas

| Obra e chave | Divergência registrada | Resolução e evidência |
| --- | --- | --- |
| Ford, `ford2015` | 2014 no nome do PDF e na nota da etapa 1; 2015 no BibTeX (R3–R5). | **2015.** A página de créditos traz "First edition 2015", "Copyright © 2015 Elsevier Inc." e ISBN 978-0-12-394435-1. O 2014 é a data de geração do PDF. DOI acrescentado após conferência no Crossref pelo mesmo ISBN. |
| Danaila et al., `danaila2007` | 2006 no nome do PDF; 2007 no BibTeX; PDF só com o capítulo 12 (R2–R5). | **2007, Springer, New York**, ISBN 978-0-387-30889-0, conforme o Crossref. O 2006 do nome do arquivo não é dado editorial. DOI acrescentado. Os localizadores do capítulo 12 (p. 251–284) continuam válidos. |
| Ferziger e Perić | Sem chave BibTeX; edição não extraída do PDF digitalizado (R3, R4). | **Chave `ferziger2002` criada:** 3. ed. revisada, Springer, Berlin, 2002, ISBN 3-540-42074-6, conforme a folha de rosto ("third, rev. edition") e a página de créditos. A seção 7.2.2 (p. 166–167), citada nos rascunhos 2.4 e 3.2, trata de fato da disposição escalonada. A citação foi inserida no LaTeX 2.4; o LaTeX 3.2 remete à subseção 2.4. |
| Metcalf et al., `metcalf2023` | Pré-TCC cita Metcalf, Reid e Cohen (2018); exemplar local de 2023, com Bader (R2, R3). | **Mantida a edição consultada, de 2023, com os quatro autores.** Autores, editora, série, ISBN e DOI conferidos na página de créditos. A edição de 2018 não foi consultada e não é citada. |
| Fambri e Dumbser, `fambri2016` | Dados da publicação a conferir (R4, R5). | **Confirmados no Crossref:** *Applied Numerical Mathematics*, v. 110, p. 41–74, dez. 2016. |
| Entradas de exemplo | `livro-exemplo`, `artigo-exemplo`, `site-exemplo` no BibTeX (R1, R3). | **Removidas.** Nenhuma era citada. |
| Citações e referências | Correspondência entre `\cite` e BibTeX. | **Conferida estaticamente.** As 14 chaves citadas no LaTeX, mais `ferziger2002`, existem no BibTeX e não há chaves duplicadas. As menções autor–ano dos rascunhos Markdown correspondem a chaves existentes. |

## Pendências que permanecem

| Item | Situação | Providência |
| --- | --- | --- |
| Número da edição de Metcalf et al. | A página de créditos lista oito edições anteriores da série e diz "This edition published 2023", o que daria a 9ª; o prefácio chama o livro de *third edition* de *Modern Fortran Explained*; o Crossref registra edição 6. O BibTeX mantém `edition = {9}`. | Decidir com o orientador qual forma adotar. Não foi escolhida uma por inferência. |
| Forma de responsabilidade de Danaila et al. | O Crossref classifica os quatro nomes como *editor*; o PDF local não tem folha de rosto. | Conferir no exemplar completo se a obra deve ser referenciada por autoria ou por organização. |
| Edição revisada de Ferziger e Perić | O BibTeX registra `edition = {3}`; a forma ABNT "3. ed. rev." depende de como o `abntex2cite` imprime o campo. | Conferir a saída no PDF compilado. |
| `pitac2005` | Entrada mantida, mas não citada no texto atual (a matriz a previa para a seção 1.1). URL e data de acesso não conferidas. | Citar com URL e acesso, ou deixar fora da lista. Por não ser citada, não aparece nas referências. |
| Maliska, LeVeque, Pozrikidis, Press, Harris, Richardson, Charney, Harlow, Chorin, Roache | Os comentários do BibTeX registram conferência anterior em exemplar ou DOI. R7 não refez essa conferência. | Nenhuma, salvo troca de edição. |
| Notas históricas das etapas | `etapas/01-algoritmo-de-thomas.md` (Ford, ano a conferir) e `etapas/10-implementacao-fortran.md` (Danaila et al., 2006) registram o estado da época. | Preservadas como histórico; os dados válidos são os desta tabela e do BibTeX. |
| Lista de trabalho `docs/referencias/zz-referencias.md` | Instruções para `template/refs.bib` e `modelo_monografia.tex`, que não são os arquivos ativos. | Nota acrescentada no topo apontando os arquivos ativos; o corpo não foi reescrito. |
| Ordem da lista de símbolos | Agrupada por tipo; a NBR 14724 pede a ordem de apresentação no texto. | Reordenar após conferir o PDF compilado. |
| Diagramação | Tabelas e listas novas não foram compiladas (R7 não compila). Em especial, a largura da tabela de caminhos do Apêndice C. | Conferir no PDF. |
| Folha de aprovação e ficha catalográfica | Fora do escopo R7; ainda com dados do modelo. | Preencher com a banca e a ficha fornecida pela biblioteca. |
| Marcas `[RESULTADO EXPERIMENTAL]` e `[INTERPRETAÇÃO]` | Ainda presentes em seções LaTeX, por exemplo 5.1 e 5.2. | Conversão em prosa na revisão final do texto, fora de R7. |

## Convenção de citação

Por decisão do autor, o texto LaTeX cita as obras só por autor e ano, sem página, seção, capítulo, número de equação, algoritmo, exercício ou figura do livro. Os localizadores conferidos continuam registrados nos rascunhos Markdown, nas notas das etapas e nos comentários do BibTeX, para rastreabilidade. Nas passagens que dependiam desses números, o texto passou a descrever o objeto (por exemplo, "a figura correspondente de Danaila et al." e os instantes de comparação na tabela de parâmetros da seção 3.1).

## Elementos complementares

- **Resumo e *abstract*:** redigidos a partir das seções 4.5, 4.7, 5.1 e 5.2, com 271 palavras no resumo (NBR 6028: 150 a 500) e cinco palavras-chave. Nenhum número fora do corpo do texto. Rascunho em [pre-textuais.md](pre-textuais.md).
- **Listas:** siglas restritas às usadas no texto, com a expansão dada nele; lista de símbolos acrescentada. As listas de ilustrações e tabelas são geradas automaticamente.
- **Apêndices:** A — algoritmos (Thomas, Thomas periódico, avanço do *solver*); B — instruções de reprodução, resumo do [guia](../../guia-de-reproducao.md); C — rastreabilidade das evidências E1–E14. Rascunho em [pos-textuais.md](pos-textuais.md).
- **Anexos:** nenhum. As Figuras 12.5–12.8 de Danaila et al. são citadas, não reproduzidas. O `\include` dos anexos foi comentado.
