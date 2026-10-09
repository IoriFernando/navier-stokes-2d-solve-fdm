1 INTRODUÇÃO

1.1 Contextualização de CFD e Navier–Stokes
1.2 Problema de pesquisa
1.3 Justificativa
1.4 Objetivo geral
1.5 Objetivos específicos
1.6 Organização do trabalho

2 FUNDAMENTAÇÃO TEÓRICA

2.1 Computação científica e CFD
2.2 Equações de Navier–Stokes incompressíveis 2D
2.3 Método das diferenças finitas
2.4 Discretização espacial e temporal
2.5 Método de projeção
2.6 Solução de Helmholtz, Poisson, ADI, FFT e Thomas
2.7 Estabilidade e condição CFL
2.8 Erro e convergência numérica
2.9 Desempenho computacional em Python e Fortran

3 METODOLOGIA

3.1 Problema e domínio computacional
3.2 Malha e condições de contorno
3.3 Formulação discretizada
representação do sistema pelas três diagonais 
3.4 Implementação de referência em Python
estrutura da função, entradas, etapas computacionais e modularização 
3.5 Implementação em Fortran
3.6 Casos de validação
solução conhecida, b=Ax, comparação com NumPy e resíduo 
3.7 Refinamento de malha
3.8 Métricas: erro, convergência, tempo, memória e custo computacional
3.9 Ambiente computacional dos testes

4 RESULTADOS E DISCUSSÃO

4.1 Validação dos algoritmos básicos
4.2 Validação do solver de Navier–Stokes
4.3 Resultados de CFD
4.4 Análise de erro
4.5 Análise de convergência
4.6 Estabilidade numérica
4.7 Comparação Python × Fortran
4.8 Tempo de execução e memória
4.9 Custo computacional com refinamento de malha

5 CONCLUSÃO
5.1 Principais resultados
5.2 Resposta ao problema de pesquisa
5.3 Limitações
5.4 Trabalhos futuros


REFERÊNCIA BIBLIOGRÁFICA


