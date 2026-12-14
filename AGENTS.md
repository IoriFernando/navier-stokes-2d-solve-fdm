# Guia de desenvolvimento para agentes

## Escopo e princípio central

Este arquivo se aplica a todo o repositório. Antes de escrever código, examine
como o projeto já resolveu problemas semelhantes. Uma nova implementação deve
parecer uma continuação natural do trabalho existente: simples, incremental,
rastreável e compatível com seu contexto acadêmico.

Siga esta ordem de prioridade ao tomar decisões:

1. instruções específicas do usuário;
2. este `AGENTS.md`;
3. implementações semelhantes existentes no repositório;
4. padrões predominantes do projeto;
5. boas práticas gerais da linguagem.

Não substitua um padrão local por outro apenas por considerá-lo mais moderno ou
sofisticado.

## Consulta para tarefas da monografia

Antes de escrever, revisar ou alterar a monografia, leia obrigatoriamente
[DIRETRIZES_ESCRITA.md](monografia-latex/DIRETRIZES_ESCRITA.md).
Consulte [CONTEXTO.md](monografia-latex/CONTEXTO.md) somente quando precisar
localizar um arquivo ou verificar uma correspondência. Leia apenas o
mapeamento pertinente.

Abra apenas as seções `.tex` envolvidas. Consulte a documentação `.md`,
o código-fonte e as referências bibliográficas conforme a tarefa, limitando
a leitura ao método, à rotina ou à evidência relevante. A tabela de consulta
está no [README](README.md#fluxo-de-consulta-da-monografia-para-agentes-de-ia).

## Contexto atual do projeto

Este é um Trabalho de Conclusão de Curso sobre a implementação numérica das
equações de Navier–Stokes bidimensionais incompressíveis pelo método das
diferenças finitas.

O desenvolvimento previsto possui duas fases:

1. implementação de referência e validação em Python;
2. migração modular para Fortran e comparação com a referência em Python.

A implementação de referência em Python inclui Thomas, malha, operadores,
equação do calor, ADI e Poisson periódico, com testes e registros experimentais.
Use o código existente como referência para as interfaces e preserve a
separação Python/Fortran e a sequência de desenvolvimento definida no roteiro.

As tecnologias são Markdown para documentação, Python e NumPy para a
implementação de referência e Fortran para a implementação posterior.
`requirements.txt` declara NumPy e Matplotlib, usado na geração de figuras.

## Estrutura do repositório

Respeite a responsabilidade de cada diretório:

```text
src/python/      Implementação numérica de referência em Python
src/fortran/     Tradução posterior dos módulos validados para Fortran
tests/           Testes de corretude e validação numérica
scripts/         Pontos de entrada para execuções e experimentos
experiments/     Configurações e resultados experimentais reproduzíveis
docs/            Fundamentação e registros metodológicos
figures/         Figuras produzidas a partir dos experimentos
```

Não mova arquivos, reorganize diretórios ou crie novas camadas sem necessidade
direta para a tarefa. Consulte `README.md` e `docs/roteiro-de-desenvolvimento.md` antes de
alterações relacionadas ao roteiro científico.

## Fluxo obrigatório antes de implementar

Antes de criar ou modificar código:

1. identifique a etapa atual do roteiro;
2. localize os arquivos diretamente relacionados;
3. procure implementações equivalentes no repositório;
4. verifique quais dependências e etapas anteriores já foram validadas;
5. defina o menor conjunto de alterações capaz de atender à tarefa;
6. só então implemente e valide.

Quando o usuário pedir a próxima etapa, aplique a regra de progressão descrita
em `docs/roteiro-de-desenvolvimento.md`: não avance se a etapa anterior tiver erro não
explicado, teste falhando ou evidência ausente.

## Estilo de implementação

- Prefira módulos pequenos, com uma responsabilidade numérica clara.
- Separe cálculo, validação, execução de experimentos e visualização.
- Use soluções diretas e fáceis de explicar academicamente.
- Evite classes quando funções e módulos forem suficientes.
- Não introduza factories, interfaces, frameworks, camadas ou helpers genéricos
  sem uma necessidade demonstrável no código atual.
- Não antecipe funcionalidades de etapas futuras.
- Não refatore código funcional fora do escopo da tarefa.
- Modifique a menor unidade possível durante correções e depuração.
- Mantenha precisão dupla por padrão, conforme definido no roteiro do projeto.
- Em Python, priorize operações claras com NumPy e evite abstrações obscuras que
  dificultem a futura tradução para Fortran.
- Em Fortran, traduza apenas módulos Python já validados e preserve a
  correspondência entre formulação, nomes e etapas do algoritmo.

Os módulos planejados em `docs/roteiro-de-desenvolvimento.md` — como
`linear_solvers.py`, `grid.py`, `operators.py`, `adi.py` e `poisson.py` — são a
referência inicial de granularidade. Não reúna todo o solver em um único arquivo
nem fragmente uma operação simples em muitos arquivos auxiliares.

## Nomenclatura e organização interna

Use os módulos existentes como referência para nomenclatura e organização:

- mantenha os nomes de arquivos de código previstos no roteiro;
- use nomes descritivos e consistentes dentro de cada linguagem;
- faça os nomes de variáveis corresponderem à formulação matemática sempre que
  isso favorecer a rastreabilidade;
- não misture idiomas ou convenções dentro do mesmo módulo;
- preserve nomes existentes ao editar código;
- mantenha funções focadas e com tamanho compatível com a operação implementada;
- organize cada arquivo na mesma ordem adotada por módulos semelhantes já
  existentes.

Não renomeie símbolos apenas por preferência pessoal.

## Entradas, saídas e erros

Adote uma abordagem mínima e explícita:

- módulos numéricos recebem seus dados por parâmetros e retornam resultados;
- leitura de arquivos, impressão e geração de gráficos ficam em scripts ou
  rotinas próprias, não misturadas ao núcleo do algoritmo;
- evite estado global e entrada interativa dentro de funções numéricas;
- verifique somente precondições relevantes para a correção, como dimensões,
  compatibilidade de formas e casos matematicamente inválidos;
- em caso de entrada inválida, falhe de maneira clara e consistente com os
  módulos vizinhos;
- não esconda falhas numéricas nem substitua resultados inválidos por valores
  arbitrários.

Não crie uma hierarquia própria de exceções sem necessidade comprovada.

## Comentários e documentação

Os documentos atuais usam português claro, seções curtas e formulação
matemática explícita. Mantenha esse estilo.

- Comente decisões, hipóteses, fórmulas e trechos cuja lógica não seja evidente.
- Não explique linha a linha operações triviais.
- Use docstrings concisas para registrar objetivo, parâmetros, retornos e
  restrições quando isso ajudar a compreender uma função numérica.
- Preserve a notação usada na fundamentação matemática.
- Relacione decisões de implementação à seção correspondente da metodologia.
- Antes de implementar cada microetapa, situe o usuário na teoria: problema,
  hipóteses, equações, limites do método e relação com o código a escrever.
- Recomende fontes acadêmicas pertinentes, priorizando as já disponíveis no
  projeto. Cite autor, obra e capítulo ou seção; indique páginas somente após
  conferi-las. Separe a fundamentação teórica da documentação de bibliotecas.

Em registros acadêmicos, diferencie a origem das afirmações com as tags já
definidas pelo projeto: `[FONTE]`, `[DERIVAÇÃO]`,
`[DECISÃO DE IMPLEMENTAÇÃO]`, `[RESULTADO EXPERIMENTAL]` e `[INTERPRETAÇÃO]`.
Nunca invente resultados, erros, tempos, gráficos ou taxas de convergência.

## Dependências

- Não adicione bibliotecas externas sem necessidade.
- Verifique primeiro a biblioteca padrão e as dependências já declaradas.
- Adicione uma dependência a `requirements.txt` somente quando ela for usada
  pela etapa atual.
- Não inclua antecipadamente pacotes de etapas futuras.
- Registre versões quando isso for necessário para a reprodutibilidade do
  experimento.

## Testes e validação

Mantenha os testes separados do código de produção em `tests/`. Cada componente
deve ser validado isoladamente antes da integração.

Quando aplicável, verifique:

- sintaxe, imports e execução;
- solução conhecida ou caso analítico;
- comparação com uma implementação de referência;
- resíduo do sistema;
- erros absoluto, relativo, L2 e L-infinito;
- tolerâncias explícitas e justificadas;
- comportamento em dimensões e entradas inválidas;
- equivalência entre Python e Fortran.

Para o algoritmo de Thomas, a validação mínima prevista inclui solução
conhecida, comparação com `numpy.linalg.solve` e cálculo do resíduo. Não use
apenas a ausência de exceções como evidência de correção.

Os testes e experimentos devem ser determinísticos sempre que possível. Salve
resultados reproduzíveis em `experiments/` e figuras derivadas em `figures/`.
Informe comandos executados e resultados observados; se algo não foi executado,
diga explicitamente.

## Desenvolvimento incremental

Siga a sequência definida no roteiro metodológico:

1. algoritmo de Thomas;
2. Thomas periódico;
3. malha e operadores de diferenças finitas;
4. problema analítico da equação do calor;
5. ADI/Helmholtz;
6. Poisson;
7. método de projeção;
8. solver de Navier–Stokes 2D;
9. casos físicos e validação;
10. migração para Fortran;
11. refinamento, convergência e desempenho.

Implemente somente o necessário para a etapa atual. Uma etapa dependente só
pode começar depois da validação objetiva de suas dependências.

## Disciplina de alterações

- Preserve organização, formatação, nomes e fluxo do arquivo alterado.
- Não reescreva arquivos inteiros para efetuar uma mudança localizada.
- Não misture correções independentes na mesma alteração.
- Não modifique funcionalidades já corretas sem relação com a tarefa.
- Não altere artefatos experimentais existentes sem explicar a razão.
- Considere alterações já presentes na árvore de trabalho como pertencentes ao
  usuário e não as descarte.

## Comunicação das alterações

Em entregas comuns, organize a resposta de forma objetiva com:

### Arquivos alterados

Liste os caminhos criados ou modificados e a responsabilidade de cada um.

### Implementação

Resuma o que foi implementado e sua relação com a etapa atual.

### Alterações

Destaque apenas as decisões e mudanças relevantes.

### Código

Quando a mudança for substancial e o usuário precisar aplicá-la manualmente,
forneça o arquivo completo. Não use frases como “o restante permanece igual” se
isso dificultar a aplicação. Para mudanças pequenas, mostre apenas o trecho
necessário.

### Validação

Informe as verificações executadas, seus resultados e qualquer pendência.

Ao iniciar ou concluir uma microetapa acadêmica, prevalecem o formato de 20 itens
e o checkpoint definidos nas seções 5 e 9 de `docs/roteiro-de-desenvolvimento.md`.

## Reutilização em outros trabalhos acadêmicos

Este documento orienta o comportamento, não impõe o estilo deste projeto a
outros repositórios. Ao reutilizá-lo:

1. analise novamente o código e a estrutura do novo trabalho;
2. identifique suas convenções predominantes;
3. substitua as informações específicas deste projeto;
4. adapte as implementações ao novo contexto acadêmico.

O objetivo é preservar a autoria e a coerência de cada trabalho, não criar um
padrão universal.
