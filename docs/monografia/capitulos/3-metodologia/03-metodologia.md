# 3 Metodologia

Voltar ao [mapa da monografia](../../mapa-da-monografia.md).
Consultar o [roteiro de desenvolvimento](../../../roteiro-de-desenvolvimento.md),
a [matriz de evidências](../../matriz-de-evidencias.md) e as
[pendências bibliográficas R4](pendencias-bibliograficas-r4.md).

## Estrutura vigente

O [fluxograma de abertura](../../../../monografia-latex/Textuais/03-Metodologia.tex)
mostra a sequência de implementação e verificação em Python, da
resolução tridiagonal aos casos físicos, seguida da tradução modular
para Fortran e da comparação das duas implementações.

### Roteiro por seção

| Seção | O que explicar |
| --- | --- |
| [3.1 Problema computacional](3.1-problema-e-dominio-computacional.md) | Delimite as hipóteses do escoamento bidimensional incompressível e do domínio periódico. |
| [3.2 Malha, operadores e sistemas tridiagonais](3.2-malha-operadores-e-sistemas-tridiagonais.md) | Apresente Thomas convencional e periódico, a malha escalonada e os operadores. Descreva os testes com soluções ou campos conhecidos, o refinamento e a verificação da identidade $D_hG_h=\Delta_h$. |
| [3.3 Equação do calor](3.3-equacao-do-calor.md) | Mostre o reaproveitamento da malha e do laplaciano no avanço por Euler explícito e do Thomas periódico no avanço por Crank–Nicolson com ADI. Descreva a comparação com a solução analítica. |
| [3.4 Poisson e método de projeção](3.4-poisson-e-metodo-de-projecao.md) | Descreva a verificação separada do Poisson híbrido e da FFT2 e os testes de projeção pelo resíduo de Poisson e pela divergência após a correção. |
| [3.5 Integração do solver de Navier–Stokes](3.5-integracao-do-solver-de-navier-stokes.md) | Descreva a sequência do avanço, da convecção e da extrapolação por Adams–Bashforth ao preditor por ADI, à solução de Poisson por FFT2, à correção da velocidade e à atualização da pressão. Inclua os ensaios integrados e o avanço do escalar passivo com a velocidade projetada. |
| [3.6 Casos físicos e comparação das implementações](3.6-casos-fisicos.md) | Descreva Kelvin–Helmholtz, os dipolos e os diagnósticos. Trate a migração para Fortran, a equivalência e os protocolos de refinamento e desempenho nas seções 3.7 e 3.8. |

O detalhamento da comparação fica em [3.7 Implementação em Fortran e verificação cruzada](3.7-implementacao-em-fortran.md)
e [3.8 Refinamento, métricas e desempenho](3.8-refinamento-metricas-e-desempenho.md).
As condições de reprodução estão em [3.9 Ambiente computacional dos testes](3.9-ambiente-computacional-dos-testes.md).

### Apresentação do código

Apresente trechos curtos das rotinas que executam a mesma operação em
Python e Fortran. Identifique a linguagem e o arquivo de cada bloco,
apresente a diferença de implementação que ajuda a entender o método
e vincule o trecho à revisão correspondente do repositório. Consulte
o [exemplo de malha e operadores](3.2-malha-operadores-e-sistemas-tridiagonais.md#trechos-da-etapa-3).

## Registro da reorganização

Esta revisão define a ordem das seções e seus parágrafos de abertura.
O desenvolvimento do texto segue a partir das notas e dos trechos
já redigidos que foram redistribuídos abaixo.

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
