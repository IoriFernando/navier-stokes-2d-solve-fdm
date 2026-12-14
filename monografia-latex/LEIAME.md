# Monografia em LaTeX (abnTeX2)

Versão LaTeX da monografia do TCC sobre a solução numérica das equações de
Navier–Stokes 2D incompressíveis por diferenças finitas. Usa a classe
[abnTeX2](https://www.abntex.net.br/), nas normas da ABNT.

Esta pasta é uma cópia de `template-abntex2/`, na raiz do repositório. O
modelo original fica intocado como referência, inclusive os exemplos de
figura, tabela, equação e citação longa, que foram retirados dos capítulos
daqui.

O arquivo principal é `IoriFernando-TCC-v1.tex`. Os capítulos e as seções
seguem a mesma estrutura dos rascunhos em Markdown de
`docs/monografia/capitulos/` (ver `docs/monografia/mapa-da-monografia.md`).

## Sumário

1. [Requisitos](#requisitos)
2. [Primeiros passos](#primeiros-passos)
3. [Compilação](#compilação)
4. [Estrutura dos arquivos](#estrutura-dos-arquivos)
5. [Relação com os rascunhos em Markdown](#relação-com-os-rascunhos-em-markdown)
6. [Elementos do trabalho](#elementos-do-trabalho)
7. [Como escrever](#como-escrever)
8. [Referências bibliográficas](#referências-bibliográficas)
9. [Formatação ABNT aplicada](#formatação-abnt-aplicada)
10. [Pontos a conferir com a instituição](#pontos-a-conferir-com-a-instituição)
11. [Solução de problemas](#solução-de-problemas)
12. [Novas versões do documento](#novas-versões-do-documento)

## Requisitos

- Uma distribuição LaTeX com a classe `abntex2`: TeX Live (testado com o
  TeX Live 2026) ou MiKTeX.
- `latexmk`, que já vem no TeX Live. No MiKTeX, o `latexmk` também precisa de
  um interpretador Perl instalado.
- Opcional: VS Code com a extensão **LaTeX Workshop**.

## Primeiros passos

1. Em `IoriFernando-TCC-v1.tex`, preencha os dados usados na capa, na folha de
   rosto e na ficha catalográfica. Eles ainda estão com os valores do modelo:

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

2. Edite os elementos pré-textuais em `PreTextuais/` (resumo, abstract,
   agradecimentos, ficha catalográfica, banca na folha de aprovação etc.).
3. Escreva cada seção no seu arquivo em `Textuais/<capitulo>/`, transcrevendo
   o rascunho `.md` correspondente.
4. Troque as referências de exemplo de `referencias.bib` pelas do trabalho e
   coloque as imagens em `FIGURAS/`.

## Compilação

Use **pdfLaTeX + BibTeX**. O estilo de referências do abnTeX2 é um arquivo
BibTeX (`.bst`); não use Biber/BibLaTeX com este modelo.

**VS Code (LaTeX Workshop):** a primeira linha de `IoriFernando-TCC-v1.tex`
(`% !LW recipe = latexmk`) já escolhe a receita, que compila com pdfLaTeX.
Basta salvar. O arquivo `.vscode/settings.json`, na raiz do repositório,
define `latex-workshop.latex.outDir` como `%DIR%/build`; sem ele, a extensão
gravaria o PDF e os auxiliares soltos nesta pasta, ignorando o `latexmkrc`.
Os capítulos e as seções começam com `% !TEX root = ...`, que aponta para o
arquivo principal; por isso, salvar qualquer um deles também recompila o
documento inteiro.

**Terminal**, a partir de `monografia-latex/`, na raiz do repositório:

    latexmk -pdf       # compila
    latexmk -c         # apaga os auxiliares e mantém o PDF
    latexmk -C         # apaga os auxiliares e o PDF

O PDF é gerado em `build/IoriFernando-TCC-v1.pdf`. O `latexmk` executa
pdfLaTeX, BibTeX e `makeindex` quantas vezes forem necessárias para resolver
citações, sumário e referências cruzadas. Os arquivos `.aux` são gerados
automaticamente durante a compilação. A pasta `build/` está no
`.gitignore` do repositório.

O arquivo `latexmkrc` define:

- `@default_files`: o arquivo principal, para que o `latexmk` funcione sem
  argumentos;
- `$out_dir`: a pasta de saída `build/`;
- `make_path`: as subpastas de `build/` exigidas pelo `\include`
  (`PreTextuais`, `Textuais` e `PosTextuais`).

Se você criar outra pasta de arquivos incluídos com `\include`, acrescente-a
na lista de `make_path`. Pastas de arquivos lidos com `\input`, como as de
seções em `Textuais/`, não precisam ser cadastradas.

## Estrutura dos arquivos

| Caminho                   | Conteúdo                                                        |
|---------------------------|-----------------------------------------------------------------|
| `IoriFernando-TCC-v1.tex` | Arquivo principal: classe, dados do trabalho e ordem das partes |
| `estilo.sty`              | Capa, folha de rosto, fontes dos títulos e do sumário, legendas |
| `PacotesBasicos.tex`      | Pacotes, citações, margens, espaçamento e recuo de parágrafo    |
| `PreTextuais/`            | Capa, folha de rosto, ficha, aprovação, resumos, listas, sumário|
| `Textuais/`               | Um arquivo por capítulo e uma subpasta com as seções de cada um |
| `PosTextuais/`            | Apêndices, anexos, glossário e índice remissivo                 |
| `FIGURAS/`                | Imagens (PDF, PNG ou JPG)                                       |
| `referencias.bib`         | Base de referências bibliográficas                              |
| `latexmkrc`               | Configuração do `latexmk`                                       |
| `build/`                  | Saída da compilação (gerada; pode ser apagada)                  |

A pasta `Textuais/` está organizada assim:

```text
Textuais/
├── 01-Introducao.tex        \chapter + \input das seções 1.1 a 1.6
├── 01-introducao/
│   ├── 1.1-contextualizacao-de-cfd-e-navier-stokes.tex
│   └── ...
├── 02-Fundamentacao.tex     seções 2.1 a 2.10
├── 02-fundamentacao/
├── 03-Metodologia.tex       seções 3.1 a 3.9
├── 03-metodologia/
├── 04-Resultados.tex        seções 4.1 a 4.9
├── 04-resultados/
├── 05-Conclusao.tex         seções 5.1 a 5.4
└── 05-conclusao/
```

Os capítulos entram no arquivo principal com `\include`, que começa uma nova
página e grava um `.aux` próprio em `build/Textuais/`. As seções entram no
capítulo com `\input`, que apenas insere o texto no ponto em que aparece.

Para mudar a aparência, edite `estilo.sty` e `PacotesBasicos.tex`. Para
incluir conteúdo, edite `IoriFernando-TCC-v1.tex` e os arquivos das pastas.

## Relação com os rascunhos em Markdown

Cada arquivo de seção tem o mesmo nome do rascunho `.md` correspondente e
indica sua origem na segunda linha:

```latex
% !TEX root = ../../IoriFernando-TCC-v1.tex
% Rascunho: docs/monografia/capitulos/4-Resultados/4.7-comparacao-python-fortran.md
\section{Comparação Python $\times$ Fortran}
\label{sec:comparacao-python-fortran}
```

| Rascunho (`docs/monografia/capitulos/`) | LaTeX (`Textuais/`)                              |
|-----------------------------------------|--------------------------------------------------|
| `1-introdução/`                         | `01-Introducao.tex` e `01-introducao/`           |
| `2-fundamentação/`                      | `02-Fundamentacao.tex` e `02-fundamentacao/`     |
| `3-metodologia/`                        | `03-Metodologia.tex` e `03-metodologia/`         |
| `4-Resultados/`                         | `04-Resultados.tex` e `04-resultados/`           |
| `5-conclusão/`                          | `05-Conclusao.tex` e `05-conclusao/`             |

Convenções:

- **Nomes sem acentos nem espaços.** As pastas de rascunho usam acentos, as
  do LaTeX não, porque o BibTeX no Windows não abre esses caminhos.
- **Rótulos.** Capítulos usam `cap:<nome>` (`cap:introducao`,
  `cap:fundamentacao`, `cap:metodologia`, `cap:resultados`,
  `cap:conclusao`). Seções usam `sec:<nome do arquivo sem o número>`, por
  exemplo `sec:metodo-das-diferencas-finitas`.
- **Seções ainda vazias.** Os arquivos têm só o título, o rótulo e o
  comentário `% Texto a transcrever do rascunho em Markdown.`.
- **Ao transcrever,** converta a notação do Markdown para LaTeX: `##` vira
  `\subsection`, `$$...$$` vira `equation` com `\label`, links do Obsidian
  (`[[...]]`) viram `\autoref{...}`, e as tags `[FONTE]`, `[DERIVAÇÃO]` etc.
  são removidas do texto final, ficando a citação `\cite{...}` no lugar de
  `[FONTE]`.
- **Nova seção:** crie o `.md` e o `.tex` com o mesmo nome e acrescente o
  `\input` no arquivo do capítulo, na posição desejada.

## Elementos do trabalho

A ordem segue a NBR 14724. Para retirar um elemento opcional, comente
(`%`) a linha correspondente em `IoriFernando-TCC-v1.tex`.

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
  fornecer a ficha oficial em PDF, comente o `\include` da ficha em `IoriFernando-TCC-v1.tex`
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

Cada capítulo fica em um arquivo de `Textuais/`, e suas seções numa subpasta
de mesmo nome em minúsculas. Para criar um novo capítulo:

1. crie o arquivo, por exemplo `Textuais/06-Novo.tex`, sem acentos nem espaços
   no nome, começando com `% !TEX root = ../IoriFernando-TCC-v1.tex`;
2. crie a subpasta `Textuais/06-novo/` para as seções, se houver;
3. acrescente `\include{Textuais/06-Novo}` em `IoriFernando-TCC-v1.tex`, na
   posição desejada.

Para criar uma seção, veja
[Relação com os rascunhos em Markdown](#relação-com-os-rascunhos-em-markdown).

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
em `template-abntex2/Textuais/03-Metodologia.tex`, na raiz do repositório.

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
| Papel A4, fonte 12                                    | NBR 14724  | `IoriFernando-TCC-v1.tex` (`a4paper`, `12pt`) |
| Margens: 3 cm superior e esquerda, 2 cm inferior e direita | NBR 14724 | `PacotesBasicos.tex`     |
| Espaçamento 1,5 no texto                              | NBR 14724  | `PacotesBasicos.tex` (`\OnehalfSpacing`) |
| Espaçamento simples na natureza do trabalho, citações longas, referências e legendas | NBR 14724 | classe e `estilo.sty` |
| Natureza do trabalho alinhada do meio da mancha para a direita | NBR 14724 | `estilo.sty` e `FolhadeAprovacao.tex` |
| Páginas contadas a partir da folha de rosto e numeradas a partir da introdução, no canto superior direito | NBR 14724 | classe abnTeX2 |
| Legenda acima e fonte abaixo das ilustrações e tabelas | NBR 14724 | `estilo.sty` (`\fonte`) |
| Citação longa com recuo de 4 cm e fonte menor         | NBR 10520  | ambiente `citacao`           |
| Seções numeradas, com destaque gradativo dos títulos  | NBR 6024   | `estilo.sty`                 |
| Sumário com a mesma grafia das seções                 | NBR 6027   | `IoriFernando-TCC-v1.tex` (`sumario = abnt-6027-2012`) e `estilo.sty` |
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
   NBR 6023. **Nesta monografia ela está desativada.** Para retirá-la, em
   `PacotesBasicos.tex`, foram comentados:
   - a linha `\usepackage[brazilian,hyperpageref]{backref}`;
   - o bloco "Configurações do pacote backref" (`\backrefpagesname`,
     `\backref` e `\backrefalt`).

   Comentar só o pacote causa erro de compilação.
3. **Impressão só no anverso.** O modelo usa `oneside`, e a ficha
   catalográfica ocupa uma página própria, contada na paginação. Para
   frente e verso, troque `oneside` por `twoside` em `IoriFernando-TCC-v1.tex`; aí a opção
   `openright` passa a iniciar os capítulos em página ímpar.
4. **Fonte dos títulos, recuo de parágrafo (2 cm) e espaço entre
   parágrafos.** A ABNT não fixa esses valores. Ajuste-os em
   `PacotesBasicos.tex` e `estilo.sty` se o manual da instituição pedir outro
   padrão.

## Solução de problemas

| Sintoma                                          | Causa e solução |
|--------------------------------------------------|-----------------|
| Citações aparecem como **?** ou em negrito com a chave | O BibTeX não rodou ou falhou. Compile com `latexmk`, que repete as passagens, e veja `build/IoriFernando-TCC-v1.blg`. |
| BibTeX não encontra o arquivo `.aux`             | Há acento ou espaço no nome de algum `.tex` incluído. No Windows o BibTeX não abre esses arquivos. Renomeie. |
| `I can't write on file 'build/.../arquivo.aux'`  | A subpasta não existe em `build/`. Acrescente-a no `latexmkrc`. |
| Referência nova não aparece                      | Ela precisa ser citada no texto. Para listá-la sem citar, use `\nocite{chave}`. |
| Autor institucional sai invertido                | Use chaves duplas em `author`, como mostrado acima. |
| Avisos `babel: Name 'brazil' is deprecated` e `memoir: \settocpreprocessor is marked deprecated` | Vêm de dentro da classe `abntex2.cls` e não alteram o PDF. Não troque `brazil` por `brazilian` em `IoriFernando-TCC-v1.tex`: o abnTeX2 só configura os nomes em português para `brazil`, e a troca muda "Lista de ilustrações" para "Lista de figuras" e "Referências" para "Referências bibliográficas". |
| Aviso `Empty 'thebibliography' environment`      | Nenhuma obra foi citada ainda. Desaparece no primeiro `\cite`. |

## Novas versões do documento

O sufixo `-v1` identifica a versão do documento. Para iniciar a versão 2:

1. renomeie `IoriFernando-TCC-v1.tex` para `IoriFernando-TCC-v2.tex`;
2. atualize `@default_files` no `latexmkrc`;
3. atualize a linha `% !TEX root = ...` no início dos arquivos de
   `Textuais/` (capítulos e seções).

Para guardar a versão entregue sem renomear arquivos, uma alternativa é
marcá-la no Git (`git tag tcc-v1`).
