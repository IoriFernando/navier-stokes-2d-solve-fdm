# Implementação Numérica das Equações de Navier-Stokes

Implementação Numérica das Equações de Navier-Stokes em Fortran
Utilizando o Método das Diferenças Finitas.

## Objetivo

Desenvolver inicialmente uma implementação de referência em Python
para compreensão e validação dos métodos numéricos utilizados na
solução das equações de Navier-Stokes bidimensionais incompressíveis.

Após a validação da implementação Python, os algoritmos serão
migrados para Fortran e avaliados em termos de erro, convergência,
estabilidade e desempenho computacional.

## Estratégia de desenvolvimento

O projeto será desenvolvido progressivamente:

1. Algoritmo de Thomas;
2. Sistema tridiagonal periódico;
3. Operadores de diferenças finitas;
4. Equação do calor;
5. Método ADI / Helmholtz;
6. Equação de Poisson;
7. Método de projeção;
8. Navier-Stokes 2D;
9. Validação;
10. Implementação em Fortran;
11. Refinamento de malha;
12. Análise de desempenho.

## Estrutura

```text
src/python/      Implementação de referência em Python
src/fortran/     Implementação posterior em Fortran
tests/           Testes de corretude
scripts/         Execução dos experimentos
experiments/     Configurações e resultados experimentais
docs/            Registros metodológicos
figures/         Figuras produzidas pelos experimentos
```

## Estado atual

Arquitetura inicial definida. A implementação numérica será iniciada pelo
algoritmo de Thomas, conforme o roteiro em `docs/metodologia/main.md`.
