# R5 — pendências bibliográficas e de interpretação dos resultados

As seções [4.1–4.9](04-resultados.md) usam dados das etapas 1–14 rastreados na [matriz de evidências](../../matriz-de-evidencias.md). Os arquivos experimentais, e não as imagens isoladas, fundamentam os valores numéricos. As versões Markdown e LaTeX selecionam as mesmas tabelas, configurações e figuras; a conferência estática das citações não substitui a revisão do exemplar bibliográfico.

| Item | Situação e providência editorial |
| --- | --- |
| Danaila et al., `danaila2007` | As Figuras 12.5–12.8 foram usadas como comparação visual, com localizadores do capítulo 12 disponível. Conferir ano, edição e créditos no exemplar integral; o nome do arquivo local indica 2006 e o BibTeX registra 2007. |
| Fambri e Dumbser, `fambri2016` | A seção 3.4.2 do manuscrito sustenta a solução analítica complementar de Taylor–Green. Conferir os dados da publicação na revisão bibliográfica final. |
| Ford, `ford2015` | A fundamentação dos algoritmos de Thomas permanece sujeita à divergência 2014/2015 anotada em R3; não foi introduzida uma nova edição em R5. |
| Figuras do livro | Não há campos digitais oficiais nem código MATLAB original para erro ponto a ponto. As posições dos dipolos foram estimadas de pixels das páginas impressas; a concordância de 3B e 4B é parcial e dependente desse procedimento. As figuras incluídas no Capítulo 4 são saídas do projeto dispostas nos instantes do livro, não reproduções dos originais impressos. |
| Dipolos | $\psi_0=\pm0{,}01$ é o parâmetro publicado; $\pm0{,}1$ permanece hipótese fortemente sustentada pelo deslocamento e pela colisão. Não atribuir a hipótese aos autores. |
| Erro, estabilidade e convergência | Taylor–Green admite erro analítico e ordens nas séries ensaiadas. Dipolo e KH têm apenas ordens aparentes; KH não demonstrou regime assintótico. A pressão bruta tem defasagem temporal de primeira ordem. CFL, divergência e conservação nas trajetórias não determinam o limite geral de estabilidade. |
| Desempenho | Speedup e picos de memória descrevem duas implementações, suas bibliotecas e uma máquina Windows. A variação entre repetições e a diferença de ambiente dos ensaios térmicos devem acompanhar qualquer comparação. Perfis e falhas de página sugerem custos de gerenciamento de memória, mas não medem saturação de largura de banda nem isolam efeito exclusivo da linguagem. |

A revisão bibliográfica geral e a compilação tipográfica do LaTeX permanecem para uma etapa autorizada de preparação final. R5 não executou compilação, testes ou experimentos novos.
