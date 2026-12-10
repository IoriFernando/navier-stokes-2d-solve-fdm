# Checkpoint de continuação — Etapa 10 (implementação em Fortran)

Arquivo de retomada. Situação em 09/12/2026, após concluir a microetapa 10.12.
Não é um registro experimental. Os resultados estão nos registros
`resultado-*-10-*.md` desta pasta e na nota
`docs/monografia/etapas/10-implementacao-fortran.md`.

## 1. Situação

| Microetapa | Status | Validação cruzada | Teste nativo (Debug e Release) |
| --- | --- | --- | --- |
| 10.1 Auditoria e planejamento | concluída | — | — |
| 10.2 Ambiente e precisão | concluída | ver registro | `test_precision` |
| 10.3 Thomas | concluída | ver registro | `test_thomas`, `test_cyclic_thomas` |
| 10.4 Malha | concluída | 36/36 | `test_grid` (30) |
| 10.5 Operadores | concluída | 124/124 | `test_operators` (25) |
| 10.6 Calor explícito | concluída | 34/34 | `test_heat_explicit` (14) |
| 10.7 ADI/Helmholtz | concluída | 34/34 | `test_adi` (34) |
| 10.8 Poisson/FFT | concluída | 84/84 | `test_poisson_fft` (23) |
| 10.9 Projeção | concluída | 34/34 | `test_projection` (26) |
| 10.10 Convecção, AB2, preditor | concluída | 24/24 | `test_predictor` (17) |
| 10.11 Solver completo | concluída | 16/16 | `test_navier_stokes` (32) |
| 10.12 Escalar passivo e `measure` | concluída | 46/46 | `test_passive_scalar` (47) |
| 10.13 Taylor–Green | **pendente (próxima)** | — | — |
| 10.14 Casos físicos | pendente | — | — |
| 10.15 Auditoria final e regressão completa | pendente | — | — |

Não há teste falhando nem pendência aberta nas microetapas concluídas. A
regressão completa (258 testes Python, todos os testes nativos e todas as
validações cruzadas, com builds limpos) fica para a 10.15.

## 2. Como retomar

```text
cmake -S src/fortran -B build/debug   -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake -S src/fortran -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R <teste> --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.<script>
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_<componente>
```

Ciclo por microetapa: inspecionar, implementar, integrar ao CMake, escrever o
teste nativo, escrever a validação cruzada Python × Fortran, compilar Debug e
Release, rodar só os testes do componente e documentar. A documentação inclui
o registro, a evidência em `experiments/fortran/resultados/` e a linha da
tabela, a seção e o checkpoint na nota da etapa 10. Na 10.12, a linha e a
seção foram acrescentadas por um script auxiliar temporário. Ele separa a
linha da tabela da seção com `\n===\n` e insere a linha após a última linha
`| 10.` da tabela. Antes da 10.15, não executar regressões completas nem
repetir as simulações Python da etapa 9.

## 3. Convenções já fixadas

- Campos `(nx, ny)` com x na dimensão 1. O índice `[i, j]` do Python
  corresponde a `(i+1, j+1)` no Fortran.
- `ip_x`, `im_x`, `ip_y` e `im_y` substituem `np.roll`. Laços com `j`
  externo e `i` interno.
- Somas e médias: `numpy_sum` e `numpy_mean` (`reductions_mod`), *pairwise*
  como no NumPy, bit a bit.
- Erros por `stat` inteiro (`*_OK = 0`). Os blocos `np.errstate(raise)`
  correspondem a `begin_raise_region` e `end_raise_region`, públicas em
  `navier_stokes_mod`.
- `None` do Python: NaN silencioso nos diagnósticos e `has_history` ou
  `has_previous` falsos nos históricos.
- No Debug, NaN e infinito são criados com `ieee_value` e nunca com
  aritmética, que interromperia o programa.
- Igualdade de reais sem `-Wcompare-reals`: `.not. any(a < b .or. a > b)`.
- Fora da FFT, tudo é idêntico bit a bit ao Python. A FFT (fftpack, commit
  0fffe7c, MIT) difere da pocketfft em até $2{,}15\times10^{-15}$ relativo.
- Critérios da 10.1 (seção 6):
  - critério 1: $64\varepsilon S$;
  - critério 4: $64NG\varepsilon$, com $G$ medido pela perturbação de
    $u_0, v_0$ (sementes 20261209 e 20261210);
  - critério 5: CFL dentro de $64\varepsilon$;
  - critérios absolutos da etapa 9: divergência, deriva das médias e deriva
    de massa de $\chi$ abaixo de $10^{-10}$.
- Limites de trajetória calibrados na 10.1:

  | Configuração | Limite |
  | --- | --- |
  | caso1 | $2{,}77\times10^{-10}$ |
  | caso2 | $6{,}37\times10^{-10}$ |
  | caso3_001 | $8{,}46\times10^{-12}$ |
  | caso3_01 | $9{,}68\times10^{-11}$ |
  | caso4_001 | $1{,}15\times10^{-11}$ |
  | caso4_01 | $8{,}11\times10^{-11}$ |

- `run_component` (`src/fortran/app/run_component.f90`) lê o namelist
  `&componente` e entradas float64 em ordem Fortran. Ramos de interesse:
  `solve_navier_stokes`, `advance_scalar`, `scalar_diagnostics`, `measure`
  e `convective_flux`. A ponte Python é `experiments/fortran/comum/ponte.py`.

## 4. Plano da microetapa 10.13 — Taylor–Green (ainda não iniciada)

Decisão já tomada na 10.1 (seção 6.1): para Taylor–Green, o critério de
trajetória é o erro contra a solução analítica e as ordens de convergência,
como no Python.

Plano previsto:

1. **Script `experiments/fortran/validacao/valida_taylor_green.py`.**
   Reutiliza `experiments/solver/validacao/valida_taylor_green.py` sem
   alterá-lo.
   - Substitui temporariamente, e restaura ao final, apenas `_resolver`.
     A versão Fortran chama `run_component` (`solve_navier_stokes`) com as
     mesmas condições iniciais, amostradas pela `solucao_analitica` do Python.
   - A versão Fortran devolve `estados` (`u`, `v`, `p`) e `dados` (dicts
     de `_diagnostics`, com NaN → `None` em $t=0$).
   - Os estados intermediários (`registros`) são obtidos em execuções
     independentes de 0 a $n$ passos. A trajetória é determinística.
   - Depois executa `_espacial()`, `_temporal()` e `_evolucao()`, que já
     aplicam os critérios do Python: ordens ≥ 1,9, energia, divergência,
     momento, CFL ≤ 0,25 e triagem.
   - **Não** chama `main`, para não sobrescrever o CSV e as figuras da
     etapa 9.
2. **Comparação com o CSV salvo.** A referência é
   `experiments/solver/registros/resultado-validacao-taylor-green.csv`
   (24 388 linhas, commit `b2ed867`), sem repetir o Python.
   - As linhas Fortran são geradas com `_linhas(caso)` e gravadas em
     `experiments/fortran/resultados/taylor_green/`.
   - Comparam-se por (caso, n, re, dt, passos, iteracao) os diagnósticos,
     os erros L2 contínuos e as ordens.
   - As diferenças são reportadas, sem tolerância nova arbitrada.
3. **`tests/test_fortran_taylor_green.py`.**
   - Caso reduzido: $32^2$, $Re=10$, $\Delta t=0{,}01$, 50 passos.
   - Repete os critérios de `tests/test_taylor_green.py`, exceto a igualdade
     exata dos diagnósticos com o Python, que a FFT impede.
   - Não importar a classe `TestTaylorGreen` no módulo, para não duplicar
     testes na descoberta.
4. **Custo.** O maior caso é $64^2$ com 10 240 passos. Medir o tempo antes,
   em Release e Debug. A medição foi interrompida pelo usuário, sem saída e
   sem arquivos gravados.

## 5. Microetapas seguintes

- **10.14 — casos físicos.**
  - `initial_conditions.f90`: `kelvin_helmholtz`, `kelvin_helmholtz_scalar`,
    `vortex_dipole`, `vortex_dipole_scalar` e `project_initial_velocity`.
  - Programa `app/run_case.f90`, com o laço de `simulate_case`:
    `solve_navier_stokes(..., 0)`, depois `advance_step`, `advance_scalar`,
    `measure`, `scalar_diagnostics` e `chi_mass_drift`.
  - Usar o $\Delta t$, o número de passos e os instantes dos
    `configuracao*.json` da etapa 9:

    | Configuração | $\Delta t$ | Passos |
    | --- | --- | --- |
    | caso1 | 0,0025 | 420 |
    | caso2 | 0,0014705882352941176 | 595 |
    | caso3_001 | 0,051344999999999995 | 40 |
    | caso3_01, caso4_01 | 0,005134499999999999 | 400 |

  - Comparar com `campos*.npz` nos quatro instantes, com os limites da
    seção 3.
  - As posições dos núcleos ficam no pós-processamento Python.
  - $\psi_0=\pm0{,}1$ é hipótese experimental. Os campos digitais do livro não
    estão disponíveis.
- **10.15 — auditoria final.**
  - Builds limpos Debug e Release.
  - Todos os testes nativos e todas as validações cruzadas.
  - Regressão Python completa, confirmando os 258 testes de base. Os novos
    testes `test_fortran_*` são somados a eles.
  - Relatório consolidado de 10.1 a 10.15.
- Não iniciar as etapas 11 a 14.

## 6. Restrições em vigor

- Não modificar o núcleo numérico Python nem os testes existentes.
- Não sobrescrever resultados experimentais anteriores nem alterar
  parâmetros para forçar a aprovação.
- Não alterar nem incluir `.vscode/settings.json`.
- Não restaurar `src/fortran/.gitkeep`. A remoção continua fora de commit.
- Preservar as alterações preexistentes do usuário, que ficaram fora do
  commit deste checkpoint:
  - os arquivos LaTeX da monografia;
  - `referencias.bib`;
  - os PDFs em `docs/referencias/`.
- Commits só a pedido do usuário. Nenhuma operação destrutiva no Git.
