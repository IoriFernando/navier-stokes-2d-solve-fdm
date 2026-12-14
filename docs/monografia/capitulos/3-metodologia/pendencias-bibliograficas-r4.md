# R4 — pendências bibliográficas e de rastreabilidade da metodologia

Este registro acompanha as seções [3.1–3.9](03-metodologia.md), em Markdown e LaTeX. As chaves usadas no LaTeX foram confrontadas estaticamente com [referencias.bib](../../../../monografia-latex/referencias.bib); a existência de uma entrada não resolve edição, ano ou localizador. Os parâmetros e critérios descritos no capítulo provêm do [roteiro](../../../roteiro-de-desenvolvimento.md), das [notas das etapas](../../mapa-da-monografia.md) e dos registros experimentais indicados em cada seção.

| Fonte ou afirmação | Uso no Capítulo 3 | Pendência antes da versão final |
| --- | --- | --- |
| Danaila et al., `danaila2007` | Domínio, malha, equações e configurações dos casos físicos, capítulo 12. | O PDF local contém somente o capítulo 12. Conferir ano, edição e créditos no exemplar completo: o nome do PDF indica 2006, enquanto o BibTeX registra 2007. As páginas citadas são localizadores do capítulo disponível, não conferência da edição completa. |
| Ford, `ford2015` | Sistemas tridiagonais e operação de Thomas, por remissão à fundamentação. | A nota da etapa 1 e o nome do PDF indicam 2014; o BibTeX registra 2015. Conferir edição antes de uniformizar o ano. |
| Ferziger e Perić | Malha escalonada mencionada no Markdown 3.2. | Conferir a edição do exemplar local e criar chave BibTeX somente depois de verificar os dados. O LaTeX 3.2 apoia a descrição em Danaila et al. |
| Fambri e Dumbser, `fambri2016` | Referência analítica complementar de Taylor–Green em 3.6. | A chave já existe no BibTeX e o manuscrito localiza a seção 3.4.2; conferir os dados da publicação na revisão bibliográfica final. |
| Metcalf et al., `metcalf2023`; Harris et al., `harris2020` | Precisão e implementação em Fortran; uso de NumPy na referência Python. | Conferir localizadores da edição local na revisão bibliográfica final. |

O exercício publicado registra $\psi_0=\pm0{,}01$; o valor $\pm0{,}1$ é hipótese experimental e deve permanecer identificado como tal. Os dados digitais dos campos de Kelvin–Helmholtz e do dipolo do livro não estão disponíveis no projeto; a comparação com as figuras é qualitativa. A equivalência Python–Fortran, os indicadores de CFL e as ordens aparentes dos casos físicos não estabelecem, isoladamente, reprodução quantitativa integral, limite de estabilidade ou convergência assintótica. Os números observados pertencem aos registros e à futura discussão do Capítulo 4.
