# Modelo de trabalho acadêmico (abnTeX2)

Modelo de TCC, monografia ou dissertação nas normas da ABNT, feito com a
classe [abnTeX2](https://www.abntex.net.br/). O texto de exemplo já mostra
capítulos, figura, tabela, equação, citação longa, referências, apêndice e
anexo. Basta substituí-lo pelo seu conteúdo.

## Sumário

1. [Requisitos](#requisitos)
2. [Primeiros passos](#primeiros-passos)
3. [Compilação](#compilação)
4. [Estrutura dos arquivos](#estrutura-dos-arquivos)
5. [Elementos do trabalho](#elementos-do-trabalho)
6. [Como escrever](#como-escrever)
7. [Referências bibliográficas](#referências-bibliográficas)
8. [Formatação ABNT aplicada](#formatação-abnt-aplicada)
9. [Pontos a conferir com a instituição](#pontos-a-conferir-com-a-instituição)
10. [Solução de problemas](#solução-de-problemas)

## Requisitos

- Uma distribuição LaTeX com a classe `abntex2`: TeX Live (testado com o
  TeX Live 2026) ou MiKTeX.
- `latexmk`, que já vem no TeX Live. No MiKTeX, o `latexmk` também precisa de
  um interpretador Perl instalado.
- Opcional: VS Code com a extensão **LaTeX Workshop**.

## Primeiros passos

1. Copie esta pasta e dê à cópia o nome do seu trabalho.
2. Em `main.tex`, preencha os dados usados na capa, na folha de rosto e na
   ficha catalográfica:

   | Comando          | O que preencher                                                     |
   |------------------|---------------------------------------------------------------------|
   | `\titulo`        | Título do trabalho                                                  |
   | `\autor`         | Nome completo; separe o sobrenome com `{}`: `Maria da {}Silva`      |
   | `\orientador`    | Nome e titulação do orientador (o rótulo vai entre colchetes)       |
   | `\coorientador`  | Retire o `%` da linha se houver coorientador                        |
   | `\instituicao`   | Universidade, centro e curso, separados por `\\`                    |
   | `\tipotrabalho`  | Ex.: Trabalho de Conclusão de Curso, Monografia, Dissertação        |
   | `\preambulo`     | Natureza do trabalho, objetivo, instituição e grau pretendido       |
   | `\local`         | Cidade e UF                                                         |
   | `\data`          | Ano de entrega (o padrão `\the\year` usa o ano corrente)            |

3. Edite os elementos pré-textuais em `PreTextuais/` (resumo, abstract,
   agradecimentos, ficha catalográfica, banca na folha de aprovação etc.).
4. Escreva os capítulos em `Textuais/`.
5. Cadastre as referências em `referencias.bib` e as imagens em `FIGURAS/`.

## Compilação

Use **pdfLaTeX + BibTeX**. O estilo de referências do abnTeX2 é um arquivo
BibTeX (`.bst`); não use Biber/BibLaTeX com este modelo.

**VS Code (LaTeX Workshop):** a primeira linha de `main.tex`
(`% !LW recipe = latexmk (pdfLaTeX)`) já escolhe a receita. Basta salvar.

**Terminal**, a partir desta pasta:

    latexmk -pdf -outdir=build main.tex       # compila
    latexmk -c -outdir=build main.tex         # apaga os auxiliares e mantém o PDF
    latexmk -C -outdir=build main.tex         # apaga os auxiliares e o PDF

O PDF é gerado em `build/main.pdf`. O `latexmk` executa pdfLaTeX, BibTeX e
`makeindex` quantas vezes forem necessárias para resolver citações, sumário e
referências cruzadas.

O arquivo `latexmkrc` cria em `build/` as subpastas exigidas pelo `\include`
(`PreTextuais`, `Textuais` e `PosTextuais`). Se você criar outra pasta de
arquivos incluídos, acrescente-a na lista de `make_path` do `latexmkrc`.

## Estrutura dos arquivos

| Caminho              | Conteúdo                                                        |
|----------------------|-----------------------------------------------------------------|
| `main.tex`           | Arquivo principal: classe, dados do trabalho e ordem das partes |
| `estilo.sty`         | Capa, folha de rosto, fontes dos títulos e do sumário, legendas |
| `PacotesBasicos.tex` | Pacotes, citações, margens, espaçamento e recuo de parágrafo    |
| `PreTextuais/`       | Capa, folha de rosto, ficha, aprovação, resumos, listas, sumário|
| `Textuais/`          | Capítulos, numerados no nome do arquivo (`01-`, `02-`...)       |
| `PosTextuais/`       | Apêndices, anexos, glossário e índice remissivo                 |
| `FIGURAS/`           | Imagens (PDF, PNG ou JPG)                                       |
| `referencias.bib`    | Base de referências bibliográficas                              |
| `latexmkrc`          | Configuração do `latexmk`                                       |
| `build/`             | Saída da compilação (gerada; pode ser apagada)                  |

Para mudar a aparência, edite `estilo.sty` e `PacotesBasicos.tex`. Para
incluir conteúdo, edite `main.tex` e os arquivos das pastas.

## Elementos do trabalho

A ordem segue a NBR 14724. Para retirar um elemento opcional, comente
(`%`) a linha correspondente em `main.tex`.

| Parte          | Elemento                    | Arquivo                            | Situação    |
|----------------|-----------------------------|------------------------------------|-------------|
| Pré-textual    | Capa                        | `PreTextuais/Capa.tex`             | Obrigatório |
|                | Folha de rosto              | `PreTextuais/FolhadeRosto.tex`     | Obrigatório |
|                | Ficha catalográfica         | `PreTextuais/FichaCatalografica.tex` | Obrigatório |
|                | Errata                      | `PreTextuais/Errata.tex`           | Opcional (desativada) |
|                | Folha de aprovação          | `PreTextuais/FolhadeAprovacao.tex` | Obrigatório |
|                | Dedicatória                 | `PreTextuais/Dedicatoria.tex`      | Opcional    |
|                | Agradecimentos              | `PreTextuais/Agradecimentos.tex`   | Opcional    |
|                | Epígrafe                    | `PreTextuais/Epigrafe.tex`         | Opcional    |
|                | Resumo                      | `PreTextuais/Resumo.tex`           | Obrigatório |
|                | Resumo em língua estrangeira| `PreTextuais/Abstract.tex`         | Obrigatório |
|                | Listas de ilustrações, tabelas e siglas | `PreTextuais/Listas.tex` | Opcional |
|                | Sumário                     | `PreTextuais/Sumario.tex`          | Obrigatório |
| Textual        | Introdução, desenvolvimento e conclusão | `Textuais/*.tex`       | Obrigatório |
| Pós-textual    | Referências                 | `referencias.bib`                  | Obrigatório |
|                | Glossário                   | `PosTextuais/Glossario.tex`        | Opcional (desativado) |
|                | Apêndices                   | `PosTextuais/Apendices.tex`        | Opcional    |
|                | Anexos                      | `PosTextuais/Anexos.tex`           | Opcional    |
|                | Índice remissivo            | `PosTextuais/IndiceRemissivo.tex`  | Opcional (desativado) |

Observações:

- **Ficha catalográfica:** o arquivo atual é só um modelo. Quando a biblioteca
  fornecer a ficha oficial em PDF, comente o `\include` da ficha em `main.tex`
  e ative a linha `\includepdf{FichaCatalografica}`, com o PDF nesta pasta.
- **Folha de aprovação:** preencha os nomes da banca. Depois da defesa,
  troque o conteúdo do arquivo pela página assinada:
  `\includepdf{FolhadeAprovacaoAssinada.pdf}`.
- **Resumo e abstract:** parágrafo único, de 150 a 500 palavras, seguido das
  palavras-chave separadas por ponto e vírgula e terminadas por ponto
  (NBR 6028).
- **Lista de siglas:** em `PreTextuais/Listas.tex`, uma linha
  `\item[SIGLA] Significado` por sigla, em ordem alfabética.

## Como escrever

### Capítulos e seções

Cada capítulo fica em um arquivo de `Textuais/`. Para criar um novo:

1. crie o arquivo, por exemplo `Textuais/06-Novo.tex`, sem acentos nem espaços
   no nome;
2. acrescente `\include{Textuais/06-Novo}` em `main.tex`, na posição desejada.

Use até cinco níveis de seção, conforme a NBR 6024:

```latex
\chapter{Título}            % 1     NEGRITO E MAIÚSCULAS
\section{Título}            % 1.1   negrito
\subsection{Título}         % 1.1.1 normal
\subsubsection{Título}      % 1.1.1.1 itálico
```

Rotule capítulos, figuras, tabelas e equações com `\label{...}` e
refira-se a eles com `\autoref{...}`, que escreve "Capítulo 2", "Figura 1",
"Tabela 1" ou "Equação 2.1".

### Figuras

A legenda fica acima da ilustração e a fonte abaixo (NBR 14724):

```latex
\begin{figure}[H]
	\centering
	\caption{Título da figura}
	\includegraphics[width=0.6\textwidth]{FIGURAS/arquivo.pdf}
	\fonte{\citeonline{chave}.}          % ou: \fonte{\me{2026}}
	\label{fig:arquivo}
\end{figure}
```

O comando `\me{ano}` escreve "Elaborado pelo autor, ano.", para ilustrações
e tabelas próprias.

### Tabelas

Siga o mesmo padrão: `\caption` acima, `\fonte` abaixo. Use `booktabs`
(`\toprule`, `\midrule`, `\bottomrule`), sem linhas verticais. Veja o exemplo
em `Textuais/03-Metodologia.tex`.

### Equações

```latex
\begin{equation}
	\label{eq:nome}
	f(x) = \sum_{i=1}^{n} a_i x^i
\end{equation}
```

A numeração é por capítulo: (2.1), (2.2)...

### Citações

| Comando                         | Resultado                         | Uso                      |
|---------------------------------|-----------------------------------|--------------------------|
| `\cite{chave}`                  | (SOBRENOME, 2020)                 | Ao final da frase        |
| `\cite[p.~10]{chave}`           | (SOBRENOME, 2020, p. 10)          | Citação direta           |
| `\citeonline{chave}`            | Sobrenome (2020)                  | Autor no corpo da frase  |
| `\citeonline[p.~10]{chave}`     | Sobrenome (2020, p. 10)           | Idem, com página         |
| `\cite{chave1,chave2}`          | (SOBRENOME, 2020; OUTRO, 2021)    | Várias obras             |

Citações diretas com mais de três linhas vão no ambiente `citacao`, que
aplica recuo de 4 cm, fonte menor e espaçamento simples:

```latex
\begin{citacao}
Texto citado literalmente \cite[p.~10]{chave}.
\end{citacao}
```

### Apêndices e anexos

Apêndices são textos do próprio autor e anexos são de terceiros. Cada
`\chapter` dentro de `apendicesenv` ou `anexosenv` vira "APÊNDICE A –
Título", "ANEXO A – Título" e assim por diante.

## Referências bibliográficas

As referências ficam em `referencias.bib`, em ordem alfabética, segundo a
NBR 6023. Só entram na lista as obras citadas no texto.

Tipos de entrada mais usados:

```bibtex
@book{chave,           author, title, edition, publisher, address, year}
@article{chave,        author, title, journal, volume, number, pages, year}
@inproceedings{chave,  author, title, booktitle, address, publisher, pages, year}
@mastersthesis{chave,  author, title, school, address, year, type = {Dissertação (Mestrado em ...)}}
@phdthesis{chave,      author, title, school, address, year}
@misc{chave,           author, title, url, urlaccessdate, year}
```

Cuidados:

- Vários autores são separados por `and`: `Silva, Ana and Souza, Beto`.
- **Autor institucional:** use chaves duplas e maiúsculas,
  `author = {{UNIVERSIDADE ESTADUAL DO MARANHÃO}}`. Sem as chaves duplas, o
  BibTeX trata o nome como pessoa e o inverte ("MARANHÃO, U. E. do").
- **Documentos online:** use os campos `url` e `urlaccessdate`, que geram
  "Disponível em: ... Acesso em: ...". Não escreva esses textos à mão em
  `note` ou `howpublished`.
- Para o estilo numérico em vez do autor-data, troque `[alf]` por `[num]` na
  linha do `abntex2cite` em `PacotesBasicos.tex`.

## Formatação ABNT aplicada

| Requisito                                             | Norma      | Onde está configurado        |
|-------------------------------------------------------|------------|------------------------------|
| Papel A4, fonte 12                                    | NBR 14724  | `main.tex` (`a4paper`, `12pt`) |
| Margens: 3 cm superior e esquerda, 2 cm inferior e direita | NBR 14724 | `PacotesBasicos.tex`     |
| Espaçamento 1,5 no texto                              | NBR 14724  | `PacotesBasicos.tex` (`\OnehalfSpacing`) |
| Espaçamento simples na natureza do trabalho, citações longas, referências e legendas | NBR 14724 | classe e `estilo.sty` |
| Natureza do trabalho alinhada do meio da mancha para a direita | NBR 14724 | `estilo.sty` e `FolhadeAprovacao.tex` |
| Páginas contadas a partir da folha de rosto e numeradas a partir da introdução, no canto superior direito | NBR 14724 | classe abnTeX2 |
| Legenda acima e fonte abaixo das ilustrações e tabelas | NBR 14724 | `estilo.sty` (`\fonte`) |
| Citação longa com recuo de 4 cm e fonte menor         | NBR 10520  | ambiente `citacao`           |
| Seções numeradas, com destaque gradativo dos títulos  | NBR 6024   | `estilo.sty`                 |
| Sumário com a mesma grafia das seções                 | NBR 6027   | `main.tex` (`sumario = abnt-6027-2012`) e `estilo.sty` |
| Resumo em parágrafo único com palavras-chave          | NBR 6028   | `PreTextuais/Resumo.tex`     |
| Referências alinhadas à esquerda; URL sem `< >`       | NBR 6023   | `abntex2cite` e `PacotesBasicos.tex` |

## Pontos a conferir com a instituição

O abnTeX2 segue as normas vigentes até 2018. Confira os itens abaixo com o
manual da sua instituição ou com o orientador:

1. **Caixa alta nas citações (NBR 10520:2023).** A versão de 2023 da norma
   passou a usar maiúsculas e minúsculas no sobrenome dentro dos parênteses,
   como em (Sobrenome, 2020). O `abntex2cite` ainda produz o formato antigo,
   (SOBRENOME, 2020). Muitas instituições aceitam os dois.
2. **"Citado na página..." nas referências.** O pacote `backref` acrescenta
   essa nota a cada referência. Ela ajuda na revisão, mas não faz parte da
   NBR 6023. Para retirá-la, em `PacotesBasicos.tex`, comente:
   - a linha `\usepackage[brazilian,hyperpageref]{backref}`;
   - o bloco "Configurações do pacote backref" (`\backrefpagesname`,
     `\backref` e `\backrefalt`).

   Comentar só o pacote causa erro de compilação.
3. **Impressão só no anverso.** O modelo usa `oneside`, e a ficha
   catalográfica ocupa uma página própria, contada na paginação. Para
   frente e verso, troque `oneside` por `twoside` em `main.tex`; aí a opção
   `openright` passa a iniciar os capítulos em página ímpar.
4. **Fonte dos títulos, recuo de parágrafo (2 cm) e espaço entre
   parágrafos.** A ABNT não fixa esses valores. Ajuste-os em
   `PacotesBasicos.tex` e `estilo.sty` se o manual da instituição pedir outro
   padrão.

## Solução de problemas

| Sintoma                                          | Causa e solução |
|--------------------------------------------------|-----------------|
| Citações aparecem como **?** ou em negrito com a chave | O BibTeX não rodou ou falhou. Compile com `latexmk`, que repete as passagens, e veja `build/main.blg`. |
| BibTeX não encontra o arquivo `.aux`             | Há acento ou espaço no nome de algum `.tex` incluído. No Windows o BibTeX não abre esses arquivos. Renomeie. |
| `I can't write on file 'build/.../arquivo.aux'`  | A subpasta não existe em `build/`. Acrescente-a no `latexmkrc`. |
| Referência nova não aparece                      | Ela precisa ser citada no texto. Para listá-la sem citar, use `\nocite{chave}`. |
| Autor institucional sai invertido                | Use chaves duplas em `author`, como mostrado acima. |
| Avisos `babel: Name 'brazil' is deprecated` e `memoir: \settocpreprocessor is marked deprecated` | Vêm de dentro da classe `abntex2.cls` e não alteram o PDF. Não troque `brazil` por `brazilian` em `main.tex`: o abnTeX2 só configura os nomes em português para `brazil`, e a troca muda "Lista de ilustrações" para "Lista de figuras" e "Referências" para "Referências bibliográficas". |
