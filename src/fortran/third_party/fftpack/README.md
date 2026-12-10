# fftpack (subconjunto complexo) — código de terceiros

Cópia sem alterações de 17 arquivos da biblioteca fftpack mantida pela
fortran-lang, usada somente pelo Poisson periódico por FFT2
(`src/fortran/poisson_fft.f90`, microetapa 10.8).

| Item | Valor |
| --- | --- |
| Origem | <https://github.com/fortran-lang/fftpack> |
| Commit fixado | `0fffe7c05a918363a7cc12ae138a695afd115f36` (06/02/2026, *Merge pull request #65*) |
| Obtido em | 09/12/2026, por `git clone --depth 1` |
| Licença | MIT, *Copyright (c) 2021-2023 fftpack Contributors* (arquivo `LICENSE` desta pasta) |
| Algoritmo | FFTPACK de P. N. Swarztrauber (NCAR, 1985), versão 4.0 em precisão dupla (netlib *dfftpack*), modernizado em Fortran livre com `real(real64)` |
| Arquivos | `rk.f90` (módulo `fftpack_kind`), `zffti.f90`, `zfftf.f90`, `zfftb.f90`, `cffti1.f90`, `cfftf1.f90`, `cfftb1.f90`, `passf*.f90`, `passb*.f90` |

## Versão e licença

A decisão da microetapa 10.1 citava "tag v4.0.0, licença MIT". Na 10.8
verificou-se que a única tag do repositório, `v4.0.0` (commit `a8f7ae8`,
28/07/2021), contém o código FORTRAN 77 original em forma fixa
(`IMPLICIT DOUBLE PRECISION`, `DIMENSION C(1)`), sem arquivo `LICENSE` e com
`license = "Public Domain"` no `fpm.toml`. A licença MIT só existe na versão
modernizada posterior. Adotou-se o commit `0fffe7c`, que corresponde à
biblioteca e à licença descritas na 10.1 e usa declarações modernas
(`real(dp)`, `intent`, vetores de tamanho assumido). O código de 1985 declara
vetores com `DIMENSION C(1)` e os percorre além do primeiro elemento, estilo
incompatível com as verificações do perfil Debug. Os dois contêm o mesmo
algoritmo de Swarztrauber; a equivalência numérica do código adotado foi
verificada contra `numpy.fft` (registro da 10.8), não contra a tag.

## Convenções verificadas (microetapa 10.8)

- `zffti(n, wsave)` prepara `wsave` com `4n + 15` posições.
- `zfftf(n, c, wsave)`: transformada direta não normalizada,
  $c_k=\sum_j x_j e^{-2\pi i jk/n}$, $k=0,\dots,n-1$; `c` é um vetor real de
  $2n$ posições com partes real e imaginária intercaladas.
- `zfftb(n, c, wsave)`: transformada inversa **não normalizada**
  ($e^{+2\pi i jk/n}$), de modo que `zfftb(zfftf(x)) = n x`. A divisão por $n$
  (convenção `norm="backward"` de `numpy.fft.ifft`) é feita pelo chamador.
- A ordem dos modos é a de `numpy.fft.fft`: $k=0,1,\dots,n-1$, com as
  frequências negativas na segunda metade (`numpy.fft.fftfreq`).

## Integração

Os arquivos são compilados como biblioteca própria (`fftpack_third_party` no
`CMakeLists.txt`), sem `-ffast-math`, com `-std=f2018` (o módulo
`fftpack_kind` usa `implicit none(type, external)`) e sem avisos (`-w`), para
não misturar avisos de terceiros com os do projeto. As rotinas são externas;
`poisson_fft.f90` declara a interface explícita de `zffti`, `zfftf` e `zfftb`.
