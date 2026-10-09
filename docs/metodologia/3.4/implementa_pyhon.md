# Implementação de referência em Python


### Algoritmo de thomas 

O algoritmo de Thomas foi implementado em Python utilizando a biblioteca NumPy sendo o o pacote fundamental para computação científica em Python (NUMPY DEVELOPERS, 2026) para a resolução de sistemas lineares tridiagonais. 

A implementação recebe separadamente os vetores correspondentes às diagonais inferior, principal e superior da matriz, além do vetor de termos independentes. 
A solução computacional foi organizada nas duas etapas características do método: eliminação direta e substituição regressiva. Durante a eliminação, são utilizados vetores auxiliares para armazenar os coeficientes modificados, preservando os dados originalmente fornecidos à função. Antes das operações de divisão, também é realizada a verificação dos pivôs em relação a uma tolerância numérica de \(10^{-12}\), interrompendo o procedimento caso seja encontrado um valor abaixo desse limite.
Ao final da eliminação direta, a solução é obtida por substituição regressiva, resultando no vetor das incógnitas do sistema.. O código completo correspondente ao algoritmo é apresentado no Apêndice X.
