# Componentes de terceiros no pacote NS-Sim

Levantamento do Marco 9 (11/12/2026) a partir dos metadados instalados
(`importlib.metadata`, `package-lock.json`) e de fontes indicadas. Não é
parecer jurídico; os textos integrais das licenças acompanham cada projeto.

## Interface (incorporada em `frontend/dist`)

| Componente | Versão | Licença declarada |
| --- | --- | --- |
| React, React DOM | 19.3.1 | MIT |
| plotly.js-dist-min | 4.3.1 | MIT |
| lucide-react | 1.90.0 | ISC |

Tailwind CSS, Vite e TypeScript são usados apenas na compilação.

## Python e bibliotecas (em `_internal`)

| Componente | Versão | Licença declarada |
| --- | --- | --- |
| CPython | 3.10.11 | PSF License |
| NumPy | 2.2.6 | BSD |
| Matplotlib | 3.10.9 | Matplotlib (baseada na PSF) |
| pywebview | 6.2.1 | BSD 3-Clause |
| bottle | 0.13.5 | MIT |
| proxy_tools | 0.1.0 | MIT |
| pythonnet | 3.1.0 | MIT |
| clr_loader | 0.3.1 | não declarada nos metadados instalados; **não verificada** |
| cffi | 2.1.1 | MIT-0 |
| pycparser | 3.11 | BSD-3-Clause |
| typing_extensions | 4.16.0 | PSF-2.0 |
| PyInstaller (bootloader) | 6.22.3 | GPLv2 ou posterior, com exceção que permite distribuir o executável gerado |

## Runtime Fortran (em `_internal/bin`)

DLLs do GNU Fortran 13.2.0 (MinGW-w64 UCRT, distribuição Strawberry):

- `libgfortran-5.dll`, `libgcc_s_seh-1.dll`: GPLv3 com a *GCC Runtime
  Library Exception* 3.1, que permite redistribuir programas compilados com
  essas bibliotecas (FSF, *GCC Runtime Library Exception Rationale and FAQ*).
- `libquadmath-0.dll`: termos mistos, incluindo LGPL (metadados do pacote
  Fedora `libquadmath`); conferir `COPYING.LIB` da versão do GCC.
- `libwinpthread-1.dll`: licença do projeto MinGW-w64; **não verificada**
  neste levantamento.

O subconjunto FFTPACK em `src/fortran/third_party/fftpack` é ligado
estaticamente aos executáveis; consultar o aviso no próprio diretório.

## Sistema

O Microsoft Edge WebView2 Runtime **não** está incluído. A Microsoft o
distribui como runtime redistribuível (*Evergreen*); ver `LEIAME.md`.
