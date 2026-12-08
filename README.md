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
estudado. A [etapa 5, ADI/Helmholtz](docs/monografia/etapas/05-adi-helmholtz.md),
foi validada nos casos testados, incluindo a comparação com Euler explícito.
A [etapa 6, Poisson periódico](docs/monografia/etapas/06-poisson-periodico.md),
foi validada em Python com o solver híbrido e a referência por FFT
bidimensional. A próxima etapa é o método de projeção.

## Requisitos

Para executar a validação em Python, instale as dependências de
`requirements.txt`. As versões de Python e NumPy estão nos registros de
cada experimento. Para compilar o modelo da monografia em LaTeX, use uma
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

## Experimentos do calor

Na raiz do repositório, execute o módulo correspondente com o Python do
ambiente virtual. Por exemplo, `.\.venv\Scripts\python.exe -B -m experiments.calor.valida_calor_explicit`.

| Experimento | Módulo | Registro |
| --- | --- | --- |
| Validação de Euler explícito | `experiments.calor.valida_calor_explicit` | [Euler explícito](experiments/calor/resultado-calor-explicito.md) |
| Validação do ADI e do laço implícito | `experiments.calor.valida_calor_implicit` | [ADI/Helmholtz](experiments/calor/resultado-calor-implicito.md) |
| Refinamento de Euler e do ADI | `experiments.calor.refina_calor` | [Euler explícito](experiments/calor/resultado-calor-explicito.md) · [ADI/Helmholtz](experiments/calor/resultado-calor-implicito.md) |
| Comparação até o equilíbrio e varreduras em lote | `experiments.calor.compara_calor` | [Desempenho](experiments/calor/resultado-desempenho-calor.md) |

Para gerar os [isocontornos](figures/heat_contours.png) e a curva de
[convergência](figures/heat_convergence.png), execute:

```powershell
.\.venv\Scripts\python.exe -B -m scripts.plot_heat_validation
```

## Validação de Poisson

Na raiz do repositório, execute a comparação e o refinamento espacial com
`.\.venv\Scripts\python.exe -B -m experiments.poisson.validation`.
Os critérios e resultados estão no
[registro experimental da etapa 6](experiments/poisson/resultado-validacao-poisson.md).

## Organização da monografia no Obsidian

Abra a pasta raiz deste repositório como vault e comece por [INICIO.md](INICIO.md).
O mapa da monografia, os registros de etapas e os modelos de notas ficam em
`docs/monografia/` e `docs/modelos/`.
