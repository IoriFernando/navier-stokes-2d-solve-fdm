# Referências

> **Nota R7:** o projeto ativo usa `docs/monografia/latex/referencias.bib` e `docs/monografia/latex/IoriFernando-TCC-v1.tex`, não `template/refs.bib` nem `template/modelo_monografia.tex`. Os dados conferidos e as pendências estão em `docs/monografia/elementos-complementares/pendencias-bibliograficas-r7.md`. As instruções abaixo valem quanto à sintaxe de citação.

Lista de trabalho para a monografia. Conferir dados bibliográficos e páginas citadas antes da versão final. Os PDFs consultados estão em `docs/referencias/`.

## Como usar no texto em LaTeX

O modelo em `template/modelo_monografia.tex` carrega `\usepackage[alf]{abntex2cite}` e termina com `\bibliographystyle{abntex2-alf}` e `\bibliography{refs}`. A lista final de referências é gerada a partir de `template/refs.bib`: este arquivo Markdown serve para conferir fontes e preparar as entradas, mas não é lido automaticamente pelo LaTeX. A chave entre chaves em uma entrada BibTeX liga a fonte às citações no `.tex`.

Por exemplo, depois de conferir os dados no exemplar, uma entrada para o livro de Press et al. pode ser registrada em `template/refs.bib` assim:

```bibtex
@book{press2007,
  author    = {Press, William H. and Teukolsky, Saul A. and Vetterling, William T. and Flannery, Brian P.},
  title     = {Numerical Recipes: The Art of Scientific Computing},
  edition   = {3},
  address   = {Cambridge},
  publisher = {Cambridge University Press},
  year      = {2007}
}
```

No corpo do texto, use a mesma chave. `\cite{press2007}` produz uma chamada entre parênteses; `\citeonline{press2007}` insere o autor na frase. Para apontar um trecho específico, acrescente a página ou seção no argumento opcional:

```tex
O sistema periódico exige um tratamento próprio \cite{press2007}.
Segundo \citeonline{press2007}, os coeficientes dos cantos alteram a matriz.
O procedimento é apresentado por \citeonline[p.~79]{press2007}.
```

Os exemplos mostram apenas a sintaxe; confira no livro se a afirmação e a página citadas correspondem ao trecho usado. O número da página da **citação direta** pertence à chamada no texto, não à entrada bibliográfica do livro inteiro. As chaves `press2007` desses exemplos ainda precisam ser inseridas em `template/refs.bib`; as entradas atuais desse arquivo pertencem ao modelo de monografia e não representam automaticamente as fontes deste TCC.

## Como fazer citação direta

Citação direta reproduz as palavras da fonte. Antes de inseri-la, transcreva o trecho literalmente, confira pontuação e página no exemplar consultado e registre esses dados na [[docs/modelos/ficha-de-fonte|ficha de fonte]]. Os textos entre colchetes abaixo são **marcadores de preenchimento**, não transcrições de Press et al.

Para **até três linhas**, mantenha a transcrição no parágrafo, entre aspas duplas, com autor, ano e página. No LaTeX, as aspas tipográficas podem ser escritas com dois acentos graves para abrir e dois apóstrofos para fechar:

```tex
Segundo \citeonline[p.~79]{press2007}, ``[trecho literal conferido na fonte]''.
```

Para **mais de três linhas**, use um parágrafo próprio, sem aspas, com recuo de 4 cm à esquerda, fonte 10, espaçamento simples e indicação da página. O trecho abaixo funciona com `report` e `setspace`, já usados no modelo:

```tex
\begin{list}{}{\setlength{\leftmargin}{4cm}\setlength{\rightmargin}{0pt}}
\item\relax
\begin{singlespace}
\fontsize{10}{12}\selectfont
[Transcrição literal de mais de três linhas, conferida no original.]
\cite[p.~79]{press2007}
\end{singlespace}
\end{list}
```

`p.~79` é um exemplo de sintaxe, não uma página atribuída ao marcador de texto. Substitua pelo local exato da passagem. Se omitir palavras da fonte, marque a supressão com `[...]`; identifique acréscimos seus entre colchetes. Para fonte sem paginação, identifique uma seção ou outro localizador disponível e verificável. Ao traduzir uma passagem, identifique a tradução e preserve o original na ficha de fonte.

O [Manual de Normalização para Trabalhos Acadêmicos da UEMA, 6ª edição (2026), seções 4 e 5](https://www.ppgeo.uema.br/wp-content/uploads/2026/05/Manual-Normalizacao_UEMA_260521_153544.pdf) orienta a lista de referências e a apresentação das citações curtas e longas. A [documentação do `abntex2cite`, seção 4.2](https://tug.ctan.org/macros/latex/contrib/abntex2/doc/abntex2cite-alf.pdf) confirma a sintaxe de `\cite`, `\citeonline` e seus argumentos de página. Como a documentação do pacote é anterior ao manual da UEMA de 2026, confira a aparência das citações e da lista no PDF final conforme as orientações do curso.

## Como gerar as referências ao final do PDF

Mantenha no fim do `.tex` os comandos já existentes no modelo:

```tex
\bibliographystyle{abntex2-alf}
\bibliography{refs}
```

Com `modelo_monografia.tex` e `refs.bib` na pasta `template/`, a sequência usual de compilação, a partir dela, é `pdflatex modelo_monografia.tex`, `bibtex modelo_monografia`, `pdflatex modelo_monografia.tex` e `pdflatex modelo_monografia.tex`. A primeira passagem coleta as chaves citadas; o BibTeX monta a lista; as passagens finais resolvem as referências cruzadas. No PDF, confira se cada chamada aponta para uma entrada completa e se os dados, a grafia dos autores e o estilo estão corretos. Entradas do `.bib` que não forem citadas normalmente não aparecem na lista final.

Em uma compilação mínima com o pacote do projeto, o título gerado foi “Referências Bibliográficas”. O manual da UEMA de 2026 apresenta “REFERÊNCIAS”. Para usar esse título no modelo, inclua no preâmbulo, após carregar `babel`:

```tex
\addto\captionsbrazil{\renewcommand{\bibname}{REFERÊNCIAS}}
```

Esse ajuste muda o título, não as demais regras do estilo bibliográfico. O teste também mostrou sobrenomes em maiúsculas nas chamadas entre parênteses; compare a saída completa com os exemplos do manual da UEMA antes de entregar a versão final.

## Referências de trabalho a conferir

As linhas entre parênteses abaixo são lembretes de chamadas autor–data, não comandos LaTeX nem substitutos das entradas em `refs.bib`. Revise edição, ano, autoria, grafia e URL no exemplar ou na fonte original antes de criar cada entrada BibTeX.

(MALISKA, 2004)
MALISKA, Clovis Raimundo. Transferência de calor e mecânica dos fluidos computacional. 2. ed. Rio de Janeiro: LTC, 2004.


(DANAILA et al., 2007)
DANAILA, Ionut; JOLY, Pascal; KABER, Sidi Mahmoud; POSTEL, Marie. An introduction to scientific computing: twelve computational projects solved with MATLAB. New York: Springer, 2007.

(LEVEQUE, 2007)
LEVEQUE, Randall J. Finite difference methods for ordinary and partial differential equations: steady-state and time-dependent problems. Philadelphia: Society for Industrial and Applied Mathematics, 2007.

**Uso na etapa 3:** diferenças finitas e erros de truncamento por Taylor, capítulo 1, seções 1.1–1.3, pp. 5–9, conferidas no exemplar em `docs/referencias/`.

(FORD, 2015)
FORD, William. Numerical linear algebra with applications: using MATLAB. 1. ed. Amsterdam: Academic Press, 2015.


(NUMPY DEVELOPERS, 2026)
NUMPY DEVELOPERS. NumPy Documentation. [S. l.], 2026. Disponível em: https://numpy.org/doc/stable/. Acesso em: 8 out. 2026.

(PRESS et al., 2007)
PRESS, William H.; TEUKOLSKY, Saul A.; VETTERLING, William T.; FLANNERY, Brian P. Numerical recipes: the art of scientific computing. 3. ed. Cambridge: Cambridge University Press, 2007.

(FERZIGER; PERIĆ, 2002).
FERZIGER, Joel H.; PERIĆ, Milovan. Computational Methods for Fluid Dynamics. 3. ed. Berlin: Springer, 2002.

**Uso na etapa 3:** disposição escalonada de pressão e velocidade, seção 7.2.2, pp. 166–167. Exemplar em `docs/referencias/Computational methods for fluid dynamics.pdf`; dados da edição conferidos na [página da Springer](https://link.springer.com/book/10.1007/978-3-642-56026-2). A periodicidade e as coordenadas adotadas no projeto são descritas com Danaila et al., capítulo 12, seção 12.4.
