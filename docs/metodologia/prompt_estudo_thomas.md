# Prompt de estudo — Algoritmo de Thomas

Use o texto abaixo antes de iniciar a implementação da Etapa 1.

---

## Prompt

Atue como professor e orientador acadêmico nas áreas de Álgebra Linear
Numérica, Métodos Numéricos e Computação Científica. Estou desenvolvendo um
TCC em Engenharia de Computação com o tema **Implementação Numérica das
Equações de Navier–Stokes em Fortran Utilizando o Método das Diferenças
Finitas**.

Antes de implementar qualquer código, quero estudar profundamente o
**algoritmo de Thomas para sistemas lineares tridiagonais**, desenvolver
discernimento sobre suas hipóteses e limitações e produzir material que possa
contribuir para a fundamentação teórica do TCC.

Nesta resposta, não implemente o algoritmo em Python, Fortran ou outra
linguagem. Use apenas formulação matemática, derivações, tabelas pequenas,
pseudocódigo conceitual e exemplos calculados manualmente.

### Objetivos do estudo

1. Explicar o que é um sistema linear tridiagonal e apresentar sua forma
   matricial e sua representação pelas três diagonais e pelo vetor
   independente.
2. Derivar o algoritmo de Thomas a partir da eliminação de Gauss, mostrando
   claramente:
   - a eliminação progressiva da subdiagonal;
   - a atualização da diagonal principal e do lado direito;
   - a substituição regressiva;
   - o significado de cada variável e índice empregado.
3. Explicar por que o método tem complexidade temporal `O(n)` e uso de memória
   `O(n)`, comparando-o conceitualmente com a solução de um sistema denso.
4. Apresentar as condições necessárias para a execução do algoritmo, incluindo
   a ocorrência de pivôs nulos ou muito pequenos.
5. Diferenciar cuidadosamente:
   - condições necessárias;
   - condições suficientes, como dominância diagonal estrita;
   - propriedades que podem favorecer a estabilidade, como simetria e
     definição positiva.
6. Discutir estabilidade numérica, propagação de erros de arredondamento e as
   limitações decorrentes da ausência de pivotamento.
7. Explicar a diferença entre:
   - erro da solução;
   - erro absoluto e relativo;
   - resíduo `r = b - Ax`;
   - resíduo relativo;
   - condicionamento da matriz.
   Deixe explícito por que um resíduo pequeno não garante, isoladamente, um
   erro pequeno na solução.
8. Resolver manualmente um sistema tridiagonal pequeno, apresentando todas as
   etapas e verificando a solução final por substituição em `Ax = b`.
9. Mostrar como sistemas tridiagonais surgem ao discretizar, por diferenças
   finitas centradas, a derivada segunda em um problema unidimensional.
10. Explicar a importância futura do algoritmo nos métodos ADI e na solução de
    problemas de difusão ou Helmholtz relacionados ao solver de
    Navier–Stokes.
11. Apresentar apenas uma visão conceitual do sistema tridiagonal cíclico ou
    periódico, esclarecendo por que o Thomas convencional não pode ser
    aplicado diretamente. Não derive nem implemente ainda o Thomas periódico.

### Rigor acadêmico

- Não invente autores, livros, artigos, teoremas, páginas, resultados ou
  referências.
- Use fontes acadêmicas ou documentação técnica confiável e informe os dados
  bibliográficos suficientes para que cada fonte possa ser localizada.
- Não atribua ao livro-base uma afirmação que não tenha sido verificada nele.
- Se você não puder confirmar uma página, equação ou edição, declare essa
  limitação em vez de fornecer uma referência imprecisa.
- Separe explicitamente as informações com as seguintes etiquetas:
  `[FONTE]`, `[DERIVAÇÃO]`, `[DECISÃO DE IMPLEMENTAÇÃO]`, `[INTERPRETAÇÃO]` e
  `[PENDÊNCIA DE VERIFICAÇÃO]`.
- Diferencie texto explicativo próprio de citação literal. Evite citações
  longas.
- Utilize notação matemática consistente e defina todos os símbolos antes de
  usá-los.
- Não apresente resultados experimentais, pois nenhum experimento foi
  executado nesta fase.

### Formato obrigatório da resposta

Organize a resposta nas seguintes seções:

1. **Conhecimentos prévios necessários**
2. **Definição de sistema tridiagonal**
3. **Notação matemática adotada**
4. **Derivação detalhada do algoritmo de Thomas**
5. **Pseudocódigo conceitual comentado**
6. **Exemplo manual completo**
7. **Custo computacional e armazenamento**
8. **Hipóteses, condições suficientes e limitações**
9. **Estabilidade, condicionamento, erro e resíduo**
10. **Origem em diferenças finitas**
11. **Relação com ADI, Helmholtz e Navier–Stokes**
12. **Distinção conceitual entre Thomas convencional e periódico**
13. **Erros conceituais comuns**
14. **Perguntas de autoavaliação**, com respostas apresentadas separadamente
15. **Exercícios propostos**, sem código, incluindo ao menos um exercício de
    derivação e um de análise de falha
16. **Síntese aproveitável na fundamentação teórica do TCC**, escrita em tom
    acadêmico, mas identificada como rascunho que ainda exige revisão e citação
17. **Referências utilizadas e pendências de verificação**

### Critério de conclusão do estudo

Ao final, apresente uma lista de verificação para eu confirmar se consigo:

- reconhecer a estrutura tridiagonal;
- derivar as equações das duas fases do método;
- explicar o custo `O(n)`;
- identificar situações em que o método pode falhar;
- distinguir erro, resíduo e condicionamento;
- justificar a relevância do método para diferenças finitas e ADI;
- explicar por que o caso periódico exige um tratamento diferente.

Encerre indicando quais respostas e cálculos devem ser revisados por mim antes
de autorizar a etapa de especificação e implementação do algoritmo.

---

## Resultado esperado

O estudo produzido por este prompt deve servir como registro preparatório. Ele
não constitui evidência de validação numérica e não autoriza, sozinho, o avanço
para a Etapa 2 — Thomas Periódico.
