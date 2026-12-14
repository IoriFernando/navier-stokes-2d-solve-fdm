# 3 Metodologia

Voltar ao [mapa da monografia](../../mapa-da-monografia.md).
Consultar o [roteiro de desenvolvimento](../../../roteiro-de-desenvolvimento.md),
a [matriz de evidências](../../matriz-de-evidencias.md) e as
[pendências bibliográficas R4](pendencias-bibliograficas-r4.md).

## Estrutura vigente

A implementação de referência em Python foi desenvolvida por etapas.
Primeiro, foram implementados e verificados isoladamente os
solucionadores tridiagonais, a malha periódica e os operadores de
diferenças finitas. A equação do calor serviu como primeiro problema
de integração para verificar o avanço difusivo com o laplaciano
discreto e, na formulação implícita, as varreduras ADI. Em seguida,
foram verificados os solucionadores de Poisson e o método de projeção.
Esses componentes foram integrados ao avanço de Navier–Stokes e
aplicados aos casos físicos. A versão em Fortran foi desenvolvida a
partir dos módulos de referência e comparada à implementação em
Python.

- [3.1 Problema e domínio computacional](3.1-problema-e-dominio-computacional.md)
- [3.2 Malha, operadores e sistemas tridiagonais](3.2-malha-operadores-e-sistemas-tridiagonais.md)
- [3.3 Equação do calor](3.3-equacao-do-calor.md)
- [3.4 Poisson e método de projeção](3.4-poisson-e-metodo-de-projecao.md)
- [3.5 Integração do solver de Navier–Stokes](3.5-integracao-do-solver-de-navier-stokes.md)
- [3.6 Casos físicos e transporte passivo](3.6-casos-fisicos.md)
- [3.7 Implementação em Fortran e verificação cruzada](3.7-implementacao-em-fortran.md)
- [3.8 Refinamento, métricas e desempenho](3.8-refinamento-metricas-e-desempenho.md)
- [3.9 Ambiente computacional dos testes](3.9-ambiente-computacional-dos-testes.md)

## Registro da reorganização

O capítulo passou de uma divisão por malha, formulação, linguagem e
validação para uma sequência de implementação e verificação. Cada
seção abre com um parágrafo que identifica o componente, o ensaio
que o verifica e sua função na etapa seguinte. Os resultados
quantitativos continuam no [Capítulo 4](../4-Resultados/04-resultados.md).

| Estrutura anterior | Localização atual |
| --- | --- |
| 3.1 Problema e domínio | Domínio e sequência em 3.1. Condições iniciais e parâmetros dos escoamentos em 3.6. |
| [3.2 Malha e condições de contorno](3.2-malha-e-condicoes-de-contorno.md) | Malha, operadores e sistemas tridiagonais em 3.2. |
| [3.3 Formulação discretizada](3.3-formulacao-discretizada.md) | Operadores em 3.2, calor em 3.3, Poisson e projeção em 3.4, avanço integrado em 3.5 e condições iniciais dos casos em 3.6. |
| [3.4 Implementação de referência em Python](3.4-implementacao-de-referencia-em-python.md) | Rotinas e testes distribuídos pelas etapas em 3.2–3.6. Organização do código apresentada em 3.5. |
| [3.5 Implementação em Fortran](3.5-implementacao-em-fortran.md) | Tradução e verificação cruzada em 3.7. |
| [3.6 Casos de validação](3.6-casos-de-validacao.md) | Critérios de verificação junto aos componentes em 3.2–3.5. Casos físicos em 3.6, comparação cruzada em 3.7 e protocolos de refinamento e medição em 3.8. |
| [3.7 Refinamento de malha](3.7-refinamento-de-malha.md) e [3.8 Métricas e desempenho](3.8-metricas-de-erro-convergencia-e-desempenho.md) | Refinamento, métricas, séries analíticas já executadas e desempenho reunidos em 3.8. |
| 3.9 Ambiente computacional | Ambiente e conferência final em 3.9. |

Os arquivos da estrutura anterior citados na tabela ficam como notas de
trabalho. A lista **Estrutura vigente** orienta as novas revisões.
