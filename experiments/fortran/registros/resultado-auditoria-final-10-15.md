# Microetapa 10.15 — Auditoria final e regressão completa da etapa 10

Registro técnico. Audita as microetapas 10.1–10.14. Recompila os dois perfis
do zero, executa todos os testes nativos, todas as validações cruzadas e a
regressão Python completa, e confere a integridade da referência Python e
das evidências anteriores. Nenhum código Python, teste existente ou resultado
anterior foi alterado.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Auditoria final da implementação Fortran (etapa 10) |
| Data | 10/12/2026 |
| Versão do código | ramo `monografia`, HEAD `b0270f9`; 10.13–10.15 fora de commit |
| Baseline Python | commit `b2ed867` e SHA-256 dos 15 módulos registrados na 10.1 |
| Ambiente | o da 10.2: Windows 11 Pro 10.0.26200, gfortran 13.2.0, CMake 3.29.2, Ninja 1.12.0, Python 3.10.11, NumPy 2.2.6 |
| Resultados | [`auditoria_final/`](../resultados/auditoria_final/): `resumo_auditoria.json`, `integridade.json`, `contagem_testes_python.json` e `logs/` |

## 2. Integridade da referência e das evidências

[RESULTADO EXPERIMENTAL] `experiments/fortran/validacao/audita_integridade.py`
(só leitura):

| Verificação | Resultado |
| --- | --- |
| 15 módulos de `src/python/` | SHA-256 iguais à tabela da 10.1 e ao conteúdo em `b2ed867`, com fins de linha normalizados por causa de `core.autocrlf=true` |
| 29 arquivos de teste Python existentes em `b2ed867` | inalterados; 13 arquivos novos, todos `test_fortran_*` |
| `git diff b2ed867 -- src/python experiments/solver` | vazio |
| Evidências da etapa 9 (`inventario_evidencias.csv`, 100 arquivos) | 99 idênticos em bytes e SHA-256; nenhum ausente |
| Divergência explicada | `experiments/solver/resultados/README.md` (3115 × 3101 bytes). A nota de 09/12/2026 sobre o zip apagado (linha 35) foi escrita na 10.1, depois do inventário, e já está no commit `b2ed867`. É uma divergência documental, não de resultado numérico. O inventário da etapa 9 não foi regravado |
| Registros 10.1–10.14 | presentes |
| Evidências da etapa 10 em commit (`888cd4d`) | nenhuma modificada. Só `CMakeLists.txt` (novos alvos) e o checkpoint de retomada mudaram, nas microetapas 10.13–10.14 |

## 3. Compilação limpa e testes nativos

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake -S src/fortran -B build/debug -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake -S src/fortran -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/debug --clean-first ; cmake --build build/release --clean-first
ctest --test-dir build/debug --output-on-failure ; ctest --test-dir build/release --output-on-failure
```

Os dois perfis recompilaram 51 objetos Fortran (140/140 passos do Ninja),
com 0 avisos e 0 erros. O CTest aprovou 14/14 em Debug e 14/14 em Release,
sem reprovações:

| Programa | Verificações | Microetapa |
| --- | --- | --- |
| `test_precision` | 31 propriedades | 10.2 |
| `test_thomas` / `test_cyclic_thomas` | 32 / 31 | 10.3 |
| `test_grid` | 30 | 10.4 |
| `test_operators` | 25 | 10.5 |
| `test_heat_explicit` | 14 | 10.6 |
| `test_adi` | 34 | 10.7 |
| `test_poisson_fft` | 23 | 10.8 |
| `test_projection` | 26 | 10.9 |
| `test_predictor` | 17 | 10.10 |
| `test_navier_stokes` | 32 | 10.11 |
| `test_passive_scalar` | 47 | 10.12 |
| `test_taylor_green` | 23 | 10.13 |
| `test_initial_conditions` | 26 | 10.14 |

## 4. Validações cruzadas Python × Fortran

[RESULTADO EXPERIMENTAL] Todas foram executadas de novo com os binários da
compilação limpa, nos dois perfis:

| Script | Resultado | Natureza da equivalência |
| --- | --- | --- |
| `valida_precisao` | 31/31 | bit a bit |
| `valida_thomas` | 32 casos aprovados; 54 soluções idênticas | bit a bit ou $64\max(\varepsilon,s_{ulp})$ |
| `valida_grid` | 36/36 | bit a bit |
| `valida_operadores` | 124/124 (120 bit a bit) | bit a bit |
| `valida_calor_explicito` | 34/34 | bit a bit |
| `valida_adi` | 34/34 | bit a bit |
| `valida_poisson` | 84/84 | tolerância (FFT) |
| `valida_projecao` | 34/34 | RHS bit a bit; campos por tolerância |
| `valida_preditor` | 24/24 (22 bit a bit) | bit a bit |
| `valida_navier_stokes` | 16/16 (2 bit a bit) | tolerância $64NG\varepsilon$ |
| `valida_passive_scalar` | 46/46 (40 bit a bit) | bit a bit com as mesmas velocidades |
| `valida_taylor_green` | critérios da etapa 9 atendidos | solução analítica e ordens |
| `valida_casos_fisicos` | 12/12 | tolerância $64NG\varepsilon$ |

Os casos inválidos de cada validação não produzem saída e não contam como
bit a bit.

- **Reutilização de evidência:** a calibração das trajetórias
  (`calibra_tolerancias_trajetoria.py`, 12 simulações Python perturbadas da
  10.1) não foi repetida. O código Python, as entradas e os critérios não
  mudaram, como mostra a seção 2.
- **Evidências regeneradas:** as validações regravam seus arquivos de
  resultado. As versões regeneradas diferem das salvas só em metadados: data,
  commit, duração e a ordem de duas colunas vazias no cabeçalho do CSV do
  Thomas. Nesse CSV, o conteúdo é igual coluna a coluna (64 linhas). Os
  arquivos originais foram restaurados, para não sobrescrever resultados
  anteriores. As diferenças estão em `logs/diferencas_evidencias_regeneradas.diff`.
  Os resultados de `casos_fisicos/`, inclusive as figuras, foram regenerados
  idênticos byte a byte.

## 5. Regressão Python completa

[RESULTADO EXPERIMENTAL]
`.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v`:
**`Ran 315 tests in 83.434s — OK`**, com 315 aprovados, 0 reprovados, 0 erros
e 0 ignorados.

| Conjunto | Testes |
| --- | --- |
| Arquivos existentes em `b2ed867` (29 módulos) | 248 |
| `test_fortran_precision` + `test_fortran_thomas` (10.2–10.3) | 10 |
| **Baseline completa anterior** | **258, preservada** |
| Novos de 10.4–10.14: grid 4, operators 4, heat_explicit 3, adi 3, poisson 3, projection 4, predictor 3, navier_stokes 4, passive_scalar 4, taylor_green 20, casos_fisicos 5 | 57 |
| Total | 315 |

Os testes Fortran do Python exigem os executáveis. Como os builds existiam,
nenhum foi ignorado.

## 6. Auditoria documental

[DECISÃO DE IMPLEMENTAÇÃO] Correções feitas na nota da etapa 10
(`docs/monografia/etapas/10-implementacao-fortran.md`):

- **Padrão:** as referências ao Fortran 2018 passaram a indicar o
  Fortran 2008 (`-std=f2008`), adotado desde a 10.2. Só o fftpack de
  terceiros é compilado com `-std=f2018 -w`, porque seu módulo `fftpack_kind`
  usa `implicit none(type, external)`. O código do projeto não usa recursos
  posteriores ao Fortran 2008. No registro histórico da 10.1, as menções a
  `-std=f2018` receberam uma nota de revisão.
- **FFTPACK:** a versão usada é o commit `0fffe7c` do fftpack da
  fortran-lang, com licença MIT (registro da 10.8), e não a tag `v4.0.0`,
  que é de domínio público. A seção de pendências da 10.1 foi corrigida.
- **Poisson híbrido:** `poisson.py` (FFT em $x$ e Thomas cíclico em $y$) não
  foi migrado. A 10.1 o deixou condicional. `prepare_navier_stokes`, a
  projeção do solver e as condições iniciais usam apenas `poisson_fft`. O
  Poisson híbrido só seria usado se a projeção Python recebesse
  explicitamente um `PreparedPoisson`, e nenhum código do repositório faz
  isso. Ele aparece apenas nos próprios testes (`tests/test_poisson.py`).
  Não integra o solver principal nem os casos validados.
- **Pendências resolvidas:**
  - obtenção do fftpack (10.8);
  - ensaios de 1 ulp dos solvers lineares (10.3, 10.7 e 10.8);
  - commits das microetapas 10.1–10.12 (`888cd4d`).

[INTERPRETAÇÃO] Bit a bit × tolerância. Sem FFT, os componentes repetem as
operações do NumPy na mesma ordem e são idênticos bit a bit:

- Thomas, malha, operadores, calor explícito, ADI e calor implícito. A
  exceção é o caso complexo do Thomas periódico, que difere em 1 ulp porque
  o NumPy faz a divisão complexa pelo recíproco (10.3);
- convecção, AB2 e preditor;
- escalar passivo e `measure`;
- somas *pairwise*.

Onde a FFT entra (Poisson, projeção, solver, Taylor–Green e casos físicos),
o fftpack e o pocketfft arredondam de modo diferente, e a equivalência é por
tolerância. Os critérios são os da 10.1:

- $64\varepsilon S$ ou $64\max(\varepsilon,s_{ulp})$ por operação;
- $64NG\varepsilon$ por trajetória;
- solução analítica e ordens para Taylor–Green.

Nos seis casos físicos, as diferenças observadas ($\le1{,}6\times10^{-14}$)
ficaram quatro a cinco ordens abaixo dos limites.

## 7. Relação com a metodologia

- **3.5 — Correspondência de módulos e interfaces:** os 15 módulos Python
  têm correspondente Fortran, exceto `poisson.py`, cuja ausência foi
  justificada acima. Também foram traduzidos os diagnósticos `measure` e o
  laço dos casos (`run_case`). Indexação, armazenamento, tratamento de erros
  por `stat` e intercâmbio por *stream* e `namelist` estão nas seções 3 dos
  registros 10.3–10.14.
- **3.6 — Critérios de equivalência:** todos os critérios foram aplicados
  e aprovados (seção 4).
- **3.8 — Validação dos casos físicos e trajetórias:** seis configurações
  dentro de $64NG\varepsilon$. Taylor–Green atende aos critérios da etapa 9.
  A divergência, a deriva das médias e a deriva de massa ficaram abaixo de
  $10^{-10}$, e o CFL abaixo do alvo.
- **3.9 — Ambiente e reprodutibilidade:** compilação limpa sem avisos nos
  perfis Debug e Release, que dão resultados idênticos byte a byte em
  Taylor–Green e nos casos físicos. As versões das ferramentas estão no
  item 1.

## 8. Limitações

- **Plataforma:** a igualdade Debug × Release e a igualdade bit a bit com o
  NumPy foram observadas neste ambiente. Elas dependem da `libm` e do
  compilador.
- **Desempenho:** não foi medido. Os tempos registrados incluem processos e
  E/S. A etapa 11 cuida disso.
- **Parâmetros temporais herdados:** nos casos físicos, $\Delta t$ e o número
  de passos vêm da etapa 9. A escolha de $\Delta t$ pelo CFL inicial não foi
  executada em Fortran.
- **Reprodução física:** não foi reavaliada. Valem as conclusões da etapa 9,
  inclusive a hipótese $\psi_0=\pm0{,}1$ dos dipolos.
- **Logs:** os logs de compilação contêm caminhos absolutos da máquina
  local.
