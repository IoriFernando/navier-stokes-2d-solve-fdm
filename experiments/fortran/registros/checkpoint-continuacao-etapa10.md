# Checkpoint de continuação — Etapa 10 (implementação em Fortran)

Arquivo de retomada. Situação em 10/12/2026: **etapa 10 concluída** (10.1–10.15).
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
| 10.13 Taylor–Green | concluída | critérios da etapa 9 atendidos; 20/20 | `test_taylor_green` (23) |
| 10.14 Casos físicos | concluída | 12/12; 5/5 | `test_initial_conditions` (26) |
| 10.15 Auditoria final e regressão completa | concluída | 13 validações aprovadas | CTest 14/14 × 2; regressão 315/315 |

Não há teste falhando, teste ignorado nem pendência aberta. A 10.15 fez a
compilação limpa, o CTest completo nos dois perfis, todas as validações
cruzadas e a regressão Python (315 testes: os 258 da baseline e 57 novos).
A próxima etapa do roteiro é a 11, ainda não iniciada.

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

## 4. Microetapa 10.13 — Taylor–Green (concluída)

Executada conforme o plano. Detalhes em `resultado-taylor-green-10-13.md`.

- `valida_taylor_green.py` (Fortran) substitui `_resolver` só durante a
  execução e restaura a original no `finally`. Também oferece
  `executar_fortran(perfil, ...)`, equivalente a `tg.executar`.
- Tempo: 53,7 s em Release e 135,0 s em Debug para os dois perfis
  completos. Os CSVs dos dois perfis são idênticos byte a byte.
- Comando: `python -m experiments.fortran.validacao.valida_taylor_green
  [perfil]`. Com um só perfil, o JSON é regravado apenas com esse perfil.
  Sem argumento, os dois perfis são executados.
- No Debug, não comparar tabelas com NaN usando `<` ou `>`, porque isso gera
  SIGFPE. Usar `transfer` para `int64` ou `ieee_is_nan`.

## 5. Microetapas 10.14 e 10.15 (concluídas)

- 10.14: `initial_conditions.f90`, `app/run_case.f90`,
  `valida_casos_fisicos.py` e `visualiza_casos_fisicos.py`. Detalhes em
  `resultado-casos-fisicos-10-14.md`.
- 10.15: `audita_integridade.py` e os logs em
  `resultados/auditoria_final/`. Detalhes em
  `resultado-auditoria-final-10-15.md`.
- Ao rodar de novo as validações, os arquivos de resultado já salvos são
  regravados. Eles diferem só em metadados (data, commit, duração). Restaure
  os originais se não houver intenção de atualizá-los.
- Não iniciar a etapa 11 sem pedido do autor.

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
