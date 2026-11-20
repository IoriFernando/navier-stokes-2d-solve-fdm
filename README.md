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

Arquitetura inicial definida. As etapas 1 e 2, Thomas convencional e Thomas
periódico em Python, a etapa 3, malha e operadores de diferenças finitas, e a
etapa 4, equação do calor, estão concluídas nos casos de validação registrados.
O refinamento do calor mostrou ordem global próxima de dois no caso analítico
estudado. O próximo passo é a fundamentação da etapa 5, ADI/Helmholtz, conforme a
[nota da etapa 4](docs/monografia/etapas/04-equacao-do-calor.md).

## Requisitos

Para executar a validação em Python, instale as dependências de
`requirements.txt`. Os resultados registrados foram obtidos com Python 3.10.11
e NumPy 2.2.6. Para compilar o modelo da monografia em LaTeX, use uma
distribuição TeX, como o TeX Live no Windows.

Na raiz do repositório, em PowerShell, crie o ambiente virtual e instale as
dependências caso ainda não tenha feito isso:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Executar a validação do Thomas

Na raiz do repositório, em PowerShell, use o Python da `.venv`:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas
```

O primeiro comando executa os testes automatizados dos casos especiais. O segundo
executa o caso numérico com solução conhecida, comparação com NumPy e resíduo.
Os critérios e resultados observados estão no [registro experimental](experiments/tomas/resultado-validacao.md)
e na [nota da etapa 1](docs/monografia/etapas/01-algoritmo-de-thomas.md).

Para o Thomas periódico, execute:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas_periodico
```

O caso periódico, suas quatro métricas e os testes específicos estão no
[registro experimental da etapa 2](experiments/tomas/resultado-validacao-periodico.md)
e na [nota da etapa 2](docs/monografia/etapas/02-thomas-periodico.md).

Para reproduzir a validação da equação do calor por Euler explícito, execute:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -B -m experiments.calor.valida_calor_explicit
```

Os critérios e resultados observados estão no
[registro experimental da etapa 4.5](experiments/calor/resultado-validacao-explicito.md).

Para reproduzir o refinamento da etapa 4.6, execute:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.calor.refina_calor_explicit
```

As malhas, ordens e contagens de atualizações estão no
[registro do refinamento](experiments/calor/resultado-refinamento.md).

Para gerar a figura de validação visual da equação do calor no ambiente virtual,
instale as dependências declaradas e execute:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m scripts.plot_heat_validation
```

Os PNGs ficam em [isocontornos](figures/figure_12_4_heat_contours.png) e
[convergência](figures/figure_12_4_heat_convergence.png), com parâmetros e resultados
no [registro das figuras](experiments/calor/resultado-figura-12-4.md).
Neste ambiente, as figuras foram geradas com `py -3.12 -B -m scripts.plot_heat_validation`.

## Organização da monografia no Obsidian

Abra a pasta raiz deste repositório como vault e comece por [INICIO.md](INICIO.md).
O mapa da monografia, os registros de etapas e os modelos de notas ficam em
`docs/monografia/` e `docs/modelos/`.
