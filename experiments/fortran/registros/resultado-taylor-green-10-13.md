# Microetapa 10.13 — Taylor–Green com o solver Fortran

Registro técnico. Repete a validação de Taylor–Green da etapa 9
(`experiments/solver/validacao/valida_taylor_green.py`) com o solver Fortran
da 10.11. O código Python, seus testes, `experiments/solver/` e o CSV da
etapa 9 não foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Taylor–Green: erros contra a solução analítica, ordens espaciais e temporais, energia, conservação, triagem e evolução, com o solver Fortran |
| Data | 10/12/2026 |
| Versão do código | ramo `monografia`, commit `b0270f9`; arquivos da 10.13 fora de commit |
| Ambiente | o da 10.2 |
| Referência | `experiments/solver/registros/resultado-validacao-taylor-green.csv` (commit `b2ed867`, SHA-256 `f59ca9fa…6ba0`), sem repetir o Python |
| Resultados | [`validacao_taylor_green.json`](../resultados/taylor_green/validacao_taylor_green.json), [`taylor_green_release.csv`](../resultados/taylor_green/taylor_green_release.csv), [`taylor_green_debug.csv`](../resultados/taylor_green/taylor_green_debug.csv) |

## 2. Fundamentação

[FONTE] O esquema integrado segue Danaila et al., *An Introduction to
Scientific Computing*, capítulo 12. O vórtice periódico bidimensional é um
caso analítico complementar, descrito em Fambri e Dumbser, seção 3.4.2, conforme
citado em `experiments/solver/registros/resultado-validacao-taylor-green.md`.
Em $[0,2\pi]^2$, com $a=e^{-2t/Re}$,

$$u=a\sin x\cos y,\quad v=-a\cos x\sin y,\quad
p=\tfrac{a^2}{4}(\cos 2x+\cos 2y),\quad \omega=2a\sin x\sin y,$$

e a energia cinética é $E(t)=\pi^2e^{-4t/Re}$.

[DECISÃO DE IMPLEMENTAÇÃO] Critério de trajetória (seção 6.1 da 10.1): para
Taylor–Green, o Fortran é julgado pelo erro contra a solução analítica e
pelas ordens de convergência, com os mesmos limites do Python. A comparação
linha a linha com o CSV da etapa 9 é registrada sem tolerância nova.

## 3. Implementação

[DECISÃO DE IMPLEMENTAÇÃO] Não houve código Fortran novo de produção. O
solver é o `solve_navier_stokes` da 10.11, chamado pelo `run_component`.

- **Reutilização do script Python:**
  `experiments/fortran/validacao/valida_taylor_green.py` importa o script da
  etapa 9 e substitui, só durante a execução, a função `_resolver`. A versão
  Fortran tem a mesma assinatura e o mesmo retorno. Ela repete a verificação
  da divergência inicial amostrada, integra no Fortran e devolve os estados
  `u`, `v`, `p` e a lista de diagnósticos de `_diagnostics`, com NaN em
  $t=0$ convertido de volta a `None`. A função original é restaurada no
  `finally`.
- **Blocos executados:** `_espacial`, `_temporal` e `_evolucao`, sem
  alteração. Eles aplicam os critérios do Python. `main` não é chamado, de
  modo que o CSV e as figuras da etapa 9 não são sobrescritos.
- **Estados intermediários:** os registros de $t=0;\,2{,}5;\,5;\,7{,}5$ dos
  ensaios C vêm de execuções independentes de 0 a $n$ passos. A tabela de
  diagnósticos de cada execução curta é conferida bit a bit contra o prefixo
  da execução longa.
- **Linhas do CSV:** são geradas por `_linhas` do Python, com as mesmas
  colunas e a mesma ordem de casos de `main`. As linhas são pareadas com a
  referência por (caso, $n$, $Re$, $\Delta t$, passos, iteração).
- **Teste nativo:** `tests/fortran/test_taylor_green.f90` amostra a solução
  analítica em Fortran, nas posições escalonadas da malha, e repete
  `tests/test_taylor_green.py`.

## 4. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug --target test_taylor_green
cmake --build build/release --target test_taylor_green
ctest --test-dir build/debug -R test_taylor_green --output-on-failure
ctest --test-dir build/release -R test_taylor_green --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_taylor_green
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_taylor_green
```

Os blocos `_espacial`, `_temporal` e `_evolucao` terminaram sem
`AssertionError` nos dois perfis. Isso cobre todos os critérios do Python:

- ordens espaciais e temporais das velocidades acima de 1,9;
- fração temporal abaixo de 1 %;
- referência temporal suficiente;
- simetria do modo discreto dentro de $64\varepsilon(n+1)$;
- divergência normalizada até $10^{-12}$;
- momento e pressão média dentro dos limites;
- triagem de $\Delta t=0{,}01$ e CFL até 0,25;
- energia monótona, com erro relativo até $5\times10^{-3}$.

Os 24 388 registros de diagnósticos foram gerados em 53,7 s (Release) e
135,0 s (Debug). Os CSVs dos dois perfis são idênticos byte a byte (SHA-256
`9cdcd718…f82c`).

Ordens com o solver Fortran (iguais nos dois perfis):

| Ensaio | Malha ou passos | Erro $u$ | Ordem $u$ | Ordem $p$ | Ordem $\omega$ |
| --- | --- | --- | --- | --- | --- |
| A (espacial, $Re=10$, $t=1$) | $32^2$ | $1{,}651\times10^{-3}$ | 1,9958 | 1,9908 | 2,0039 |
| | $64^2$ | $4{,}131\times10^{-4}$ | 1,9990 | 1,9981 | 2,0010 |
| | $128^2$ | $1{,}033\times10^{-4}$ | 1,9999 | 2,0011 | 2,0001 |
| B (temporal, $64^2$) | 40 | $2{,}673\times10^{-7}$ | 2,0001 | 0,9923 | — |
| | 80 | $6{,}682\times10^{-8}$ | 2,0003 | 0,9963 | — |
| | 160 | $1{,}669\times10^{-8}$ | 2,0011 | 0,9982 | — |
| | 320 | $4{,}161\times10^{-9}$ | 2,0042 | 0,9991 | — |

Evolução C ($64^2$, $\Delta t=0{,}01$, $t=10$):

| $Re$ | Erro $u$ | Erro $p$ | Erro $\omega$ | Erro relativo máximo da energia | CFL máximo |
| --- | --- | --- | --- | --- | --- |
| 10 | $6{,}832\times10^{-4}$ | $8{,}047\times10^{-5}$ | $1{,}024\times10^{-3}$ | $3{,}217\times10^{-3}$ | 0,2035 |
| 100 | $4{,}131\times10^{-4}$ | $1{,}988\times10^{-3}$ | $1{,}240\times10^{-3}$ | $3{,}212\times10^{-4}$ | 0,2035 |
| 1000 | $4{,}945\times10^{-5}$ | $3{,}555\times10^{-3}$ | $2{,}374\times10^{-3}$ | $3{,}212\times10^{-5}$ | 0,2035 |

Comparação com o CSV da etapa 9 (24 388 linhas pareadas, nenhuma chave
ausente, nenhuma célula vazia de um lado e preenchida do outro):

| Grupo de colunas | Maior diferença absoluta | Maior diferença relativa à escala da coluna |
| --- | --- | --- |
| `tempo`, `energia_analitica`, `h`, `cfl_max`, limites, `div_inicial`, `erro_gradiente` | 0 | 0 (idênticos) |
| `energia_cinetica`, `cfl`, `u_max`, `v_max` | $4{,}4\times10^{-15}$ | $1{,}3\times10^{-15}$ |
| `l2_cont_u`, `l2_cont_v`, `l2_cont_omega` | $8{,}1\times10^{-16}$ | $6{,}3\times10^{-14}$ |
| `l2_cont_p` | $2{,}7\times10^{-14}$ | $7{,}7\times10^{-13}$ |
| ordens espaciais (A) | $1{,}7\times10^{-12}$ | — |
| ordens temporais das velocidades (B) | $9{,}8\times10^{-8}$ | — |
| ordens temporais da pressão (B) | $5{,}6\times10^{-11}$ | — |
| `ordem_mensuravel_*` | iguais | — |
| quantidades de arredondamento (`momento_*`, `pressao_media`, `residuo_poisson`, `divergencia_*`, desvios) | $1{,}8\times10^{-14}$ | até 1,83 |

| Verificação | Resultado |
| --- | --- |
| Compilação de `test_taylor_green`, Debug e Release | 0 avisos |
| `test_taylor_green` (23 verificações) | aprovado nos dois perfis |
| Critérios de `valida_taylor_green.py` com o Fortran | atendidos nos dois perfis |
| `tests.test_fortran_taylor_green` | 20/20, 0 ignorados |

Na primeira compilação Debug, o teste nativo foi interrompido por SIGFPE. A
causa estava no teste: ele comparava com `<` e `>` a tabela de diagnósticos,
que tem NaN em $t=0$. A comparação passou a ser bit a bit, por `transfer`
para `int64`. O solver não foi alterado.

## 5. Interpretação e limitações

[INTERPRETAÇÃO] O Fortran reproduz o comportamento do Python em Taylor–Green:
ordens próximas de 2 no espaço para $u,v,p,\omega$ e no tempo para as
velocidades. A ordem temporal próxima de 1 da pressão bruta também aparece no
CSV da etapa 9. Ela vem da defasagem de meio passo da pressão e não de uma
diferença entre as implementações.

- **Diferenças das ordens temporais:** os erros temporais são diferenças
  entre duas soluções numéricas (B e B_ref). A diferença absoluta entre
  Fortran e Python ($\approx4\times10^{-16}$, da FFT) é dividida por erros de
  até $4\times10^{-9}$. Por isso a ordem difere em até $10^{-7}$. Nas ordens
  espaciais, medidas contra a solução analítica, a diferença fica em
  $10^{-12}$.
- **Grandezas de arredondamento:** as diferenças relativas de ordem 1
  aparecem em grandezas cujo valor de referência já é de arredondamento:
  momento $\sim10^{-15}$, pressão média $\sim10^{-17}$, resíduo e
  divergência. Em valor absoluto, elas ficam abaixo de $1{,}8\times10^{-14}$,
  e os limites absolutos da etapa 9 ($<10^{-10}$) são atendidos.
- **Igualdade Debug e Release:** os dois perfis coincidem byte a byte. As
  opções de Release (`-std=f2008 -O3`, sem *fast-math*) não alteram a aritmética neste
  caso.
- **Custo:** cada estado intermediário dos ensaios C é obtido integrando de
  novo desde $t=0$. Isso evita uma saída nova no `run_component` e custa
  cerca de 2,5 vezes os passos do ensaio. Com o tempo total abaixo de 1 min
  em Release, o custo foi aceito.
- **Espaço em disco:** os dois CSVs têm 9,6 MB cada e são idênticos. O CSV
  Debug só serve como evidência dessa igualdade.
