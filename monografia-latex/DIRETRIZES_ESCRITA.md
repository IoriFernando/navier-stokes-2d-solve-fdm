# Diretrizes de escrita da monografia


## Linguagem e organização

- Escreva em português formal e direto. Prefira verbos que descrevam a operação realizada, como discretizar, projetar, comparar e medir. Qualifique afirmações pelo modelo, pelas hipóteses ou pelos ensaios a que se referem.
- Apresente cada sigla na primeira ocorrência relevante, com o termo em português e, quando útil, a expressão original em itálico. Use a mesma tradução, sigla e grafia nas ocorrências seguintes.
- Organize a exposição do contexto para o problema específico. Use subseções com títulos informativos para hipóteses, formulação, discretização ou análise quando a divisão ajudar a leitura.
- Dê ao parágrafo inicial uma função concreta, como definir o objeto de estudo ou situar a escolha numérica. Integre aberturas muito curtas ao primeiro parágrafo substantivo. Evite parágrafos que apenas anunciem o que vem a seguir.
- Desenvolva uma ideia principal por parágrafo. Termine a exposição de um método com o significado do resultado ou com sua função no problema. Use listas para hipóteses, componentes ou passos paralelos quando a enumeração facilitar a leitura.
- Diferencie modelagem, discretização e solução numérica. Diferencie consistência, estabilidade e convergência, assim como verificação numérica e validação física. Enuncie as hipóteses antes de aplicar teoremas ou generalizar observações.

## Notação e desenvolvimento matemático

- Preserve a notação da seção que introduz a grandeza. A seção 2.2 usa `\mathbf{q}=(u,v)`, `p`, `\phi`, `\chi`, `\omega`, `Re` e `Pe`. Na passagem ao discreto, distinga `\Delta` de `\Delta_h` e explicite os espaçamentos `\Delta x`, `\Delta y` e o passo temporal `\delta t`.
- Defina símbolos, índices, escalas e operadores onde entram no raciocínio. Identifique a posição de avaliação na malha escalonada, o nível de tempo e a convenção de sinal sempre que afetarem a leitura da fórmula. Retome a [notação de trabalho](../docs/monografia/fluxo-de-escrita.md) se houver ambiguidade.
- Para apresentar uma formulação, declare o problema e suas hipóteses, escreva a relação em forma compacta, desenvolva os passos que justificam o resultado e interprete os termos. Expanda em componentes quando a forma explícita for necessária para a discretização, para a implementação ou para a compreensão física.
- Em uma derivação por Taylor, indique os pontos usados, a operação que cancela os termos, a derivada aproximada e a ordem do resto. Mantenha distintas a ordem da derivada, a ordem do erro local e a convergência do método completo.
- Na passagem do contínuo ao discreto, identifique a equação de partida, as aproximações espaciais e temporais, os termos explícitos e implícitos e as condições de contorno relevantes. Atribua à fonte a formulação publicada e apresente os passos acrescentados como derivação ou adaptação do trabalho.

## LaTeX, equações e referências

- Use `\section` e `\subsection` conforme a hierarquia real dos capítulos. Preserve os rótulos existentes. Para novos rótulos, use os prefixos locais `sec:`, `subsec:` e `eq:` com identificadores descritivos e únicos.
- Introduza as equações exibidas com uma frase que diga o que a expressão representa e termine em dois-pontos, conforme o padrão da seção 2.3. Mantenha a frase junto ao bloco. Use pontuação quando ela tiver função na leitura e deixe o alinhamento separar fórmulas independentes.
- Depois de uma equação exibida, deixe uma linha em branco no fonte quando o texto seguinte iniciar um novo parágrafo. Se o texto completar a mesma frase, continue imediatamente na linha seguinte ao fechamento do ambiente.
- Use `equation` para uma equação numerada. Use `aligned` dentro dele quando várias linhas pertencerem à mesma equação, e `align` quando as relações precisarem de números próprios. Reserve o modo sem numeração para expressões auxiliares que não receberão remissão.
- Mantenha a equação em uma linha quando ela couber com frações e índices legíveis. Se for extensa, quebre em fronteiras algébricas, como somas direcionais, e alinhe em `=` ou no operador de continuação. Para o laplaciano de cinco pontos, os termos de `x` e `y` oferecem uma separação natural. Prefira uma quebra com sentido à redução de fonte ou ao uso de frações espremidas.
- Indente os ambientes por nível e alinhe as continuações com o termo correspondente. Em blocos novos na seção com espaços, use quatro espaços por nível. Em edições localizadas, siga a indentação do bloco vizinho. Evite linhas vazias entre a frase de introdução e a equação que a completa.
- Prefira citações parentéticas autor–ano com `\cite{chave}`, como em 2.2 e 2.3. Use `\citeonline` quando o autor fizer parte da frase e a construção exigir a forma narrativa. Use as chaves conferidas em [referencias.bib](referencias.bib) e deixe a formatação para o modelo ABNT.
- Reduza remissões à própria monografia. Nomeie diretamente o operador, a hipótese ou o resultado quando isso bastar. Use `\eqref` e `\autoref` quando o leitor precisar localizar uma fórmula, uma demonstração ou uma seção específica. Preserve os `\label` mesmo ao suprimir uma remissão local.

## Fidelidade às fontes e ao projeto

- Use o capítulo 12 de Danaila et al. como referência para o modelo bidimensional periódico, o método de projeção, a disposição da malha, a discretização e os casos descritos na obra. Consulte a subseção pertinente para verificar hipóteses, sinais, posição dos índices e sequência do algoritmo. Registre capítulos, seções ou páginas conferidos nas notas de trabalho quando forem necessários à rastreabilidade.
- Distinga a formulação de Danaila da adaptação implementada. O Poisson híbrido tem registro próprio. Na descrição do solver integrado, confira a variante efetivamente chamada em cada linguagem. Diferencie também o que a fonte mostra do que foi reproduzido quantitativamente ou comparado apenas por figuras e diagnósticos.
- Na documentação de apoio, use as categorias do projeto `[FONTE]`, `[DERIVAÇÃO]`, `[DECISÃO DE IMPLEMENTAÇÃO]`, `[RESULTADO EXPERIMENTAL]` e `[INTERPRETAÇÃO]`. Na monografia, deixe essa distinção clara pela redação e pela atribuição bibliográfica.
- Para descrever execução ou resultados, confronte a fundamentação com a metodologia, as rotinas relevantes e a evidência experimental. Confira nomes dos módulos, variante numérica, malha, passo de tempo, referência, tolerância e métrica quando esses detalhes sustentarem a afirmação. Use a [matriz de evidências](../docs/monografia/matriz-de-evidencias.md) para localizar o registro correspondente.
- Delimite as afirmações sobre o solver ao problema bidimensional incompressível em malha cartesiana uniforme escalonada com contornos periódicos e, quando pertinente, ao transporte passivo. A equação do calor tem papel de verificação isolada. Outros métodos de CFD podem contextualizar a escolha, com atribuição clara do que pertence ao projeto.
- Relate ordens, estabilidade e desempenho dentro das condições efetivamente ensaiadas. Distinga uma ordem teórica da taxa observada, uma comparação entre implementações da validação física e uma medida de tempo de uma propriedade geral da linguagem.

## Disciplina editorial

- Trabalhe apenas nas seções e nos trechos solicitados. Preserve o texto já validado, os rótulos, os resultados e as referências que não dependam da edição. Trate mudanças de escopo ou de interpretação separadamente.
- Confira a correspondência pelo assunto e pelo caminho real. A numeração do capítulo 2 difere entre LaTeX e Markdown após a divisão do conteúdo de Thomas, Helmholtz e Poisson. Quando encontrar uma divergência, indique as localizações e o efeito sobre a seção.
- Consulte o [índice de contexto](CONTEXTO.md) apenas para localizar referências ou evidências da tarefa. Ao entregar uma edição, verifique os pontos autorizados pelo pedido, como notação, chaves bibliográficas, rótulos e largura das equações. Registre o alcance de qualquer conferência executada.
