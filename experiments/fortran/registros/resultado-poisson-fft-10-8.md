# Microetapa 10.8 — Poisson periódico e FFT em Fortran

Registro técnico. Traduz `src/python/poisson_fft.py`, integra o fftpack e
cria a soma de redução com a ordem do NumPy. O código Python e seus testes não
foram alterados.

## 1. Identificação

| Item | Valor |
| --- | --- |
| Experimento | Poisson periódico de média nula por FFT2: dependência FFT, testes nativos e equivalência Python × Fortran |
| Data | 09/12/2026 |
| Versão do código | ramo `monografia`, commit `b2ed867`; arquivos da etapa 10 fora de commit |
| Ambiente | o da 10.2; NumPy 2.2.6 (`numpy.fft` = pocketfft) |
| Dependência | fftpack, fortran-lang, commit `0fffe7c05a918363a7cc12ae138a695afd115f36`, MIT ([README](../../../src/fortran/third_party/fftpack/README.md)) |
| Resultados | [`validacao_poisson.json`](../resultados/poisson/validacao_poisson.json) |

## 2. Fundamentação

[FONTE] Danaila et al. (2006), cap. 12, eqs. 12.44–12.49: o passo C do
Algoritmo 12.1 resolve $L_h\phi=D_hu^*/\Delta t$ em domínio periódico. Os modos
de Fourier diagonalizam o Laplaciano de cinco pontos.

[DERIVAÇÃO] Para o modo $(k,l)$, com $f_k$ dado por `numpy.fft.fftfreq`:

$$\lambda_{kl}=-\Big(\frac{2\sin(\pi f_k)}{\Delta x}\Big)^2-\Big(\frac{2\sin(\pi f_l)}{\Delta y}\Big)^2,\qquad
\hat\phi_{kl}=\hat Q_{kl}/\lambda_{kl}\ \ ((k,l)\ne(0,0)),\qquad \hat\phi_{00}=0.$$

O modo $(0,0)$ exige $\sum Q=0$ (compatibilidade), verificada com
$|\mathrm{média}(Q/\max|Q|)|\le64\varepsilon$, e fixa a média de $\phi$ em zero.

## 3. Dependência FFT

[DECISÃO DE IMPLEMENTAÇÃO] Verificações exigidas pela 10.1 (seção 5.4):

1. **Código fixado:** clone de `https://github.com/fortran-lang/fftpack` em
   09/12/2026. Foram copiados sem alteração 17 arquivos do subconjunto
   complexo e o `LICENSE` para `src/fortran/third_party/fftpack/`.
2. **Versão e licença:** a 10.1 citava "tag v4.0.0, MIT". A única tag,
   `v4.0.0` (commit `a8f7ae8`, 28/07/2021), contém o FORTRAN 77 original, sem
   arquivo `LICENSE` e com `license = "Public Domain"` no `fpm.toml`. A licença
   MIT (*Copyright (c) 2021-2023 fftpack Contributors*) só existe na versão
   modernizada. Adotou-se o commit `0fffe7c` (06/02/2026), que corresponde à
   biblioteca e à licença da decisão. Esta é uma correção do registro da 10.1.
3. **Normalização:** no código-fonte, `zfftf` usa $e^{-2\pi ijk/n}$ e `zfftb`
   $e^{+2\pi ijk/n}$, ambas sem fator de escala. O teste nativo confirmou
   `zfftb(zfftf(x)) = n x` (erro relativo $\le10^{-12}$, $n=3,4,7,12,50,64$).
   A divisão por $n$ de `numpy.fft.ifft` é feita em `ifft2`, multiplicando por
   $1/n$ em cada direção.
4. **Ordem dos modos:** `zfftf` coincide com a DFT direta para
   $k=0,\dots,n-1$, a ordem de `numpy.fft.fft`/`fftfreq`.
5. **Concordância com `numpy.fft.fft2`:** seção 5.

Integração: biblioteca CMake própria (`fftpack_third_party`), com
`-std=f2018 -w` (o módulo `fftpack_kind` usa `implicit none(type, external)`),
sem `-ffast-math`. `poisson_fft.f90` declara a interface explícita de `zffti`,
`zfftf` e `zfftb`, que recebem $2n$ reais intercalados (parte real e
imaginária).

## 4. Implementação

[DECISÃO DE IMPLEMENTAÇÃO]

| Python | Fortran |
| --- | --- |
| `prepare_poisson_fft(nx, ny, dx, dy)` → `PreparedPoissonFFT` | `prepare_poisson_fft(nx, ny, dx, dy, prepared, stat)` → `type(poisson_fft_type)` (autovalores e `wsave` das duas direções) |
| `_direction_eigenvalues` | `direction_eigenvalues` (privada); frequência `k * (1/n)`, como `fftfreq` |
| `np.fft.fft2`, `np.fft.ifft2` | `fft2`, `ifft2` (ao longo de $y$ e depois de $x$, como o NumPy) |
| `solve_poisson_fft(rhs, prepared)` | `solve_poisson_fft(rhs, prepared, phi, stat)` |
| `ValueError` / `FloatingPointError` | `POISSON_ERR_DIMENSION`, `_SPACING`, `_EIGENVALUES`, `_NONFINITE`, `_INCOMPATIBLE`, `_OVERFLOW`, `_IMAGINARY` |

- A preparação é imutável (`intent(in)` na resolução): como o fftpack declara
  `wsave` `intent(inout)`, cada transformada usa uma cópia local.
- Partes real e imaginária são divididas separadamente pelos autovalores, como
  no Python (um divisor subnormal estouraria no recíproco).
- Estouro nos autovalores é testado antes da operação (por exemplo,
  $|2\sin|/\mathrm{huge}>h$), para que $\Delta x=10^{-200}$ devolva stat em
  Debug. A fronteira exata do arredondamento pode diferir do Python em casos
  limítrofes, não exercitados.
- **`reductions_mod`** (`src/fortran/reductions.f90`): `numpy_sum` e
  `numpy_mean` reproduzem a soma *pairwise* do NumPy (blocos de 8 acumuladores
  até 128 elementos, divisão recursiva e acumulação sequencial de blocos de
  8192), percorrendo o campo na ordem C do Python. A réplica foi conferida
  antes em Python (0 diferenças em 80 arrays de $5\times7$ a $256\times256$).
  É necessária porque a média do RHS e a média de $p$ (10.9 e 10.11) entram
  na trajetória.
- **Poisson híbrido (`poisson.py`) não traduzido:** a 10.1 o deixou
  condicional. O solver (`navier_stokes.py`) e as condições iniciais usam
  somente `poisson_fft`; a tradução preserva as variantes efetivamente usadas.

## 5. Validação

[RESULTADO EXPERIMENTAL] Comandos:

```text
cmake --build build/debug ; cmake --build build/release
ctest --test-dir build/debug -R test_poisson_fft --output-on-failure
ctest --test-dir build/release -R test_poisson_fft --output-on-failure
.venv\Scripts\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_poisson
.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_fortran_poisson
```

| Verificação | Resultado |
| --- | --- |
| Compilação incremental Debug e Release | 0 avisos (um falso positivo `-Wmaybe-uninitialized` e três comparações reais no teste foram eliminados) |
| `test_poisson_fft` (23 verificações) | aprovado nos dois perfis |
| `numpy_sum`/`numpy_mean`: 6 formas × 2 perfis | 12/12 idênticos bit a bit a `np.sum`/`np.mean` |
| Autovalores: 6 malhas × 2 perfis | 12/12; diferença relativa $\le2{,}2\times10^{-16}$ (até 2 ulp; `sin` da `libm` × NumPy); 4 idênticos |
| `fft2`/`ifft2` × `numpy.fft`: 5 malhas × 2 perfis | 20/20; diferença relativa $\le5{,}8\times10^{-16}$; limites $64\max(\varepsilon,s_{ulp})$ de $4{,}7\times10^{-14}$ a $3{,}2\times10^{-13}$ |
| Poisson: 16 RHS × 2 perfis | 32/32; diferença relativa $\le2{,}15\times10^{-15}$; resíduo $\|L_hF-(Q-\bar Q)\|/\max|Q|\le1{,}3\times10^{-13}$ |
| Entradas inválidas × 2 perfis | 8/8: média incompatível (stat 5), NaN (4), $\Delta x=10^{-200}$ e $\Delta y=10^{200}$ (3) |
| `tests.test_fortran_poisson` | 3/3, 0 ignorados |

Total: 84/84. Malhas: $64^2$ ($2\times1$ e $1\times1$), $11\times8$,
$17\times23$, $128^2$ ($2\pi$) e $4\times4$ com $L=4\times10^{155}$
(autovalores subnormais). RHS: aleatório centrado, manufaturado ($L_h$ de um
campo trigonométrico) e divergência de velocidades aleatórias.

Os testes nativos reproduzem `tests/test_poisson_fft.py`, exceto dois que
dependem de `unittest.mock` (parte imaginária forçada e FFT não chamada) e o
estouro da FFT2 com RHS finito: em Debug, este interrompe por `-ffpe-trap`;
em Release devolveria `POISSON_ERR_OVERFLOW`.

## 6. Interpretação e limitações

[INTERPRETAÇÃO] A partir desta microetapa, a igualdade bit a bit deixa de ser
esperada: a FFT do fftpack e a do pocketfft arredondam de modo diferente, e o
`sin` da `libm` difere do NumPy em até 2 ulp. As diferenças observadas
($\le2{,}15\times10^{-15}$ relativo) são cerca de 10 a 100 vezes menores que a
variação natural da solução Python sob perturbação de 1 ulp multiplicada por
64, critério da 10.1.

- A divisão das partes real e imaginária foi mantida; não se usou a divisão
  complexa.
- Somas do Fortran que não entram na trajetória (diagnósticos locais de
  testes) continuam sequenciais.
