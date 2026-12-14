# Contexto do projeto LaTeX

Índice de localização e correspondência. Consulte apenas a tabela ou linha pertinente à tarefa. Os links partem de `monografia-latex/`. A obrigatoriedade e a ordem de consulta estão no [README da raiz](../README.md).

## Estrutura LaTeX

| Localização | Função |
| --- | --- |
| [IoriFernando-TCC-v1.tex](IoriFernando-TCC-v1.tex) | Documento principal em `abntex2`. Inclui elementos pré-textuais, cinco capítulos e apêndices, e chama a bibliografia. |
| [Textuais/](Textuais/) | Arquivos de capítulo e seções carregadas por `\input`. Use a correspondência por capítulo abaixo. |
| [PreTextuais/](PreTextuais/) e [PosTextuais/](PosTextuais/) | Elementos complementares. Os arquivos opcionais também aparecem na tabela abaixo. |
| [PacotesBasicos.tex](PacotesBasicos.tex) e [estilo.sty](estilo.sty) | Pacotes, configuração de citações e ajustes do modelo. |
| [latexmkrc](latexmkrc) e [LEIAME.md](LEIAME.md) | Configuração e manual de compilação. Saída em `build/IoriFernando-TCC-v1.pdf`. |
| [referencias.bib](referencias.bib) | Chaves e dados bibliográficos usados na monografia. |
| [Figuras/](Figuras/), [figures/](../figures/) e [experiments/](../experiments/) | Recursos do modelo, figuras do projeto e figuras ou dados de experimentos, respectivamente. |
| [Modelo abnTeX2](../template-abntex2/LEIAME.md) | Modelo mantido na raiz do repositório. O documento editável da monografia está nesta pasta LaTeX. |

## Correspondência LaTeX–Markdown

### Arquivos principais e elementos complementares

| LaTeX | Markdown ou localização relacionada |
| --- | --- |
| [IoriFernando-TCC-v1.tex](IoriFernando-TCC-v1.tex) | [Manual de compilação](LEIAME.md) e [mapa da monografia](../docs/monografia/mapa-da-monografia.md). Arquivo de montagem. |
| [PacotesBasicos.tex](PacotesBasicos.tex) | [Manual de compilação e do modelo](LEIAME.md). |
| [Capa.tex](PreTextuais/Capa.tex), [FolhadeRosto.tex](PreTextuais/FolhadeRosto.tex), [FichaCatalografica.tex](PreTextuais/FichaCatalografica.tex), [FolhadeAprovacao.tex](PreTextuais/FolhadeAprovacao.tex) e [Errata.tex](PreTextuais/Errata.tex) | [Manual do modelo](LEIAME.md). Elementos mantidos em LaTeX. A errata tem inclusão comentada. |
| [Dedicatoria.tex](PreTextuais/Dedicatoria.tex), [Agradecimentos.tex](PreTextuais/Agradecimentos.tex) e [Epigrafe.tex](PreTextuais/Epigrafe.tex) | [Manual do modelo](LEIAME.md). Elementos mantidos em LaTeX. |
| [Resumo.tex](PreTextuais/Resumo.tex), [Abstract.tex](PreTextuais/Abstract.tex) e [Listas.tex](PreTextuais/Listas.tex) | [Elementos pré-textuais](../docs/monografia/elementos-complementares/pre-textuais.md). As listas de figuras e tabelas são automáticas. |
| [Sumario.tex](PreTextuais/Sumario.tex) | [Manual do modelo](LEIAME.md). Sumário gerado pelo LaTeX. |
| [Apendices.tex](PosTextuais/Apendices.tex) | [Elementos pós-textuais](../docs/monografia/elementos-complementares/pos-textuais.md) · Apêndices A–C. |
| [Anexos.tex](PosTextuais/Anexos.tex) | [Elementos pós-textuais](../docs/monografia/elementos-complementares/pos-textuais.md) · Nota sobre anexos. Inclusão comentada. |
| [Glossario.tex](PosTextuais/Glossario.tex) e [IndiceRemissivo.tex](PosTextuais/IndiceRemissivo.tex) | [Manual do modelo](LEIAME.md). Elementos opcionais em LaTeX com inclusão comentada. |

### Introdução

| LaTeX | Markdown |
| --- | --- |
| [01-Introducao.tex](Textuais/01-Introducao.tex) | [01-introducao.md](../docs/monografia/capitulos/1-introdução/01-introducao.md) |
| [1.1-contextualizacao-de-cfd-e-navier-stokes.tex](Textuais/01-introducao/1.1-contextualizacao-de-cfd-e-navier-stokes.tex) | [1.1-contextualizacao-de-cfd-e-navier-stokes.md](../docs/monografia/capitulos/1-introdução/1.1-contextualizacao-de-cfd-e-navier-stokes.md) |
| [1.2-problema-de-pesquisa.tex](Textuais/01-introducao/1.2-problema-de-pesquisa.tex) | [1.2-problema-de-pesquisa.md](../docs/monografia/capitulos/1-introdução/1.2-problema-de-pesquisa.md) |
| [1.3-justificativa.tex](Textuais/01-introducao/1.3-justificativa.tex) | [1.3-justificativa.md](../docs/monografia/capitulos/1-introdução/1.3-justificativa.md) |
| [1.4-objetivo-geral.tex](Textuais/01-introducao/1.4-objetivo-geral.tex) | [1.4-objetivo-geral.md](../docs/monografia/capitulos/1-introdução/1.4-objetivo-geral.md) |
| [1.5-objetivos-especificos.tex](Textuais/01-introducao/1.5-objetivos-especificos.tex) | [1.5-objetivos-especificos.md](../docs/monografia/capitulos/1-introdução/1.5-objetivos-especificos.md) |
| [1.6-organizacao-do-trabalho.tex](Textuais/01-introducao/1.6-organizacao-do-trabalho.tex) | [1.6-organizacao-do-trabalho.md](../docs/monografia/capitulos/1-introdução/1.6-organizacao-do-trabalho.md) |

### Fundamentação teórica

| LaTeX | Markdown |
| --- | --- |
| [02-Fundamentacao.tex](Textuais/02-Fundamentacao.tex) | [02-fundamentacao.md](../docs/monografia/capitulos/2-fundamentação/02-fundamentacao.md) |
| [2.1-computacao-cientifica-e-cfd.tex](Textuais/02-fundamentacao/2.1-computacao-cientifica-e-cfd.tex) | [2.1-computacao-cientifica-e-cfd.md](../docs/monografia/capitulos/2-fundamentação/2.1-computacao-cientifica-e-cfd.md) |
| [2.2-equacoes-de-navier-stokes-incompressiveis-2d.tex](Textuais/02-fundamentacao/2.2-equacoes-de-navier-stokes-incompressiveis-2d.tex) | [2.2-equacoes-de-navier-stokes-incompressiveis-2d.md](../docs/monografia/capitulos/2-fundamentação/2.2-equacoes-de-navier-stokes-incompressiveis-2d.md) |
| [2.3-metodo-das-diferencas-finitas.tex](Textuais/02-fundamentacao/2.3-metodo-das-diferencas-finitas.tex) | [2.3-metodo-das-diferencas-finitas.md](../docs/monografia/capitulos/2-fundamentação/2.3-metodo-das-diferencas-finitas.md) |
| [2.4-discretizacao-espacial-e-temporal.tex](Textuais/02-fundamentacao/2.4-discretizacao-espacial-e-temporal.tex) | [2.4-discretizacao-espacial-e-temporal.md](../docs/monografia/capitulos/2-fundamentação/2.4-discretizacao-espacial-e-temporal.md) |
| [2.5-metodo-de-projecao.tex](Textuais/02-fundamentacao/2.5-metodo-de-projecao.tex) | [2.5-metodo-de-projecao.md](../docs/monografia/capitulos/2-fundamentação/2.5-metodo-de-projecao.md) |
| [2.6-sistemas-tridiagonais-e-thomas.tex](Textuais/02-fundamentacao/2.6-sistemas-tridiagonais-e-thomas.tex) | [2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas.md](../docs/monografia/capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas.md) · Trechos sobre Thomas e Thomas periódico |
| [2.7-solucao-das-equacoes-de-helmholtz-e-de-poisson-adi-e-fft.tex](Textuais/02-fundamentacao/2.7-solucao-das-equacoes-de-helmholtz-e-de-poisson-adi-e-fft.tex) | [2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas.md](../docs/monografia/capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas.md) · Trechos sobre Helmholtz, ADI e Poisson |
| [2.8-estabilidade-e-condicao-cfl.tex](Textuais/02-fundamentacao/2.8-estabilidade-e-condicao-cfl.tex) | [2.7-estabilidade-e-condicao-cfl.md](../docs/monografia/capitulos/2-fundamentação/2.7-estabilidade-e-condicao-cfl.md) · Numeração 2.7 no Markdown |
| [2.9-erro-e-convergencia-numerica.tex](Textuais/02-fundamentacao/2.9-erro-e-convergencia-numerica.tex) | [2.8-erro-e-convergencia-numerica.md](../docs/monografia/capitulos/2-fundamentação/2.8-erro-e-convergencia-numerica.md) · Numeração 2.8 no Markdown |
| [2.10-desempenho-computacional-em-python-e-fortran.tex](Textuais/02-fundamentacao/2.10-desempenho-computacional-em-python-e-fortran.tex) | [2.9-desempenho-computacional-em-python-e-fortran.md](../docs/monografia/capitulos/2-fundamentação/2.9-desempenho-computacional-em-python-e-fortran.md) · Numeração 2.9 no Markdown |

### Metodologia

| LaTeX | Markdown |
| --- | --- |
| [03-Metodologia.tex](Textuais/03-Metodologia.tex) | [03-metodologia.md](../docs/monografia/capitulos/3-metodologia/03-metodologia.md) |
| [3.1-problema-e-dominio-computacional.tex](Textuais/03-metodologia/3.1-problema-e-dominio-computacional.tex) | [3.1-problema-e-dominio-computacional.md](../docs/monografia/capitulos/3-metodologia/3.1-problema-e-dominio-computacional.md) |
| [3.2-malha-e-condicoes-de-contorno.tex](Textuais/03-metodologia/3.2-malha-e-condicoes-de-contorno.tex) | [3.2-malha-e-condicoes-de-contorno.md](../docs/monografia/capitulos/3-metodologia/3.2-malha-e-condicoes-de-contorno.md) |
| [3.3-formulacao-discretizada.tex](Textuais/03-metodologia/3.3-formulacao-discretizada.tex) | [3.3-formulacao-discretizada.md](../docs/monografia/capitulos/3-metodologia/3.3-formulacao-discretizada.md) |
| [3.4-implementacao-de-referencia-em-python.tex](Textuais/03-metodologia/3.4-implementacao-de-referencia-em-python.tex) | [3.4-implementacao-de-referencia-em-python.md](../docs/monografia/capitulos/3-metodologia/3.4-implementacao-de-referencia-em-python.md) |
| [3.5-implementacao-em-fortran.tex](Textuais/03-metodologia/3.5-implementacao-em-fortran.tex) | [3.5-implementacao-em-fortran.md](../docs/monografia/capitulos/3-metodologia/3.5-implementacao-em-fortran.md) |
| [3.6-casos-de-validacao.tex](Textuais/03-metodologia/3.6-casos-de-validacao.tex) | [3.6-casos-de-validacao.md](../docs/monografia/capitulos/3-metodologia/3.6-casos-de-validacao.md) |
| [3.7-refinamento-de-malha.tex](Textuais/03-metodologia/3.7-refinamento-de-malha.tex) | [3.7-refinamento-de-malha.md](../docs/monografia/capitulos/3-metodologia/3.7-refinamento-de-malha.md) |
| [3.8-metricas-de-erro-convergencia-e-desempenho.tex](Textuais/03-metodologia/3.8-metricas-de-erro-convergencia-e-desempenho.tex) | [3.8-metricas-de-erro-convergencia-e-desempenho.md](../docs/monografia/capitulos/3-metodologia/3.8-metricas-de-erro-convergencia-e-desempenho.md) |
| [3.9-ambiente-computacional-dos-testes.tex](Textuais/03-metodologia/3.9-ambiente-computacional-dos-testes.tex) | [3.9-ambiente-computacional-dos-testes.md](../docs/monografia/capitulos/3-metodologia/3.9-ambiente-computacional-dos-testes.md) |

### Resultados

| LaTeX | Markdown |
| --- | --- |
| [04-Resultados.tex](Textuais/04-Resultados.tex) | [04-resultados.md](../docs/monografia/capitulos/4-Resultados/04-resultados.md) |
| [4.1-validacao-dos-algoritmos-basicos.tex](Textuais/04-resultados/4.1-validacao-dos-algoritmos-basicos.tex) | [4.1-validacao-dos-algoritmos-basicos.md](../docs/monografia/capitulos/4-Resultados/4.1-validacao-dos-algoritmos-basicos.md) |
| [4.2-validacao-do-solver-de-navier-stokes.tex](Textuais/04-resultados/4.2-validacao-do-solver-de-navier-stokes.tex) | [4.2-validacao-do-solver-de-navier-stokes.md](../docs/monografia/capitulos/4-Resultados/4.2-validacao-do-solver-de-navier-stokes.md) |
| [4.3-resultados-de-cfd.tex](Textuais/04-resultados/4.3-resultados-de-cfd.tex) | [4.3-resultados-de-cfd.md](../docs/monografia/capitulos/4-Resultados/4.3-resultados-de-cfd.md) |
| [4.4-analise-de-erro.tex](Textuais/04-resultados/4.4-analise-de-erro.tex) | [4.4-analise-de-erro.md](../docs/monografia/capitulos/4-Resultados/4.4-analise-de-erro.md) |
| [4.5-analise-de-convergencia.tex](Textuais/04-resultados/4.5-analise-de-convergencia.tex) | [4.5-analise-de-convergencia.md](../docs/monografia/capitulos/4-Resultados/4.5-analise-de-convergencia.md) |
| [4.6-estabilidade-numerica.tex](Textuais/04-resultados/4.6-estabilidade-numerica.tex) | [4.6-estabilidade-numerica.md](../docs/monografia/capitulos/4-Resultados/4.6-estabilidade-numerica.md) |
| [4.7-comparacao-python-fortran.tex](Textuais/04-resultados/4.7-comparacao-python-fortran.tex) | [4.7-comparacao-python-fortran.md](../docs/monografia/capitulos/4-Resultados/4.7-comparacao-python-fortran.md) |
| [4.8-tempo-de-execucao-e-memoria.tex](Textuais/04-resultados/4.8-tempo-de-execucao-e-memoria.tex) | [4.8-tempo-de-execucao-e-memoria.md](../docs/monografia/capitulos/4-Resultados/4.8-tempo-de-execucao-e-memoria.md) |
| [4.9-custo-computacional-com-refinamento-de-malha.tex](Textuais/04-resultados/4.9-custo-computacional-com-refinamento-de-malha.tex) | [4.9-custo-computacional-com-refinamento-de-malha.md](../docs/monografia/capitulos/4-Resultados/4.9-custo-computacional-com-refinamento-de-malha.md) |

### Conclusão

| LaTeX | Markdown |
| --- | --- |
| [05-Conclusao.tex](Textuais/05-Conclusao.tex) | [05-conclusao.md](../docs/monografia/capitulos/5-conclusão/05-conclusao.md) |
| [5.1-principais-resultados.tex](Textuais/05-conclusao/5.1-principais-resultados.tex) | [5.1-principais-resultados.md](../docs/monografia/capitulos/5-conclusão/5.1-principais-resultados.md) |
| [5.2-resposta-ao-problema-de-pesquisa.tex](Textuais/05-conclusao/5.2-resposta-ao-problema-de-pesquisa.tex) | [5.2-resposta-ao-problema-de-pesquisa.md](../docs/monografia/capitulos/5-conclusão/5.2-resposta-ao-problema-de-pesquisa.md) |
| [5.3-limitacoes.tex](Textuais/05-conclusao/5.3-limitacoes.tex) | [5.3-limitacoes.md](../docs/monografia/capitulos/5-conclusão/5.3-limitacoes.md) |
| [5.4-trabalhos-futuros.tex](Textuais/05-conclusao/5.4-trabalhos-futuros.tex) | [5.4-trabalhos-futuros.md](../docs/monografia/capitulos/5-conclusão/5.4-trabalhos-futuros.md) |

## Documentação das implementações

| Localização | Uso |
| --- | --- |
| [Roteiro de desenvolvimento](../docs/roteiro-de-desenvolvimento.md) e [resumo da implementação](../docs/resumo-da-implementacao.md) | Sequência de etapas, componentes construídos e registros de cada etapa. |
| [Guia de reprodução](../docs/guia-de-reproducao.md) e [CMakeLists.txt](../src/fortran/CMakeLists.txt) | Comandos, requisitos, executáveis e configuração dos testes Fortran. |
| [Matriz de evidências](../docs/monografia/matriz-de-evidencias.md) | Relação entre objetivos, seções e evidências E1–E14. A numeração da fundamentação segue o Markdown. |
| [Notas por etapa](../docs/monografia/etapas/), [registros experimentais](../experiments/) e [testes](../tests/) | Fonte metodológica, evidências executadas e testes automatizados. Consulte apenas o componente relevante na tabela seguinte. |
| [Fluxo de escrita acadêmica](../docs/monografia/fluxo-de-escrita.md), [roteiro de redação](../docs/monografia/roteiro-de-redacao-r1.md) e [auditoria documental](../docs/monografia/auditoria-documental-r1.md) | Notação de trabalho, histórico editorial e pendências registradas. |
| [Scripts](../scripts/), [guia dos experimentos do solver](../experiments/solver/README.md) e [índice de resultados do solver](../experiments/solver/resultados/README.md) | Execução, visualização e localização dos artefatos do solver. |

## Código-fonte, documentação e testes

A coluna de funções identifica pontos de entrada representativos. A numeração de seção nesta tabela é a do LaTeX. Para as correspondências com o Markdown, use a tabela do capítulo.

| Componente e código | Funções ou módulos | Notas, evidências e testes | Seções LaTeX |
| --- | --- | --- | --- |
| Thomas e Thomas periódico · [thomas.py](../src/python/thomas.py), [linear_solvers.f90](../src/fortran/linear_solvers.f90), [run_thomas.f90](../src/fortran/app/run_thomas.f90) | `Thomas` em Python e `linear_solvers_mod` em Fortran, com `thomas`, `cyclic_thomas`, `prepare_thomas`, `solve_thomas`, `prepare_cyclic_thomas` e `solve_cyclic_thomas` | [Etapa 1](../docs/monografia/etapas/01-algoritmo-de-thomas.md), [etapa 2](../docs/monografia/etapas/02-thomas-periodico.md), [registro Thomas](../experiments/tomas/resultado-validacao.md), [registro periódico](../experiments/tomas/resultado-validacao-periodico.md), [teste Python](../tests/test_thomas.py), [teste periódico](../tests/test_cyclic_thomas.py), [teste Fortran](../tests/fortran/test_cyclic_thomas.f90) | 2.6, 4.1 e apêndice A |
| Malha cartesiana escalonada e periodicidade · [grid.py](../src/python/grid.py), [grid.f90](../src/fortran/grid.f90) | `grid_mod`, `create_grid` e `periodic_index` | [Etapa 3](../docs/monografia/etapas/03-malha-e-operadores.md), [registro de malha e operadores](../experiments/operadores/resultado-validacao-etapa-3.md), [teste Python](../tests/test_grid.py), [teste Fortran](../tests/fortran/test_grid.f90) | 2.3, 2.4, 3.2 e 4.1 |
| Operadores de diferenças finitas · [operators.py](../src/python/operators.py), [operators.f90](../src/fortran/operators.f90) | `operators_mod`, `derivative_x`, `derivative_y`, `laplacian`, `pressure_gradient`, `divergence` e `vorticity` | [Etapa 3](../docs/monografia/etapas/03-malha-e-operadores.md), [registro dos operadores escalonados](../experiments/operadores/resultado-validacao-escalonados.md), [teste Python](../tests/test_operators.py), [teste Fortran](../tests/fortran/test_operators.f90) | 2.2–2.4, 3.3 e 4.1 |
| Equação do calor explícita · [heat_explicit.py](../src/python/heat_explicit.py), [heat_explicit.f90](../src/fortran/heat_explicit.f90) | `heat_explicit_mod`, `stable_time_step` e `heat_step` | [Etapa 4](../docs/monografia/etapas/04-equacao-do-calor.md), [registro do calor explícito](../experiments/calor/resultado-calor-explicito.md), [teste Python](../tests/test_heat_explicit.py), [teste Fortran](../tests/fortran/test_heat_explicit.f90) | 2.4, 2.8, 3.6 e 4.1 |
| ADI, Helmholtz e calor implícito · [adi.py](../src/python/adi.py), [adi.f90](../src/fortran/adi.f90), [heat_implicit.py](../src/python/heat_implicit.py), [heat_implicit.f90](../src/fortran/heat_implicit.f90) | `adi_mod`, `heat_implicit_mod`, `prepare_adi`, `solve_adi`, `heat_step` e `solve_heat` | [Etapa 5](../docs/monografia/etapas/05-adi-helmholtz.md), [registro do calor implícito](../experiments/calor/resultado-calor-implicito.md), [teste Python ADI](../tests/test_adi.py), [teste Python calor implícito](../tests/test_heat_implicit.py), [teste Fortran ADI](../tests/fortran/test_adi.f90) | 2.4, 2.7, 3.3 e 4.1 |
| Poisson periódico · [poisson.py](../src/python/poisson.py), [poisson_fft.py](../src/python/poisson_fft.py), [poisson_fft.f90](../src/fortran/poisson_fft.f90), [FFTpack](../src/fortran/third_party/fftpack/README.md) | Híbrido em Python com `prepare_poisson` e `solve_poisson`. FFT2 em Python e no `poisson_fft_mod` com `prepare_poisson_fft` e `solve_poisson_fft`. | [Etapa 6](../docs/monografia/etapas/06-poisson-periodico.md), [comparação Python](../experiments/poisson/resultado-validacao-poisson.md), [teste híbrido](../tests/test_poisson.py), [teste FFT2 Python](../tests/test_poisson_fft.py), [teste FFT2 Fortran](../tests/fortran/test_poisson_fft.f90) | 2.5, 2.7, 3.3 e 4.1 |
| Projeção · [projection.py](../src/python/projection.py), [projection.f90](../src/fortran/projection.f90) | `projection_mod` e `project_velocity` | [Etapa 7](../docs/monografia/etapas/07-metodo-de-projecao.md), [registro da projeção](../experiments/projection/resultado-validacao.md), [teste Python](../tests/test_projection.py), [teste Fortran](../tests/fortran/test_projection.f90) | 2.2, 2.5, 3.3 e 4.1 |
| Convecção, AB2 e preditor · [convection.py](../src/python/convection.py), [convection.f90](../src/fortran/convection.f90), [time_integration.py](../src/python/time_integration.py), [time_integration.f90](../src/fortran/time_integration.f90), [predictor.py](../src/python/predictor.py), [predictor.f90](../src/fortran/predictor.f90) | `convection_mod`, `time_integration_mod`, `predictor_mod`, `convective_terms`, `adams_bashforth` e `predictor` | [Etapa 8](../docs/monografia/etapas/08-solver-navier-stokes.md), [registro Python do preditor](../experiments/operadores/resultado-validacao-preditor.md), [registro Fortran](../experiments/fortran/registros/resultado-conveccao-preditor-10-10.md), [teste AB2](../tests/test_time_integration.py), [teste Fortran do preditor](../tests/fortran/test_predictor.f90) | 2.4, 2.5, 3.3 e 4.2 |
| Solver integrado · [navier_stokes.py](../src/python/navier_stokes.py), [navier_stokes.f90](../src/fortran/navier_stokes.f90), [run_component.f90](../src/fortran/app/run_component.f90) | `navier_stokes_mod`, `prepare_navier_stokes`, `advance_step` e `solve_navier_stokes` | [Etapa 8](../docs/monografia/etapas/08-solver-navier-stokes.md), [Taylor–Green](../experiments/solver/registros/resultado-validacao-taylor-green.md), [teste Python](../tests/test_taylor_green.py), [teste Fortran](../tests/fortran/test_taylor_green.f90) | 3.3–3.6, 4.2 e apêndice A |
| Casos físicos e condições iniciais · [initial_conditions.py](../src/python/initial_conditions.py), [initial_conditions.f90](../src/fortran/initial_conditions.f90), [run_case.f90](../src/fortran/app/run_case.f90), [case_diagnostics.f90](../src/fortran/case_diagnostics.f90) | `initial_conditions_mod`, `kelvin_helmholtz`, `vortex_dipole`, `project_initial_velocity` e `case_diagnostics_mod::measure` | [Kelvin–Helmholtz](../docs/monografia/etapas/09-kelvin-helmholtz.md), [dipolos](../docs/monografia/etapas/09-dipolo-vortices.md), [consolidação](../docs/monografia/etapas/09-consolidacao-final.md), [registro da etapa 9](../experiments/solver/registros/resultado-consolidacao-etapa09.md), [teste de condições iniciais](../tests/test_initial_conditions.py), [teste cruzado dos casos](../tests/test_fortran_casos_fisicos.py) | 2.2, 3.1, 3.6 e 4.3 |
| Escalar passivo · [passive_scalar.py](../src/python/passive_scalar.py), [passive_scalar.f90](../src/fortran/passive_scalar.f90) | `passive_scalar_mod`, `convective_flux`, `prepare_passive_scalar`, `advance_scalar` e `scalar_diagnostics` | [Nota do escalar](../docs/monografia/etapas/09-escalar-passivo.md), [registro da validação](../experiments/solver/registros/resultado-validacao-passive-scalar.md), [teste Python](../tests/test_passive_scalar_integration.py), [teste Fortran](../tests/fortran/test_passive_scalar.f90) | 2.2, 3.3, 3.6 e 4.3 |
| Precisão, reduções e migração · [precision.f90](../src/fortran/precision.f90), [reductions.f90](../src/fortran/reductions.f90), [CMakeLists.txt](../src/fortran/CMakeLists.txt) | `precision_mod::dp`, `reductions_mod::numpy_sum` e `numpy_mean` | [Etapa 10](../docs/monografia/etapas/10-implementacao-fortran.md), [auditoria Fortran](../experiments/fortran/registros/resultado-auditoria-final-10-15.md), [teste de precisão](../tests/fortran/test_precision.f90), [testes de CTest](../tests/fortran/) | 2.10, 3.5, 3.9 e 4.7 |
| Refinamento, convergência e desempenho · [refinamento](../experiments/refinamento/), [convergência](../experiments/convergencia/), [desempenho](../experiments/desempenho/) e [consolidação](../experiments/consolidacao/) | [Executores de refinamento](../experiments/refinamento/comum/execucoes.py), [métricas](../experiments/convergencia/comum/metricas.py) e [benchmarks](../experiments/desempenho/benchmarks/executa_benchmarks.py) | [Etapa 11](../docs/monografia/etapas/11-refinamento-malha.md), [etapa 12](../docs/monografia/etapas/12-erro-convergencia.md), [etapa 13](../docs/monografia/etapas/13-desempenho-computacional.md), [etapa 14](../docs/monografia/etapas/14-ambiente-computacional.md), testes de [refinamento](../tests/test_refinamento.py), [convergência](../tests/test_convergencia.py) e [desempenho](../tests/test_desempenho.py) | 2.8–2.10, 3.7–3.9 e 4.4–4.9 |

## Referências teóricas

A [lista de trabalho](../docs/referencias/zz-referencias.md), as [pendências bibliográficas da fundamentação](../docs/monografia/capitulos/2-fundamentação/pendencias-bibliograficas-r3.md) e a [conferência R7](../docs/monografia/elementos-complementares/pendencias-bibliograficas-r7.md) complementam as chaves de [referencias.bib](referencias.bib).

| Chave | Material localizado | Assunto e ponto de consulta |
| --- | --- | --- |
| `danaila2007` | [Capítulo 12 de An Introduction to Scientific Computing](<../docs/referencias/Livro - [Ionut Danaila, Pascal Joly, et al] Introduction to Scientific Computing_ Twelve Computational Projects Solved with MATLAB-Springer (2006)-265-298.pdf>) | Seções 12.1–12.3, modelo e projeção. Seções 12.4–12.5, malha, discretização, ADI e Poisson. Seções 12.6–12.9, visualização, condições iniciais e implementação. |
| `panton2013`, `pozrikidis2017` | [Panton no BibTeX](referencias.bib) e [Fluid Dynamics de Pozrikidis](<../docs/referencias/Fluid Dynamics Theory, Computation, and Numerical Simulation (Pozrikidis, Constantine) (z-library.sk, 1lib.sk, z-lib.sk).pdf>) | Conservação, adimensionalização, vorticidade e função corrente em 2.1–2.2. |
| `maliska2004`, `leveque2007` | [Maliska](<../docs/referencias/Transferência de Calor e Mecânica dos Fluidos Computacional.pdf>) e [LeVeque](<../docs/referencias/Finite Difference Methods for Ordinary and Partial -- Randall J_ LeVeque --2007.pdf>) | CFD e discretização, diferenças finitas, estabilidade e convergência em 2.1, 2.3 e 2.8–2.9. |
| `ferziger2002`, `ferziger2020` | [3ª edição de Computational Methods for Fluid Dynamics](<../docs/referencias/Computational methods for fluid dynamics.pdf>) e [4ª edição no BibTeX](referencias.bib) | Malha escalonada na 3ª edição, seção 7.2.2. Balanços, Reynolds e tratamento da pressão na 4ª edição, citada em 2.2. |
| `ford2015`, `press2007` | [Ford](../docs/referencias/ford-2014-numerical-linear-algebra.pdf) e [Numerical Recipes](<../docs/referencias/Numerical Recipes-The Art of Scientific Computing 3rd Edition (Press et al).pdf>) | Thomas em Ford, § 9.2 e 9.4. Sistemas cíclicos em Press et al., ` 2.7.2. Consulte 2.6–2.7 e etapas 1–2. |
| `chorin1968`, `harlow1965`, `fambri2016`, `roache1998` | [Artigos e DOI no BibTeX](referencias.bib) | Projeção, arranjo escalonado, referência para Taylor–Green e critérios de verificação. |
| `harris2020`, `metcalf2023` | [NumPy no BibTeX](referencias.bib) e [Modern Fortran Explained](<../docs/referencias/Modern Fortran Explained Incorporating Fortran 2023 (Michael Metcalf, John Reid, Malcolm Cohen etc.) (z-library.sk, 1lib.sk, z-lib.sk).pdf>) | Contexto de implementação em 2.10 e 3.4–3.5. Os resultados de desempenho ficam nos registros da etapa 13. |

## Divergências localizadas

| Localização | Ponto para conferência |
| --- | --- |
| [Fundamentação em LaTeX](Textuais/02-Fundamentacao.tex), [índice Markdown](../docs/monografia/capitulos/2-fundamentação/02-fundamentacao.md) e [mapa editorial](../docs/monografia/mapa-da-monografia.md) | O Markdown reúne em 2.6 os assuntos das seções 2.6 e 2.7 do LaTeX. A numeração das três seções seguintes difere entre os formatos. Alguns comentários `Versao Markdown` nos arquivos TeX, como o de [2.1](Textuais/02-fundamentacao/2.1-computacao-cientifica-e-cfd.tex), grafam `2-fundamentacao`. A pasta Markdown se chama `2-fundamentação`. |
| [Seção 2.1 LaTeX](Textuais/02-fundamentacao/2.1-computacao-cientifica-e-cfd.tex), [metodologia 3.3](Textuais/03-metodologia/3.3-formulacao-discretizada.tex) e [registro de Poisson](../experiments/poisson/resultado-validacao-poisson.md) | A seção 2.1 descreve FFT com tridiagonais periódicos. A variante híbrida está em [poisson.py](../src/python/poisson.py). Os solvers integrados [Python](../src/python/navier_stokes.py) e [Fortran](../src/fortran/navier_stokes.f90) preparam FFT2. |
| [Seção 2.9 LaTeX](Textuais/02-fundamentacao/2.9-erro-e-convergencia-numerica.tex) e [referencias.bib](referencias.bib) | A chave `guermond2006` é citada e está ausente no BibTeX. |
| Metodologia LaTeX [3.1](Textuais/03-metodologia/3.1-problema-e-dominio-computacional.tex), [3.3](Textuais/03-metodologia/3.3-formulacao-discretizada.tex) e [3.4](Textuais/03-metodologia/3.4-implementacao-de-referencia-em-python.tex) | Remissões a rótulos ausentes no LaTeX atual, `subsec:taylor-green`, `eq:coeficientes-helmholtz`, `eq:sistema-helmholtz`, `subsec:adams-bashforth` e `subsec:python-numpy`. |
| [Roteiro científico](../docs/roteiro-de-desenvolvimento.md), [AGENTS.md](../AGENTS.md) e [código real](../src/python/) | O roteiro e o guia usam `linear_solvers.py` como nome planejado. Thomas está em [thomas.py](../src/python/thomas.py) e [linear_solvers.f90](../src/fortran/linear_solvers.f90). |
| [Exemplar de Danaila](<../docs/referencias/Livro - [Ionut Danaila, Pascal Joly, et al] Introduction to Scientific Computing_ Twelve Computational Projects Solved with MATLAB-Springer (2006)-265-298.pdf>) e [conferência R7](../docs/monografia/elementos-complementares/pendencias-bibliograficas-r7.md) | O nome do PDF parcial traz `2006`. A entrada `danaila2007` registra o ano editorial conferido em R7. |
