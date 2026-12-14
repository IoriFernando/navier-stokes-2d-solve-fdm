# R1 — matriz de evidências para a redação

Inventário editorial retrospectivo. Os códigos E1–E14 apontam para registros já produzidos; não representam novas medições. O mapeamento dos objetivos foi atualizado em R2 para refletir os seis objetivos originais do pré-TCC. A [auditoria documental](auditoria-documental-r1.md) delimita as afirmações. As seções Markdown são rascunhos de trabalho; os arquivos em `monografia-latex/Textuais/` são o destino do texto final. As figuras abaixo são candidatas à seleção, sem numeração definitiva na monografia.

## Objetivos e etapas

| Objetivo da [seção 1.5](capitulos/1-introdução/1.5-objetivos-especificos.md) | Etapas que fornecem evidência | Alcance comprovado |
| --- | --- | --- |
| 1 — fundamentos matemáticos | E7–E9; seções 2.2 e 3.3 | Atendido no âmbito teórico e metodológico; os ensaios não provam as equações contínuas. |
| 2 — discretização espacial e temporal | E3–E8; seções 2.3–2.4, 3.2–3.3 e 4.1–4.2 | Atendido: operadores, malha e avanço aplicados e verificados nas configurações testadas. |
| 3 — implementação modular em Fortran | E10, E12–E14; seções 3.5 e 4.7 | Atendido: tradução modular e equivalência numérica dentro de tolerância, sem identidade bit a bit. |
| 4 — estabilidade e convergência | E4–E5, E8–E9, E11–E12, E14; seções 4.5–4.6 | Parcialmente atendido: ordens analíticas de Taylor–Green e indicadores monitorados; limite geral não determinado; KH sem regime assintótico ou GCI. |
| 5 — validação em problema clássico | E8–E10; seções 3.6 e 4.2–4.3 | Atendido analiticamente por Taylor–Green, com alcance físico parcial nas comparações com o livro. |
| 6 — desempenho computacional | E11, E13–E14; seções 3.8–3.9 e 4.8–4.9 | Atendido nas implementações e na máquina medidas: tempo, memória, custo e variabilidade. |

## Índice das 14 etapas

| Código | Nota e registro principal | Resultado transferível à monografia |
| --- | --- | --- |
| E1 | [Thomas](etapas/01-algoritmo-de-thomas.md); [validação](../../experiments/tomas/resultado-validacao.md) | Solução conhecida, resíduo e comparação NumPy. |
| E2 | [Thomas periódico](etapas/02-thomas-periodico.md); [validação](../../experiments/tomas/resultado-validacao-periodico.md) | Quatro métricas e correção cíclica nos casos ensaiados. |
| E3 | [Malha e operadores](etapas/03-malha-e-operadores.md); [síntese](../../experiments/operadores/resultado-validacao-etapa-3.md) | Identidade $D_hG_h=\Delta_h$ e ordens dos operadores. |
| E4 | [Calor](etapas/04-equacao-do-calor.md); [registro](../../experiments/calor/resultado-calor-explicito.md) | Erros transientes, equilíbrio, refinamento e figuras. |
| E5 | [ADI/Helmholtz](etapas/05-adi-helmholtz.md); [calor implícito](../../experiments/calor/resultado-calor-implicito.md); [desempenho térmico](../../experiments/calor/resultado-desempenho-calor.md) | Fatoração, ordem e comparação ao mesmo resíduo alvo. |
| E6 | [Poisson](etapas/06-poisson-periodico.md); [validação](../../experiments/poisson/resultado-validacao-poisson.md) | Solvers híbrido e FFT2; modo constante e refinamento. |
| E7 | [Projeção](etapas/07-metodo-de-projecao.md); [registro](../../experiments/projection/resultado-validacao.md) | Divergência, resíduo, pressão e comparação híbrido–FFT2. |
| E8 | [Solver Python](etapas/08-solver-navier-stokes.md); [integração](../../experiments/solver/registros/resultado-validacao-integracao.md); [Taylor–Green](../../experiments/solver/registros/resultado-validacao-taylor-green.md) | Integração, conservação e erro analítico de um modo. |
| E9 | [KH](etapas/09-kelvin-helmholtz.md), [dipolos](etapas/09-dipolo-vortices.md), [escalar](etapas/09-escalar-passivo.md), [consolidação](etapas/09-consolidacao-final.md); [tabelas](../../experiments/solver/resultados/consolidacao_etapa09/comparacao_casos.csv) | Seis configurações; figuras 12.5–12.8 e limites da comparação física. |
| E10 | [Fortran](etapas/10-implementacao-fortran.md); [auditoria final](../../experiments/fortran/registros/resultado-auditoria-final-10-15.md) | Equivalência Python × Fortran e testes nativos nas configurações registradas. |
| E11 | [Refinamento](etapas/11-refinamento-malha.md); [registro](../../experiments/refinamento/registros/resultado-refinamento-etapa11.md) | Malhas, diferenças sucessivas e limites de KH. |
| E12 | [Erro e convergência](etapas/12-erro-convergencia.md); [registro](../../experiments/convergencia/registros/resultado-erro-convergencia-etapa12.md); [tabelas](../../experiments/convergencia/resultados/tabelas_resultados.md) | Ordens analíticas de Taylor–Green; ordens aparentes do dipolo; KH sem regime assintótico. |
| E13 | [Desempenho](etapas/13-desempenho-computacional.md); [registro](../../experiments/desempenho/registros/resultado-desempenho-etapa13.md); [tabelas](../../experiments/desempenho/resultados/tabelas_desempenho.md) | Tempo, memória, escalabilidade e variabilidade de uma máquina. |
| E14 | [Ambiente](etapas/14-ambiente-computacional.md); [auditoria](../../experiments/consolidacao/registros/resultado-auditoria-final-etapa14.md); [guia](../guia-de-reproducao.md) | Ambiente, integridade, reprodutibilidade e regressão final documentada. |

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
| [3.1](capitulos/3-metodologia/3.1-problema-e-dominio-computacional.md) | Domínios e hipóteses de E8–E9; [configurações dos casos](../../experiments/solver/resultados/README.md). |
| [3.2](capitulos/3-metodologia/3.2-malha-e-condicoes-de-contorno.md) | Malha periódica escalonada, posições de $p,u,v,\chi$ e índices E3, E6–E7, E9. |
| [3.3](capitulos/3-metodologia/3.3-formulacao-discretizada.md) | Operadores, convecção, ADI, Poisson FFT2, AB2, projeção E3–E8 e transporte conservativo do escalar E9; primeiro passo e pressão bruta. Poisson FFT–Thomas foi verificado separadamente em E6. |
| [3.4](capitulos/3-metodologia/3.4-implementacao-de-referencia-em-python.md) | Interfaces e ordem do avanço E1–E9; [nota do solver](etapas/08-solver-navier-stokes.md). |
| [3.5](capitulos/3-metodologia/3.5-implementacao-em-fortran.md) | Migração modular, FFTPACK, equivalência calibrada e diferenças de interface E10; [registro 10.15](../../experiments/fortran/registros/resultado-auditoria-final-10-15.md). Redigida em R4. |
| [3.6](capitulos/3-metodologia/3.6-casos-de-validacao.md) | Soluções conhecidas E1–E7, Taylor–Green E8, KH/dipolos/escalar E9, comparação Fortran E10, restrições de malha E11–E12 e conferência E14; métodos separados dos resultados. |
| [3.7](capitulos/3-metodologia/3.7-refinamento-de-malha.md) | Séries, transferências e referência de malha E11–E12; [execuções](../../experiments/refinamento/resultados/execucoes_refinamento.csv). |
| [3.8](capitulos/3-metodologia/3.8-metricas-de-erro-convergencia-e-desempenho.md) | Normas, pressão alinhada, critérios, ordens locais e aparentes, regressões, fronteira de medição, dez repetições e três aquecimentos E11–E13. |
| [3.9](capitulos/3-metodologia/3.9-ambiente-computacional-dos-testes.md) | Ambiente de E13–E14; [guia de reprodução](../guia-de-reproducao.md). |

## Capítulo 4 — Resultados e discussão

Os CSVs e registros são a fonte dos números; as figuras selecionadas em R5 são ilustrações desses dados, com escalas, tempos, malhas e legendas declarados. [Pendências editoriais R5](capitulos/4-Resultados/pendencias-bibliograficas-r5.md).

| Subseção | Tabelas e resultados candidatos | Figuras candidatas |
| --- | --- | --- |
| [4.1](capitulos/4-Resultados/4.1-validacao-dos-algoritmos-basicos.md) | E1–E7: [Thomas](../../experiments/tomas/resultado-validacao.md), [ADI](../../experiments/calor/resultado-calor-implicito.md), [Poisson](../../experiments/poisson/resultado-validacao-poisson.md), [projeção](../../experiments/projection/resultado-validacao.md). | [Divergência da projeção](../../experiments/projection/figures/png/02-divergentes.png). |
| [4.2](capitulos/4-Resultados/4.2-validacao-do-solver-de-navier-stokes.md) | E8–E12, E14: [integração](../../experiments/solver/registros/resultado-validacao-integracao.md), [Taylor–Green](../../experiments/solver/registros/resultado-validacao-taylor-green.md), [escalar](../../experiments/solver/registros/resultado-validacao-passive-scalar.md), [auditoria de convergência](../../experiments/convergencia/registros/resultado-erro-convergencia-etapa12.md) e [consolidação final](../../experiments/consolidacao/registros/resultado-auditoria-final-etapa14.md). | [Erro espacial Taylor–Green](../../experiments/convergencia/resultados/figuras/tg_convergencia_espacial.png). |
| [4.3](capitulos/4-Resultados/4.3-resultados-de-cfd.md) | E9: [comparação dos seis casos](../../experiments/solver/resultados/consolidacao_etapa09/comparacao_casos.csv) e [interpretação documentada](../../experiments/solver/registros/resultado-consolidacao-etapa09.md); comparação física parcial. | [KH 1](../../experiments/solver/resultados/consolidacao_etapa09/figuras/figura_12_5.png), [KH 2](../../experiments/solver/resultados/consolidacao_etapa09/figuras/figura_12_6.png), [dipolo 3B](../../experiments/solver/resultados/consolidacao_etapa09/figuras/figura_12_7.png), [colisão 4B](../../experiments/solver/resultados/consolidacao_etapa09/figuras/figura_12_8.png). |
| [4.4](capitulos/4-Resultados/4.4-analise-de-erro.md) | E3–E5, E8, E12: [operadores](../../experiments/operadores/resultado-validacao-etapa-3.md), [calor](../../experiments/calor/resultado-calor-explicito.md), [Taylor–Green](../../experiments/convergencia/resultados/tg_erros.csv) e [fração temporal](../../experiments/convergencia/resultados/figuras/contribuicao_temporal.png). | [Contornos do calor](../../figures/heat_contours.png). |
| [4.5](capitulos/4-Resultados/4.5-analise-de-convergencia.md) | E11–E12: [ordens espaciais](../../experiments/convergencia/resultados/tg_ordens_espaciais.csv), [temporais](../../experiments/convergencia/resultados/tg_ordens_temporais.csv), [aparentes](../../experiments/convergencia/resultados/casos_ordens_aparentes.csv). | [Taylor–Green temporal](../../experiments/convergencia/resultados/figuras/tg_convergencia_temporal.png). |
| [4.6](capitulos/4-Resultados/4.6-estabilidade-numerica.md) | E4–E5, E8–E9, E12: CFL, divergência, conservação e extremos do escalar nas trajetórias; sem fronteira geral de estabilidade. | [Calor: incremento](../../figures/heat_convergence.png), [KH: mínimo de escalar](../../experiments/convergencia/resultados/figuras/kh_minimo_escalar.png). |
| [4.7](capitulos/4-Resultados/4.7-comparacao-python-fortran.md) | E10–E13: [erros e ordens cruzados](../../experiments/convergencia/resultados/python_fortran_erros_ordens.csv), [equivalência dos benchmarks](../../experiments/desempenho/resultados/equivalencia.csv). | Tabelas numéricas selecionadas; [escala das diferenças](../../experiments/convergencia/resultados/figuras/python_fortran_escala.png) permanece no registro para inspeção. |
| [4.8](capitulos/4-Resultados/4.8-tempo-de-execucao-e-memoria.md) | E13–E14: [estatísticas](../../experiments/desempenho/resultados/estatisticas.csv), [ambiente](../../experiments/desempenho/resultados/ambiente.json) e [perfil](../../experiments/desempenho/registros/resultado-desempenho-etapa13.md). | [Speedup](../../experiments/desempenho/resultados/figuras/speedup.png), [memória](../../experiments/desempenho/resultados/figuras/memoria.png). |
| [4.9](capitulos/4-Resultados/4.9-custo-computacional-com-refinamento-de-malha.md) | E11–E13: [escalabilidade](../../experiments/desempenho/resultados/escalabilidade.csv) e [tabelas](../../experiments/desempenho/resultados/tabelas_desempenho.md). | [Escalabilidade](../../experiments/desempenho/resultados/figuras/escalabilidade.png). |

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
| [Apêndice A](elementos-complementares/pos-textuais.md) | Algoritmos das seções 2.6 e 3.3 (E1–E2, E8). |
| Apêndice B | [Guia de reprodução](../guia-de-reproducao.md) e ambiente de 3.9 (E14). |
| Apêndice C | Registro principal de cada etapa E1–E14, conforme o índice desta matriz. |
| Anexos | Nenhum: não há material de terceiros reproduzido. |
| [Referências](elementos-complementares/pendencias-bibliograficas-r7.md) | BibTeX conferido em exemplares locais e registros de DOI; pendências registradas. |
