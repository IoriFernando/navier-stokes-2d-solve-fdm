# Microetapa 10.2 — ambiente Fortran, compilação e precisão numérica

Registro técnico. Nesta microetapa nenhum algoritmo numérico do solver foi
implementado em Fortran: não há Thomas, operadores, ADI, Poisson nem
Navier–Stokes. Os algoritmos Python e os resultados da etapa 9 não foram
alterados, e nenhuma simulação física foi repetida.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Infraestrutura Fortran e equivalência das propriedades de `real(dp)`/`complex(dp)` com NumPy |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867` (etapa 9). Os arquivos da 10.1 e da 10.2 ainda não estão em commit |
| Resultados estruturados | [`validacao_precisao.json`](../resultados/precisao/validacao_precisao.json) |

## 2. Ambiente

[RESULTADO EXPERIMENTAL] Consultado por `Get-CimInstance`, `gfortran --version`,
`cmake --version`, `ninja --version` e `numpy.show_config()`:

| Item | Valor |
| --- | --- |
| Sistema operacional | Microsoft Windows 11 Pro, versão 10.0.26200 (64 bits) |
| Arquitetura | x86_64 (`AMD64`) |
| Processador | Intel Xeon E3-1225 v5 a 3,30 GHz, 4 núcleos e 4 processadores lógicos |
| RAM | 31,93 GiB |
| Terminais | Git Bash (GNU bash 5.2.37, MSYS) e Windows PowerShell 5.1, no VS Code |
| Python / NumPy | 3.10.11 / 2.2.6 (NumPy com OpenBLAS 0.3.29 interno) |
| Compilador Fortran | GNU Fortran 13.2.0 (MinGW-W64 x86_64-ucrt-posix-seh, Brecht Sanders, r8); alvo `x86_64-w64-mingw32` |
| Executável | `C:\Strawberry\c\bin\gfortran.exe` |
| Outros compiladores | `ifx`, `ifort` e `flang` ausentes |
| Compilação | CMake 3.29.2 e Ninja 1.12.0 (`C:\Strawberry\c\bin`); `gmake` presente, mas não usado |
| Bibliotecas Fortran | `libgfortran` e `libquadmath` |
| FFT e álgebra linear | Não há FFTW, BLAS nem LAPACK para o gfortran. O fftpack escolhido na 10.1 ainda não foi obtido |

[DECISÃO DE IMPLEMENTAÇÃO] Nada foi instalado e o `PATH` não foi alterado. O
gfortran já estava disponível pelo Strawberry.

## 3. Revisão de decisões da 10.1

[DECISÃO DE IMPLEMENTAÇÃO] O roteiro da 10.2 modificou três decisões
preliminares da 10.1:

| Tema | 10.1 | 10.2 | Motivo |
| --- | --- | --- | --- |
| Padrão | `-std=f2018` | `-std=f2008` | Instrução da 10.2. Os recursos previstos (`iso_fortran_env`, `ieee_arithmetic`, `error stop` com constante, `newunit`, `storage_size`, componentes `allocatable`) existem no Fortran 2008 |
| *Kinds* | sem módulo; `real64` em cada módulo | módulo `precision_mod` com `dp` | Centraliza a precisão. Continua sendo um único módulo, sem camada adicional |
| Release | `-O2` | `-O3` | Instrução da 10.2. Continua sem `-ffast-math` e sem `-Ofast` |

O módulo se chama `precision_mod`, e não `precision`, porque `precision` é uma
função intrínseca usada no próprio teste. Isso segue a convenção `_mod`
definida na 10.1.

## 4. Estrutura criada

```text
src/fortran/
  CMakeLists.txt        compilação, perfis Debug e Release e registro dos testes no CTest
  precision.f90         módulo precision_mod (dp, int32, int64)
tests/fortran/
  test_precision.f90    autoverificação dos tipos (error stop 1 se falhar)
tests/test_fortran_precision.py              validação cruzada com NumPy (unittest)
experiments/fortran/validacao/valida_precisao.py
experiments/fortran/resultados/precisao/validacao_precisao.json
build/debug/  build/release/                 artefatos (ignorados pelo Git)
```

Os arquivos `.mod` ficam em `build/<perfil>/mod/`; os objetos, a biblioteca
`libns_fortran.a` e os executáveis também ficam em `build/<perfil>/`. O
`.gitignore` já ignorava `build/`, `*.o`, `*.obj`, `*.mod`, `*.smod` e
`*.exe`. Foram acrescentados `*.a` e `*.lib`, e nenhuma regra foi removida.

## 5. Flags

[RESULTADO EXPERIMENTAL] Flags efetivas, lidas do `compile_commands.json` e da
linha de comando registrada pelo Ninja:

- **Debug:** `-std=f2008 -O0 -g -Wall -Wextra -Wimplicit-interface -fcheck=all -fbacktrace -ffpe-trap=invalid,zero,overflow`
- **Release:** `-std=f2008 -O3`

O `CMakeLists.txt` substitui as flags padrão do CMake (`CMAKE_Fortran_FLAGS`
vazio) e rejeita compilador diferente do GNU e perfil diferente de
Debug/Release.

## 6. Comandos

Executados na raiz do repositório:

```text
cmake -S src/fortran -B build/debug -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --build build/debug --clean-first -- -v
ctest --test-dir build/debug --output-on-failure
cmake -S src/fortran -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/release --clean-first -- -v
ctest --test-dir build/release --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_precisao
.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

Antes de cada perfil, `build/debug` e `build/release` foram apagados. Assim,
cada compilação partiu de um diretório limpo.

## 7. Resultados

[RESULTADO EXPERIMENTAL] Compilação e testes Fortran:

| Perfil | Configuração | Compilação | Avisos | CTest | Código de saída | Tempo total* |
| --- | --- | --- | --- | --- | --- | --- |
| Debug | exit 0 | exit 0 | 0 | 1/1 aprovado (0,08 s) | 0 | 8,6 s |
| Release | exit 0 | exit 0 | 0 | 1/1 aprovado (0,09 s) | 0 | 5,6 s |

\* Configuração + compilação + CTest, medidos pelo relógio do shell. Não é
benchmark do solver.

[RESULTADO EXPERIMENTAL] Propagação de erro: um programa mínimo com
`error stop 1`, compilado à parte no diretório temporário, terminou com código
de saída 1. Por padrão, o CTest reprova o teste cujo executável retorna
código diferente de zero. Assim, uma falha em `test_precision` aparece no
`ctest` e no código de saída do comando.

[RESULTADO EXPERIMENTAL] Valores observados (idênticos em Debug e Release):

| Propriedade | Fortran | NumPy | Igual |
| --- | --- | --- | --- |
| `storage_size` de `real(dp)` / `complex(dp)` | 64 / 128 | `itemsize*8` de float64 / complex128: 64 / 128 | sim |
| `storage_size` de `int32` / `int64` | 32 / 64 | `iinfo(...).bits`: 32 / 64 | sim |
| `kind(complex(dp)) == dp` | verdadeiro | — | sim |
| `radix` | 2 | binary64 | sim |
| `digits` | 53 | `nmant + 1` = 53 | sim |
| `precision` (real e complexo) | 15 | `finfo.precision` = 15 | sim |
| `range` | 307 | $\lfloor\min(\log_{10}\max, -\log_{10}\mathrm{tiny})\rfloor$ = 307 | sim |
| `minexponent` / `maxexponent` | −1021 / 1024 | `minexp + 1` / `maxexp` = −1021 / 1024 | sim |
| `epsilon` | 2,22044604925031308e−16 (bits 4372995238176751616) | `finfo.eps` | sim (64 bits) |
| `tiny` | 2,22507385850720138e−308 (bits 4503599627370496) | `smallest_normal` | sim (64 bits) |
| `huge` | 1,79769313486231571e+308 (bits 9218868437227405311) | `finfo.max` | sim (64 bits) |
| `epsilon` da parte real de `complex(dp)` | igual ao de `real(dp)` | `finfo(complex128).eps` | sim (64 bits) |
| menor subnormal $2^{-1074}$ | 4,94065645841246544e−324 (bits 1) | `smallest_subnormal` | sim (64 bits) |
| literal `0.1_dp` | 1,00000000000000006e−1 (bits 4591870180066957722) | `np.float64(0.1)` | sim (64 bits) |
| `huge(int32)` / `huge(int64)` | 2147483647 / 9223372036854775807 | `iinfo.max` | sim |
| suporte IEEE: tipo, infinitos, NaN, subnormais, arredondamento ao mais próximo, `sqrt` | verdadeiro | exigido | sim |
| modo de arredondamento atual | `ieee_nearest` | padrão do NumPy | sim |
| `ieee_is_finite(+inf)` / `ieee_is_nan(NaN)` | falso / verdadeiro | — | sim |
| `ieee_support_standard` | verdadeiro | informativo | — |

[DECISÃO DE IMPLEMENTAÇÃO] Os reais são comparados pelo padrão de 64 bits, não
por tolerância. São constantes do formato binary64 e precisam ser idênticas.
O valor decimal impresso com 17 algarismos é conferido contra o padrão de bits
antes da comparação. As convenções dos expoentes são diferentes: o Fortran usa
mantissa em $[\tfrac12,1)$ e o NumPy em $[1,2)$. Por isso se comparam
`minexponent` com `minexp + 1` e `digits` com `nmant + 1`.

[RESULTADO EXPERIMENTAL] Validação cruzada (`valida_precisao`): 31
propriedades aprovadas em cada perfil, código de saída 0 e `aprovado: true`
no JSON.

[RESULTADO EXPERIMENTAL] Testes Python:

| Conjunto | Aprovados | Reprovados | Ignorados | Tempo |
| --- | --- | --- | --- | --- |
| `tests.test_fortran_precision` | 5 | 0 | 0 | 0,115 s |
| Regressão completa | 253 (248 anteriores + 5 novos) | 0 | 0 | 50,847 s |

Os dois testes de execução Fortran **rodaram de fato** (não foram ignorados),
porque `build/debug` e `build/release` existiam. Os três testes de
interpretação não dependem do compilador. Eles verificam que a ponte rejeita
saída incompleta, valores não finitos, decimal inconsistente com os bits e
propriedade divergente.

## 8. Limitações e pendências

- [INTERPRETAÇÃO] Em uma cópia nova do repositório, sem compilar, os dois
  testes de execução são ignorados. Um teste ignorado não conta como validação
  do Fortran.
- [INTERPRETAÇÃO] A equivalência confirmada é a dos **tipos**. Nenhum
  algoritmo Fortran existe ainda, então nada se afirma sobre a precisão dos
  resultados numéricos.
- Os tempos medidos incluem configuração e compilação, e não servem como
  medida de desempenho.
- O fftpack ainda não foi obtido; isso fica para a microetapa do Poisson.
