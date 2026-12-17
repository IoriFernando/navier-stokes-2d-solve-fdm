# R1 — matriz de evidências para a redação

Inventário editorial retrospectivo. Os códigos E1–E16 apontam para registros experimentais já produzidos. O mapeamento dos objetivos foi atualizado em R2 para refletir os seis objetivos originais do pré-TCC. A [auditoria documental](auditoria-documental-r1.md) delimita as afirmações. As seções Markdown são rascunhos de trabalho. O texto final está em `monografia-latex/Textuais/`. As figuras abaixo são candidatas à seleção, sem numeração definitiva na monografia.

## Objetivos e etapas

| Objetivo da [seção 1.5](capitulos/1-introdução/1.5-objetivos-especificos.md) | Etapas que fornecem evidência | Alcance comprovado |
| --- | --- | --- |
| 1 — fundamentos matemáticos | E7–E9; seções 2.2 e 3.4–3.6 | Atendido no âmbito teórico e metodológico; os ensaios não provam as equações contínuas. |
| 2 — discretização espacial e temporal | E3–E8; seções 2.3–2.4, 3.2–3.5 e 4.1 | Atendido: operadores, malha e avanço aplicados e verificados nas configurações testadas. |
| 3 — implementação modular em Fortran e equivalência com Python | E10, E12–E14; seções 3.7 e 4.4 | Atendido: tradução modular e equivalência numérica dentro de tolerância, sem identidade bit a bit. |
| 4 — convergência e monitoramento da estabilidade | E4–E5, E8–E9, E11–E12, E14–E15; seção 4.3 | Parcialmente atendido: ordens analíticas de Taylor–Green e indicadores monitorados; limite geral não determinado; KH sem regime assintótico ou GCI. |
| 5 — verificação analítica e comparação com a literatura | E8–E10 e E15–E16, seções 3.6, 3.8 e 4.2–4.3 | Taylor–Green com solução analítica e comparação quantitativa com erros publicados. Os casos físicos têm comparação parcial com as figuras do livro. |
| 6 — desempenho computacional em comparação com Python | E11, E13–E14; seções 3.8–3.9 e 4.5 | Atendido nas implementações e na máquina medidas: tempo, memória, custo e variabilidade. |

## Índice das evidências E1–E16

| Código | Nota e registro principal | Resultado transferível à monografia |
| --- | --- | --- |
| E1 | [Thomas](etapas/01-algoritmo-de-thomas.md); [validação](../../experiments/tomas/resultado-validacao.md) | Solução conhecida, resíduo e comparação NumPy. |
| E2 | [Thomas periódico](etapas/02-thomas-periodico.md); [validação](../../experiments/tomas/resultado-validacao-periodico.md) | Quatro métricas e correção cíclica nos casos ensaiados. |
| E3 | [Malha e operadores](etapas/03-malha-e-operadores.md); [síntese](../../experiments/operadores/resultado-validacao.md) | Identidade $D_hG_h=\Delta_h$ e ordens dos operadores. |
| E4 | [Calor](etapas/04-equacao-do-calor.md); [registro](../../experiments/calor/resultado-calor-explicito.md) | Erros transientes, equilíbrio, refinamento e figuras. |
| E5 | [ADI/Helmholtz](etapas/05-adi-helmholtz.md); [calor implícito](../../experiments/calor/resultado-calor-implicito.md); [desempenho térmico](../../experiments/calor/resultado-desempenho-calor.md) | Fatoração, ordem e comparação ao mesmo resíduo alvo. |
| E6 | [Poisson](etapas/06-poisson-periodico.md); [validação](../../experiments/poisson/resultado-validacao-poisson.md) | Solvers híbrido e FFT2; modo constante e refinamento. |
| E7 | [Projeção](etapas/07-metodo-de-projecao.md); [registro](../../experiments/projection/resultado-validacao.md) | Divergência, resíduo, pressão e comparação híbrido–FFT2. |
| E8 | [Solver Python](etapas/08-solver-navier-stokes.md); [integração](../../experiments/solver/registros/resultado-validacao-integracao.md); [Taylor–Green](../../experiments/solver/registros/resultado-validacao-taylor-green.md) | Integração, conservação e erro analítico de um modo. |
| E9 | [KH](etapas/09-kelvin-helmholtz.md), [dipolos](etapas/09-dipolo-vortices.md), [escalar](etapas/09-escalar-passivo.md), [consolidação](etapas/09-consolidacao-final.md); [tabelas](../../experiments/solver/resultados/consolidacao_etapa09/comparacao_casos.csv) | Seis configurações; figuras 12.5–12.8 e limites da comparação física. |
| E10 | [Fortran](etapas/10-implementacao-fortran.md); [auditoria final](../../experiments/fortran/registros/resultado-auditoria-final.md) | Equivalência Python × Fortran e testes nativos nas configurações registradas. |
| E11 | [Refinamento](etapas/11-refinamento-malha.md); [registro](../../experiments/refinamento/registros/resultado-refinamento.md) | Malhas, diferenças sucessivas e limites de KH. |
| E12 | [Erro e convergência](etapas/12-erro-convergencia.md); [registro](../../experiments/convergencia/registros/resultado-erro-convergencia.md); [tabelas](../../experiments/convergencia/resultados/tabelas_resultados.md) | Ordens analíticas de Taylor–Green; ordens aparentes do dipolo; KH sem regime assintótico. |
| E13 | [Desempenho](etapas/13-desempenho-computacional.md); [registro](../../experiments/desempenho/registros/resultado-desempenho.md); [tabelas](../../experiments/desempenho/resultados/tabelas_desempenho.md) | Tempo, memória, escalabilidade e variabilidade de uma máquina. |
| E14 | [Ambiente](etapas/14-ambiente-computacional.md); [auditoria](../../experiments/consolidacao/registros/resultado-auditoria-final.md); [guia](../guia-de-reproducao.md) | Ambiente, integridade, reprodutibilidade e regressão final documentada. |
| E15 | Taylor–Green; [validação](../../experiments/solver/registros/resultado-validacao-taylor-green.md); [Fortran](../../experiments/fortran/registros/resultado-taylor-green-10-13.md) | Referência analítica do solver integrado: erros, ordens espaciais e temporais e evolução para três números de Reynolds. |
| E16 | [Comparação externa de Taylor–Green](../../experiments/solver/registros/resultado-comparacao-taylor-green.md) | Erros $L_2$ de $u$ em $t_f=0{,}1$, ordens locais e sensibilidade à redução do passo. A comparação usa a Tabela 1 de Ferrari e Dumbser (2024). |

## Capítulo 1 — Introdução

| Subseção | Objetivo e material de suporte |
| --- | --- |
| [1.1](capitulos/1-introdução/1.1-contextualizacao-de-cfd-e-navier-stokes.md) | Delimitar CFD e problema 2D incompressível; fontes de contexto em `referencias.bib`: `maliska2004`, `pozrikidis2017`, `pitac2005`, sujeitas à conferência de cada afirmação. |
| [1.2](capitulos/1-introdução/1.2-problema-de-pesquisa.md) | Pergunta Python × Fortran, erro e desempenho; resposta deve seguir E10–E14 e ressalva de estabilidade. |
| [1.3](capitulos/1-introdução/1.3-justificativa.md) | Razão científica e computacional; separar motivação bibliográfica de resultados próprios E9–E13. |
| [1.4](capitulos/1-introdução/1.4-objetivo-geral.md) | Conferir correspondência com o problema 1.2 e com a conclusão 5.2. |
| [1.5](capitulos/1-introdução/1.5-objetivos-especificos.md) | Seis objetivos do pré-TCC mapeados na primeira tabela; o objetivo 4 não autoriza afirmar limite de estabilidade medido. |
| [1.6](capitulos/1-introdução/1.6-organizacao-do-trabalho.md) | Descrever os capítulos e a passagem Python → Fortran → análise, sem antecipar conclusões. |

## Capítulo 2 — Fundamentação teórica

As chaves citadas são as entradas existentes em [referencias.bib](../../monografia-latex/referencias.bib); não substituem conferência no exemplar. Equações da fonte e derivações próprias devem ser distinguidas.

| Subseção | Referência, equações ou algoritmo a tratar | Evidência que delimita o uso |
| --- | --- | --- |
| [2.1](capitulos/2-fundamentação/2.1-computacao-cientifica-e-cfd.md) | Contexto: `pitac2005`, `maliska2004`, `pozrikidis2017`. | E14 delimita o trabalho realizado. |
| [2.2](capitulos/2-fundamentação/2.2-equacoes-de-navier-stokes-incompressiveis-2d.md) | Continuidade, momento, hipóteses incompressíveis e função corrente: `danaila2007`, `pozrikidis2017`. | E8–E9; distinguir equação contínua da inicialização discreta. |
| [2.3](capitulos/2-fundamentação/2.3-metodo-das-diferencas-finitas.md) | Expansão de Taylor e diferenças centradas: `leveque2007`. | E3–E4, E11–E12. |
| [2.4](capitulos/2-fundamentação/2.4-discretizacao-espacial-e-temporal.md) | Malha escalonada, calor, convecção, AB2, Crank–Nicolson: `danaila2007`, `leveque2007`; registrar fórmulas próprias. | E3–E5 e E8; pressão bruta e alinhada têm tempos distintos. |
| [2.5](capitulos/2-fundamentação/2.5-metodo-de-projecao.md) | $D_hG_h=\Delta_h$ e correção de pressão: `chorin1968`, `danaila2007`. | E7 e E8; redação Markdown e LaTeX alinhadas em R3. |
| [2.6](capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas.md) | Thomas, Sherman–Morrison, fatoração ADI, Poisson e modo singular: `ford2015`, `press2007`, `danaila2007`. | E1–E2, E5–E7; distinguir Poisson híbrido Python de FFT2 Fortran. |
| [2.7](capitulos/2-fundamentação/2.7-estabilidade-e-condicao-cfl.md) | Estabilidade modal do calor e número CFL; fonte e hipótese por esquema. | E4–E5, E8–E9, E14; nenhum limite geral do solver foi determinado. |
| [2.8](capitulos/2-fundamentação/2.8-erro-e-convergencia-numerica.md) | $L_1$, $L_2$, $L_\infty$, ordens locais e regressão: `leveque2007`, `roache1998` quando a afirmação corresponder à fonte. | E11–E12; sem Richardson/GCI aplicado aos casos físicos. |
| [2.9](capitulos/2-fundamentação/2.9-desempenho-computacional-em-python-e-fortran.md) | Medição de tempo, memória e escalabilidade; bibliografia de contexto deve ser conferida. | E13–E14; benchmarks não definem superioridade geral da linguagem. |

## Capítulo 3 — Metodologia

| Subseção | Algoritmo, parâmetros e evidência a transferir |
| --- | --- |
| [3.1](capitulos/3-metodologia/3.1-problema-e-dominio-computacional.md) | Domínio periódico, problema de valor inicial e sequência de testes das etapas 1–9. |
| [3.2](capitulos/3-metodologia/3.2-malha-operadores-e-sistemas-tridiagonais.md) | Thomas convencional e periódico, malha e posições de avaliação, estênceis e verificações E1–E3. |
| [3.3](capitulos/3-metodologia/3.3-equacao-do-calor.md) | Equação do calor por Euler explícito e Crank–Nicolson com ADI, com referências contínua e discreta (E4–E5). |
| [3.4](capitulos/3-metodologia/3.4-poisson-e-metodo-de-projecao.md) | Poisson híbrido e FFT2, compatibilidade, resíduo e verificação da projeção (E6–E7). |
| [3.5](capitulos/3-metodologia/3.5-integracao-do-solver-de-navier-stokes.md) | Convecção, AB2, preditor ADI e laço integrado do solver com FFT2 (E8). Discretização e integração do escalar passivo (E9). |
| [3.6](capitulos/3-metodologia/3.6-casos-fisicos.md) | Condições iniciais, quatro casos de Danaila e seis configurações de Kelvin–Helmholtz e dipolos com escalar, com diagnósticos de E9. |
| [3.7](capitulos/3-metodologia/3.7-implementacao-em-fortran.md) | Migração modular, FFTPACK, compilação e equivalência calibrada (E10). |
| [3.8](capitulos/3-metodologia/3.8-refinamento-metricas-e-desempenho.md) | Refinamento, referências entre malhas, ordens de convergência e protocolo de tempo e memória (E11–E13). |
| [3.9](capitulos/3-metodologia/3.9-ambiente-computacional-dos-testes.md) | Ambiente de execução e conferência dos artefatos (E13–E14). |

## Capítulo 4 — Resultados e discussão

Os CSVs e registros são a fonte dos números; as figuras selecionadas em R5 são ilustrações desses dados, com escalas, tempos, malhas e legendas declarados. [Pendências editoriais R5](capitulos/4-Resultados/pendencias-bibliograficas-r5.md).

| Seção | Registros e resultados | Figuras no texto (apêndice entre parênteses) |
| --- | --- | --- |
| [4.1 Verificação numérica](../../monografia-latex/Textuais/04-resultados/4.1-verificacao-numerica.tex) | E1–E8, E10: [Thomas](../../experiments/tomas/resultado-validacao.md), [operadores](../../experiments/operadores/resultado-validacao.md), [calor](../../experiments/calor/resultado-calor-explicito.md), [ADI](../../experiments/calor/resultado-calor-implicito.md), [Poisson](../../experiments/poisson/resultado-validacao-poisson.md), [projeção](../../experiments/projection/resultado-validacao.md), [integração](../../experiments/solver/registros/resultado-validacao-integracao.md), [escalar](../../experiments/solver/registros/resultado-validacao-passive-scalar.md) e [auditoria Fortran](../../experiments/fortran/registros/resultado-auditoria-final.md). | [Incremento do calor](../../figures/heat_convergence.png) e figuras 01–05 da [projeção](../../experiments/projection/figures/pdf/) ([contornos do calor](../../figures/heat_contours.png), [identidade residual](../../experiments/projection/figures/pdf/08-identidade-residual.pdf), [energia](../../experiments/solver/figures/pdf/integracao_energia.pdf), [divergência](../../experiments/solver/figures/pdf/integracao_divergencia.pdf)). |
| [4.2 Casos físicos](../../monografia-latex/Textuais/04-resultados/4.2-simulacao-dos-casos-fisicos.tex) | E9–E10: [comparação dos seis casos](../../experiments/solver/resultados/consolidacao_etapa09/comparacao_casos.csv), [consolidação](../../experiments/solver/registros/resultado-consolidacao.md) e [casos em Fortran](../../experiments/fortran/registros/resultado-casos-fisicos-10-14.md); comparação física parcial. | Figuras 12.5 e 12.6 de [KH 1](../../experiments/solver/resultados/caso1_kelvin_helmholtz/figuras/) e [KH 2](../../experiments/solver/resultados/caso2_kelvin_helmholtz/figuras/) e painéis dos dipolos em [`consolidacao_etapa09/figuras/`](../../experiments/solver/resultados/consolidacao_etapa09/figuras/). |
| [4.3 Precisão, convergência e estabilidade](../../monografia-latex/Textuais/04-resultados/4.3-precisao-convergencia-e-estabilidade.tex) | E4–E5, E9, E11–E12 e E15–E16. [Taylor–Green](../../experiments/solver/registros/resultado-validacao-taylor-green.md), [comparação externa](../../experiments/solver/registros/resultado-comparacao-taylor-green.md), [erro e convergência](../../experiments/convergencia/registros/resultado-erro-convergencia.md), [ordens aparentes](../../experiments/convergencia/resultados/casos_ordens_aparentes.csv) e [refinamento](../../experiments/refinamento/registros/resultado-refinamento.md). | Taylor–Green [espacial](../../experiments/solver/figures/pdf/taylor_green_convergencia_espacial.pdf), [temporal](../../experiments/solver/figures/pdf/taylor_green_convergencia_temporal.pdf), [vorticidade](../../experiments/solver/figures/pdf/taylor_green_vorticidade.pdf) e [comparação externa](../../experiments/fortran/resultados/taylor_green/figuras/comparacao_convergencia_taylor_green.pdf). [KH 1 por malha](../../experiments/refinamento/resultados/figuras/caso1_omega_malhas.png) e [mínimo do escalar](../../experiments/convergencia/resultados/figuras/kh_minimo_escalar.png). |
| [4.4 Equivalência Python–Fortran](../../monografia-latex/Textuais/04-resultados/4.4-equivalencia-python-fortran.tex) | E10–E13: [campos dos casos físicos](../../experiments/fortran/resultados/casos_fisicos/comparacao_campos.csv), [Taylor–Green em Fortran](../../experiments/fortran/registros/resultado-taylor-green-10-13.md), [calibração](../../experiments/fortran/resultados/calibracao_trajetoria/calibracao_trajetoria.json), [erros e ordens cruzados](../../experiments/convergencia/resultados/python_fortran_erros_ordens.csv) e [equivalência dos benchmarks](../../experiments/desempenho/resultados/equivalencia.csv). | Nenhuma; [escala das diferenças](../../experiments/convergencia/resultados/figuras/python_fortran_escala.png) permanece no registro. |
| [4.5 Desempenho](../../monografia-latex/Textuais/04-resultados/4.5-desempenho-computacional.tex) | E13–E14: [análise](../../experiments/desempenho/registros/resultado-desempenho.md), [estatísticas](../../experiments/desempenho/resultados/estatisticas.csv), [ambiente](../../experiments/desempenho/resultados/ambiente.json), [escalabilidade](../../experiments/desempenho/resultados/escalabilidade.csv) e [tabelas](../../experiments/desempenho/resultados/tabelas_desempenho.md). | [Speedup](../../experiments/desempenho/resultados/figuras/speedup.png) (tabela no apêndice), [memória](../../experiments/desempenho/resultados/figuras/memoria.png) e [escalabilidade](../../experiments/desempenho/resultados/figuras/escalabilidade.png); as três incluem séries de Taylor–Green. |

## Capítulo 5 — Conclusão

| Subseção | Base e limite |
| --- | --- |
| [5.1](capitulos/5-conclusão/5.1-principais-resultados.md) | Síntese de E1–E14 já discutidos em 4.1–4.9: cadeia numérica, Taylor–Green, casos físicos, equivalência e desempenho; sem nova medição. |
| [5.2](capitulos/5-conclusão/5.2-resposta-ao-problema-de-pesquisa.md) | Pergunta e objetivos originais de 1.2, 1.4–1.5; avaliação individual com E3–E14: objetivos 1–3 atendidos, 4 parcial, 5 analítico com alcance físico parcial, 6 nas configurações medidas. |
| [5.3](capitulos/5-conclusão/5.3-limitacoes.md) | E8–E14: pressão bruta, KH sem regime assintótico, reprodução física parcial, $\psi_0=\pm0{,}1$ como hipótese, escalar oscilatório, sem limite de estabilidade ou GCI, uma máquina de desempenho. |
| [5.4](capitulos/5-conclusão/5.4-trabalhos-futuros.md) | Propostas decorrentes de E9, E11–E14: estabilidade, refinamento, otimização e interface gráfica; nenhuma apresentada como resultado. |

## Elementos complementares — R7

| Elemento | Base e limite |
| --- | --- |
| [Resumo e *abstract*](elementos-complementares/pre-textuais.md) | Síntese de 4.5, 4.7, 5.1 e 5.2; números de E12–E13 já citados no corpo; sem resultado novo. |
| Siglas e símbolos | Siglas e notação efetivamente usadas nos arquivos LaTeX dos capítulos. |
| [Apêndice A](elementos-complementares/pos-textuais.md) | Algoritmos e dedução de Thomas periódico (seções 2.6, 3.2 e 3.5) e trechos complementares de código das seções 3.5 e 3.6 (E1–E2, E8–E9). |
| Apêndice B | [Guia de reprodução](../guia-de-reproducao.md), com o ambiente na tabela da seção 3.9 e os registros principais dos códigos E1–E16 citados na introdução do capítulo 4. |
| Apêndice C | Diagnósticos complementares do capítulo 4: contornos do calor, varreduras ADI, identidade residual, energia e divergência do solver integrado e tabela de *speedup*. |
| Anexos | Nenhum: não há material de terceiros reproduzido. |
| [Referências](elementos-complementares/pendencias-bibliograficas-r7.md) | BibTeX conferido em exemplares locais e registros de DOI; pendências registradas. |
