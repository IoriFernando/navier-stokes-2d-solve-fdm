# Guia de reprodução dos experimentos

Comandos para instalar, compilar, testar e reproduzir os experimentos das
etapas 1–14. Todos são executados na raiz do repositório, em PowerShell. O
ambiente em que as evidências foram produzidas está na
[seção 3.9](monografia/capitulos/3-metodologia/3.9-ambiente-computacional-dos-testes.md)
e na [nota da etapa 14](monografia/etapas/14-ambiente-computacional.md).

## 1. Requisitos

| Componente | Versão usada | Observação |
| --- | --- | --- |
| Windows | 11 Pro 10.0.26200, x86_64 | a medição de memória da etapa 13 usa a API do Windows |
| Python | 3.10.11 (CPython, MSVC, 64 bits) | — |
| Pacotes | numpy 2.2.6, matplotlib 3.10.9, contourpy 1.3.2, cycler 0.12.1, fonttools 4.65.0, kiwisolver 1.5.1, packaging 26.4, pillow 12.3.0, pyparsing 3.3.3, python-dateutil 3.0.0, six 1.17.0, tzdata 2026.6 | `requirements.txt` declara só `numpy>=1.24` e `matplotlib>=3.7` |
| Fortran | GNU Fortran 13.2.0, MinGW-W64 UCRT (Strawberry Perl, `C:\Strawberry\c\bin`) | o `CMakeLists.txt` exige o GNU Fortran |
| Build | CMake 3.29.2, Ninja 1.12.0, CTest 3.29.2 | — |
| FFT do Fortran | fftpack (fortran-lang, commit 0fffe7c), em `src/fortran/third_party/fftpack` | já incluído no repositório |

## 2. Instalação

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Para fixar as versões usadas nas evidências:
.\.venv\Scripts\python.exe -m pip install numpy==2.2.6 matplotlib==3.10.9
```

## 3. Compilação Fortran

```powershell
cmake --fresh -S src/fortran -B build/debug   -G Ninja -DCMAKE_BUILD_TYPE=Debug
cmake --fresh -S src/fortran -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/debug   --clean-first
cmake --build build/release --clean-first
```

Flags dos perfis:

- Debug: `-std=f2008 -O0 -g -Wall -Wextra -Wimplicit-interface -fcheck=all -fbacktrace -ffpe-trap=invalid,zero,overflow`;
- Release: `-std=f2008 -O3`;
- fftpack: `-std=f2018 -w`, além das flags do perfil;
- sem `-ffast-math`, OpenMP ou FFTW.

## 4. Testes

```powershell
ctest --test-dir build/debug   --output-on-failure
ctest --test-dir build/release --output-on-failure
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests
```

Os testes Python de equivalência com o Fortran usam os executáveis de
`build/debug` e `build/release`. Compile os dois perfis antes de rodá-los.

## 5. Experimentos por etapa

Os comandos usam a forma `.\.venv\Scripts\python.exe -B -X utf8 -m <módulo>`.

| Etapa | Módulos | Registro |
| --- | --- | --- |
| 1–2 Thomas | `experiments.tomas.valida_thomas`, `valida_thomas_periodico`, `valida_thomas_periodico_preparado` | `experiments/tomas/` |
| 3 Operadores | `experiments.operadores.valida_operadores_escalares`, `valida_operadores_escalonados`, `valida_conveccao`, `valida_ab2`, `valida_preditor` | `experiments/operadores/` |
| 4–5 Calor e ADI | `experiments.calor.valida_calor_explicit`, `valida_calor_implicit`, `refina_calor`, `compara_calor`; `scripts.plot_heat_validation` | `experiments/calor/` |
| 6 Poisson | `experiments.poisson.validation` | `experiments/poisson/` |
| 7 Projeção | `experiments.projection.validation`, `experiments.projection.visualization` | `experiments/projection/` |
| 8 Solver | `experiments.solver.validacao.valida_integracao`, `valida_taylor_green` | `experiments/solver/registros/` |
| 9 Casos físicos | `experiments.solver.simulacao.simula_*`, `experiments.solver.validacao.valida_*`, `experiments.solver.analise.consolida_etapa09` | `experiments/solver/` |
| 10 Fortran | `experiments.fortran.validacao.valida_*`, `calibra_tolerancias_trajetoria`, `audita_integridade` | `experiments/fortran/registros/` |
| 11 Refinamento | `experiments.refinamento.casos.taylor_green`, `experiments.refinamento.casos.casos_fisicos`, `experiments.refinamento.analise.analisa_refinamento` | `experiments/refinamento/` |
| 12 Erro e convergência | `experiments.convergencia.analise.analisa_convergencia` | `experiments/convergencia/` |
| 13 Desempenho | `experiments.desempenho.benchmarks.executa_benchmarks`, `analise.analisa_desempenho`, `analise.visualiza_desempenho`, `perfil.perfila` | `experiments/desempenho/` |
| 14 Consolidação | `experiments.consolidacao.verifica_reprodutibilidade`, `experiments.consolidacao.inventario` | `experiments/consolidacao/` |

Os experimentos das etapas 11 a 13 são retomáveis:

- etapas 11 e 12: uma execução já gravada, com os mesmos parâmetros, é lida, não
  refeita; com parâmetros diferentes, a execução é recusada;
- etapa 13: as medições acumulam em `medicoes_brutas.csv`. Para refazer a
  campanha em outra máquina, use uma cópia sem esse arquivo.

## 6. Verificar sem simular

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m experiments.consolidacao.verifica_reprodutibilidade
.\.venv\Scripts\python.exe -B -X utf8 -m experiments.consolidacao.inventario
```

- O primeiro regenera em um diretório temporário os resultados consolidados das
  etapas 12 e 13 a partir das execuções gravadas e os compara byte a byte com o
  repositório. Ele recusa qualquer simulação nova.
- O segundo recalcula o SHA-256 de cada evidência. Compare com
  `experiments/consolidacao/resultados/inventario_evidencias.csv`.

## 7. Cuidados

- Os tempos das etapas 5 e 13 dependem da máquina. A etapa 13 exige execução
  sem outras cargas e registra o ambiente em `ambiente.json`.
- No Windows, o `python.exe` de um venv é um lançador. A etapa 13 mede o
  interpretador base com `__PYVENV_LAUNCHER__` (ver `comum/protocolo.py`).
- O perfil do gprof (`build/perfil`) é compilado por `perfila.py` com `-pg` e
  sem ASLR. Não substitui o build Release.
- A igualdade bit a bit entre execuções exige o mesmo compilador, flags e
  bibliotecas. Entre Python e Fortran, as diferenças são de arredondamento,
  da ordem de $10^{-14}$ relativo, e nunca bit a bit.
