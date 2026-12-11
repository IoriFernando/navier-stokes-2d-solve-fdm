# Resultado da etapa 14 — Auditoria final e consolidação

Registro das microetapas 14.1 a 14.6. Evidências em
`experiments/consolidacao/resultados/`: `logs/`, `reprodutibilidade.csv`,
`inventario_evidencias.csv` e `inventario_resumo.csv`.

## 14.1 — Ambiente consolidado

[RESULTADO EXPERIMENTAL] Ambiente único das etapas 10–14:

| Item | Valor |
| --- | --- |
| Processador | Intel Xeon E3-1225 v5 a 3,30 GHz, 4 núcleos e 4 threads, L2 de 1 MiB, L3 de 8 MiB |
| Memória | 31,93 GiB |
| Sistema | Windows 11 Pro 10.0.26200 (x86_64), plano de energia "Equilibrado" |
| Python | 3.10.11 (CPython 64 bits, MSVC 1929), em `.venv` |
| Pacotes | numpy 2.2.6, matplotlib 3.10.9 e dependências (lista em `logs/pacotes_venv_e_base.txt`) |
| FFT Python | `numpy.fft` (pocketfft embutido) |
| Fortran | GNU Fortran 13.2.0, MinGW-W64 x86_64 UCRT posix-seh (Strawberry) |
| Build | CMake 3.29.2, Ninja 1.12.0, CTest 3.29.2 |
| Flags Debug | `-std=f2008 -O0 -g -Wall -Wextra -Wimplicit-interface -fcheck=all -fbacktrace -ffpe-trap=invalid,zero,overflow` |
| Flags Release | `-std=f2008 -O3` (fftpack com `-std=f2018 -w`) |
| FFT Fortran | fftpack, fortran-lang, commit 0fffe7c (MIT), em `src/fortran/third_party/fftpack` |
| Bibliotecas dinâmicas | `libgfortran-5.dll` e UCRT |
| Threads | execução serial; nos benchmarks, `OMP/OPENBLAS/MKL_NUM_THREADS=1` |
| Código | commit `b0270f9` mais as alterações não commitadas das etapas 10–14 |

[RESULTADO EXPERIMENTAL] Os registros das etapas 3–4 também usaram Python
3.10.11 e NumPy 2.2.6. A comparação da microetapa 5.7 foi feita em outra
máquina (Xeon E5-2640 v3, Python 3.12.10), conforme a seção 3.9.

## 14.2 — Instalação, compilação e reprodução

[DECISÃO DE IMPLEMENTAÇÃO] Os comandos ficam no
[guia de reprodução](../../../docs/guia-de-reproducao.md):

- instalação com versões fixadas;
- compilação dos dois perfis do zero;
- testes;
- módulo de cada experimento por etapa;
- verificação sem simulação;
- cuidados específicos (lançador do venv, build de profiling, dependência da
  máquina).

O `README.md` remete ao guia.

## 14.3 — Reprodutibilidade

[RESULTADO EXPERIMENTAL] `experiments.consolidacao.verifica_reprodutibilidade`
regenerou, em diretório temporário e só a partir das evidências gravadas, os
resultados consolidados das etapas 12 e 13. A gravação de execuções novas
ficou bloqueada.

- 22 de 22 arquivos idênticos byte a byte: 17 da etapa 12, incluindo
  `convergencia.json` e `tabelas_resultados.md`, e 5 da etapa 13, incluindo
  `desempenho.json` e `tabelas_desempenho.md`;
- a auditoria da etapa 12 voltou a dar 224/224;
- reproduções anteriores, já registradas: na etapa 13, as saídas de tempo
  físico das duas linguagens são idênticas bit a bit às da etapa 11 (50/50); a
  regressão Python (abaixo) inclui as comparações com as evidências das etapas
  9–13.

## 14.4 — Auditoria

[RESULTADO EXPERIMENTAL] Inventário (`inventario_evidencias.csv`):

- 544 arquivos em `experiments/`, cada um com etapa, tipo, tamanho e SHA-256,
  incluídos os logs e o registro desta etapa;
- o resumo por etapa está em `inventario_resumo.csv`;
- nenhum arquivo ficou sem etapa atribuída.

[RESULTADO EXPERIMENTAL] Situação das 14 etapas:

| Etapa | Situação | Evidência principal | Observação |
| --- | --- | --- | --- |
| 1 Thomas | concluída | `experiments/tomas/resultado-validacao.md`; nota 01 | nota sem bloco de checkpoint (formato anterior) |
| 2 Thomas periódico | concluída | `experiments/tomas/resultado-validacao-periodico.md`; nota 02 | idem |
| 3 Malha e operadores | concluída | `experiments/operadores/`; nota 03 | idem |
| 4 Calor | concluída | `experiments/calor/resultado-calor-explicito.md`; nota 04 | idem |
| 5 ADI/Helmholtz | concluída | `experiments/calor/resultado-calor-implicito.md`; nota 05 | idem |
| 6 Poisson | concluída | `experiments/poisson/resultado-validacao-poisson.md`; nota 06 | idem |
| 7 Projeção | concluída | `experiments/projection/resultado-validacao.md`; commit 964e3c6 | sem nota em `docs/monografia/etapas/` |
| 8 Solver NS | concluída | `experiments/solver/registros/resultado-validacao-integracao.md`, `resultado-validacao-taylor-green.md`; commit 3af9082 | sem nota em `docs/monografia/etapas/` |
| 9 Casos físicos | concluída | notas 09 (4); `experiments/solver/registros/resultado-consolidacao-etapa09.md` | checkpoints presentes |
| 10 Fortran | concluída (10.1–10.15) | nota 10; `experiments/fortran/registros/` | 16 checkpoints |
| 11 Refinamento | concluída | nota 11; `experiments/refinamento/` | KH Python até $64^2$ |
| 12 Erro e convergência | concluída | nota 12; `experiments/convergencia/` | KH sem regime assintótico |
| 13 Desempenho | concluída | nota 13; `experiments/desempenho/` | — |
| 14 Ambiente e consolidação | concluída | nota 14; este registro | — |

[INTERPRETAÇÃO] As lacunas são documentais e não afetam a evidência:

- as notas das etapas 1–6 seguem o formato anterior ao checkpoint;
- as etapas 7 e 8 não têm nota própria em `docs/monografia/etapas/`;
- os registros experimentais, os testes e os commits dessas etapas existem e
  continuam passando na regressão.

As lacunas ficam para a fase de redação. Nenhum checkpoint foi criado a
posteriori, para não atribuir datas ou resultados que não foram registrados
na época.

[RESULTADO EXPERIMENTAL] Integridade do código:

- `src/python/` não tem alterações em relação ao commit `b0270f9`;
- em `src/fortran/` há as alterações já registradas nas etapas 10–13:
  - `CMakeLists.txt`;
  - `initial_conditions.f90` e `app/run_case.f90`, novos;
  - cronômetro em `app/run_case.f90` e `app/run_component.f90`;
- a etapa 14 não alterou código-fonte, parâmetros nem tolerâncias.

## 14.5 — Compilação do zero e regressão completa

[RESULTADO EXPERIMENTAL] Executado em 2026-12-10, das 13:18:29 às 13:21:45
(`logs/`):

- `cmake --fresh` e `cmake --build --clean-first` nos perfis Debug e Release:
  140/140 passos cada e nenhum aviso de compilação;
- CTest: Debug 14/14 em 3,71 s; Release 14/14 em 2,14 s;
- regressão Python (`unittest discover -s tests`): 360 testes, `OK`, nenhum
  ignorado, 114,8 s;
- a regressão inclui a equivalência Python × Fortran nos dois perfis e as
  verificações de resultados gravados das etapas 9–13.

## 14.6 — Objetivos e limitações

[INTERPRETAÇÃO] Objetivos específicos (seção 1.5):

| Objetivo | Situação | Evidência |
| --- | --- | --- |
| a) solver Python validado (malha escalonada, projeção, ADI, Poisson) | atendido | etapas 1–8; Taylor–Green com segunda ordem em espaço e tempo (etapa 12) |
| b) casos físicos KH e dipolo | atendido, com limites | etapa 9; $\psi_0=0{,}1$ do dipolo como hipótese; KH Python até $64^2$ |
| c) migração para Fortran e concordância | atendido | etapa 10; diferenças da ordem de $10^{-14}$ relativas (etapas 11–13) |
| d) erro, convergência e estabilidade | atendido para erro e convergência; estabilidade só monitorada | etapas 11–12; a estabilidade foi controlada por CFL, divergência e conservação, sem determinar experimentalmente o limite do solver |
| e) desempenho: tempo, memória e custo com refinamento | atendido | etapa 13 |

[LIMITAÇÃO] Limitações consolidadas:

- ordens contra solução analítica só no Taylor–Green ($Re=10$, $t=1$, um modo);
- KH sem regime assintótico nas malhas admitidas e sem malha acima de $128^2$
  (Fortran) ou de $64^2$ (Python), pelo critério de divergência inicial;
- $\chi$ do dipolo fora das comparações entre malhas; $\psi_0=0{,}1$ como
  hipótese;
- tolerância Python × Fortran calibrada em $64^2$;
- sem extrapolação de Richardson nem GCI;
- limite de estabilidade não determinado;
- desempenho medido em uma máquina Windows, sem fixar a frequência, e para
  estas implementações (alocações por passo, fftpack contra pocketfft);
- notas das etapas 7–8 ausentes e checkpoints das etapas 1–6 no formato
  antigo;
- `requirements.txt` com versões mínimas; as versões exatas estão no guia.

## Encerramento

[DECISÃO DE IMPLEMENTAÇÃO] A fase experimental do TCC está encerrada. Não há
simulações, benchmarks ou alterações de código pendentes. A próxima fase é a
redação da monografia, que não foi iniciada nesta etapa.
