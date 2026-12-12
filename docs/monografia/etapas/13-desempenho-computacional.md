# Etapa 13 — Desempenho computacional

[FONTE] Hoefler e Belli, "Scientific Benchmarking of Parallel Computing
Systems: Twelve Ways to Tell the Masses when Reporting Performance Results"
(SC15, 2015), recomendam:

- descrever o ambiente e o que cada tempo inclui;
- repetir as medições e relatar a variabilidade;
- preferir estatísticas não paramétricas, como a mediana, para distribuições
  de tempo assimétricas;
- informar a base de toda razão de desempenho.

Press et al., *Numerical Recipes* (3ª ed., 2007), dão o custo $O(n)$ da
solução tridiagonal (seção 2.4) e o custo $O(N\log N)$ da FFT (capítulo 12).
A [seção 2.9](../capitulos/2-fundamentação/2.9-desempenho-computacional-em-python-e-fortran.md)
resume essa base.

[DERIVAÇÃO] Com $N_c=N^2$ células, cada passo faz operações locais
$O(N_c)$, varreduras de Thomas periódico $O(N_c)$ e duas FFT2 $O(N_c\log
N_c)$. Logo, $T_{\mathrm{passo}}\approx c_0+c_1N_c+c_2N_c\log N_c$, em que
$c_0$ é o custo fixo por passo (chamadas e despacho). O expoente local

$$
\alpha=\frac{\ln(T_2/T_1)}{\ln(N_{c,2}/N_{c,1})}
$$

fica abaixo de 1 quando $c_0$ domina, perto de 1 no regime linear e acima de
1 com o termo logarítmico ou com a saída dos dados da cache. Definições:

- speedup $S=T_{\mathrm{py}}/T_{\mathrm{f}}$;
- redução percentual $1-1/S$;
- vazão $N_c\,n_{\mathrm{passos}}/T_{\mathrm{solver}}$.

## Microetapas

| Microetapa | Conteúdo | Evidência |
| --- | --- | --- |
| 13.1 — Auditoria | infraestrutura das etapas 10–12; tempos da etapa 11 preliminares; Fortran sem medida interna | [Registro, 13.1](../../../experiments/desempenho/registros/resultado-desempenho-etapa13.md) |
| 13.2 — Protocolo | 3 casos, 12 configurações, 2 cenários; 3 aquecimentos + 10 repetições; serial; ambiente | `comum/protocolo.py`; `resultados/ambiente.json` |
| 13.3 — Automação | processo Python medido, medição externa, orquestrador retomável; cronômetro nos drivers Fortran | `execucao/`, `comum/medicao.py`, `benchmarks/` |
| 13.4 — Tempo | 650 execuções (150 aquecimentos, 500 medições), tempo total e do solver | `medicoes_brutas.csv`; `estatisticas.csv` |
| 13.5 — Memória | pico residente e privado, externo; base de cada linguagem | `estatisticas.csv`; `figuras/memoria.png` |
| 13.6 — Speedup e escala | speedup por mediana e por pares; expoentes de escala | `comparacao.csv`; `escalabilidade.csv` |
| 13.7 — Gargalos | cProfile, gprof (build separado), falhas de página | `resultados/perfil/` |
| 13.8 — Consolidação | equivalência, JSON, tabelas, 7 figuras, monografia | `equivalencia.csv`; `tabelas_desempenho.md`; esta nota |

## Decisões

[DECISÃO DE IMPLEMENTAÇÃO] Decisões da etapa:

- configurações numéricas lidas da etapa 11: mesma malha, condição inicial,
  $\delta t$, passos e diagnósticos nas duas linguagens;
- KH em 16–64, porque o critério de divergência inicial não foi alterado;
- cenário de tempo físico (integração completa) e de passos fixos (100 passos
  com o mesmo $\delta t$);
- cada execução é um processo novo, e a linguagem que abre cada par alterna;
- a mediana é a estatística principal, e todas as medições, inclusive os
  aquecimentos, ficam preservadas;
- fronteira do solver: preparação, laço temporal e diagnósticos por passo,
  sem condição inicial e sem escrita. Cronômetro `system_clock` nos drivers
  `run_case` e `run_component` e `perf_counter` no Python;
- tempo total, CPU e pico de memória medidos de fora do processo, pela API do
  Windows, depois do término;
- o interpretador base é medido diretamente, porque o `python.exe` do venv é
  um lançador. Os pacotes são os mesmos do venv;
- profiling e falhas de página medidos depois da campanha, em execuções
  separadas. O gprof usa um build próprio (`build/perfil`, `-O3 -pg`, sem
  ASLR);
- nenhuma otimização, FFTW, OpenMP ou `-ffast-math`; núcleo numérico,
  parâmetros e tolerâncias inalterados.

## Resultados principais

[RESULTADO EXPERIMENTAL] Tempo do solver no cenário de tempo físico
(medianas):

| Caso | N | Speedup | Python (s) | Fortran (s) |
| --- | --- | --- | --- | --- |
| Taylor–Green | 16 | 29,4 | — | — |
| Taylor–Green | 32 | 11,0 | — | — |
| Taylor–Green | 64 | 2,25 | — | — |
| Taylor–Green | 128 | 1,70 | — | — |
| Taylor–Green | 256 | 1,34 | 10,6 | 7,9 |
| KH | 16 | 30,0 | — | — |
| KH | 32 | 11,3 | — | — |
| KH | 64 | 3,97 | — | — |
| Dipolo | 32 | 10,9 | — | — |
| Dipolo | 64 | 4,27 | — | — |
| Dipolo | 128 | 2,10 | — | — |
| Dipolo | 256 | 1,43 | 72,6 | 50,8 |

O cenário de 100 passos dá valores semelhantes: de 33,5 a 1,34.

[RESULTADO EXPERIMENTAL] Custo fixo do processo: 0,370 s e 26,4 MiB no
Python; 0,028 s e 6,2 MiB no Fortran.

[RESULTADO EXPERIMENTAL] Pico de memória residente:

| Caso | Python | Fortran | Redução |
| --- | --- | --- | --- |
| Dipolo $256^2$ | 68,2 MiB | 34,8 MiB | 49 % |
| TG $256^2$ | 40,7 MiB | 21,4 MiB | 47 % |

Nas malhas pequenas a redução é de 71–77 %, dominada pela base do
interpretador.

[RESULTADO EXPERIMENTAL] Escalabilidade (tempo por passo $\propto
N_c^\alpha$):

| Linguagem | $\alpha$ global | $\alpha$ locais |
| --- | --- | --- |
| Python | 0,31–0,63 | crescem até 0,71–0,88 em $128^2\to256^2$ |
| Fortran | 1,04–1,12 | — |

[RESULTADO EXPERIMENTAL] Gargalos:

- Python: ADI 24–40 % do solver, projeção 17–29 % (Poisson FFT 8–18 %) e
  funções auxiliares do NumPy 13–23 %.
- Fortran: 58–74 % do tempo fora do executável, no UCRT e no núcleo do
  sistema.
- Falhas de página a partir de $64^2$, nas duas linguagens: cerca de 6000–8200
  por passo em $256^2$, com 6,5–9,5 ms de CPU de núcleo por passo.

[RESULTADO EXPERIMENTAL] Equivalência das 24 configurações medidas:

- diferença Python × Fortran $\le3{,}6\times10^{-14}$ relativa;
- no tempo físico, saídas idênticas bit a bit às da etapa 11 nas duas
  linguagens.

[INTERPRETAÇÃO] O Fortran é 10–34 vezes mais rápido quando o custo fixo por
chamada do Python domina ($16^2$–$32^2$). A vantagem cai para 1,3–1,4 vez em
$256^2$, onde as operações vetorizadas do NumPy amortizam o interpretador e as
duas implementações passam a ser limitadas pela gestão de memória: alocação
de temporários, cópias e falhas de página. O resultado descreve estas
implementações (alocações por passo, cópias de tipos derivados, fftpack
contra pocketfft), não um limite das linguagens.

## Limitações

[LIMITAÇÃO] Limites desta etapa:

- uma máquina com Windows e plano "Equilibrado", sem fixação de frequência;
- deriva de tempo nas repetições do TG $256^2$ (um par com razão 0,98) e uma
  repetição discrepante no KH $16^2$ Fortran, preservadas;
- gprof sem amostras nas DLLs e com atribuição por símbolo global;
- resolução de 15,6 ms no tempo de CPU;
- memória incremental do TG Python negativa (a base importa mais módulos);
- KH só até $64^2$; as limitações das etapas 9–12 permanecem.

## Checkpoint da etapa 13

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA (13.1–13.8).
- **IMPLEMENTADO:**
  - `experiments/desempenho/` (protocolo, medição, processo Python medido,
    orquestrador, análise, figuras, profiling);
  - cronômetro nos drivers `run_case.f90` e `run_component.f90`;
  - `tests/test_desempenho.py`.
- **VALIDADO:**
  - 18/18 testes novos;
  - 650/650 execuções concluídas;
  - equivalência numérica das 24 configurações;
  - identidade bit a bit com a etapa 11 no tempo físico;
  - núcleo numérico sem alteração.
- **EVIDÊNCIAS:**
  `experiments/desempenho/registros/resultado-desempenho-etapa13.md`;
  `experiments/desempenho/resultados/` (CSV, JSON, tabelas, 7 figuras e
  perfis).
- **METODOLOGIA:** 2.9, 3.8 e 3.9; resultados em 4.7, 4.8 e 4.9.
- **DECISÕES:** fronteira de solver comum; medição externa após o término;
  interpretador base com os pacotes do venv; mediana e pares alternados;
  profiling separado.
- **PENDÊNCIAS:**
  - reduzir alocações e cópias por passo no Fortran seria otimização, fora do
    escopo desta etapa;
  - medições com frequência fixa ou em outra máquina não foram feitas.
- **PRÓXIMO PASSO:** Etapa 14 (não iniciada).
