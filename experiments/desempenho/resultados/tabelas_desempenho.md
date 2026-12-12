# Tabelas de desempenho (etapa 13)

Gerado por `experiments/desempenho/analise/analisa_desempenho.py` a partir de
`medicoes_brutas.csv`. Medianas de 10 repetições; T em segundos.

## Custo fixo do processo (caso base)

| Linguagem | T total mediana (s) | CV | RSS pico (MiB) |
|---|---|---|---|
| python | 0.370 | 0.114 | 26.4 |
| fortran | 0.028 | 0.275 | 6.2 |

## Cenário passos_fixos

| Caso | N | Passos | T_py total | T_f total | S total | T_py solver | T_f solver | S solver (pares mín–máx) | CV py / f (solver) | RSS py / f (MiB) | Redução RSS | Dif. rel. Py×F | = etapa 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Kelvin–Helmholtz (caso 1) | 16 | 100 | 0.648 | 0.036 | 18.03 | 0.260 | 8.835e-03 | 29.40 (25.79–36.72) | 0.106 / 0.051 | 26.7 / 6.7 | 75.0 % | 3.6e-14 | não aplicável |
| Kelvin–Helmholtz (caso 1) | 32 | 100 | 0.737 | 0.062 | 11.89 | 0.349 | 0.033 | 10.60 (9.11–12.82) | 0.090 / 0.064 | 27.0 / 6.9 | 74.4 % | 3.5e-14 | não aplicável |
| Kelvin–Helmholtz (caso 1) | 64 | 100 | 0.902 | 0.253 | 3.56 | 0.540 | 0.225 | 2.41 (2.32–2.74) | 0.045 / 0.032 | 27.7 / 7.4 | 73.2 % | 1.9e-14 | não aplicável |
| Dipolo (ψ₀ = 0,1) | 32 | 100 | 0.674 | 0.058 | 11.59 | 0.319 | 0.031 | 10.33 (9.71–11.68) | 0.048 / 0.025 | 26.9 / 6.9 | 74.4 % | 7.8e-15 | não aplicável |
| Dipolo (ψ₀ = 0,1) | 64 | 100 | 0.895 | 0.255 | 3.51 | 0.542 | 0.225 | 2.41 (2.30–2.76) | 0.082 / 0.055 | 27.6 / 7.4 | 73.2 % | 4.7e-15 | não aplicável |
| Dipolo (ψ₀ = 0,1) | 128 | 100 | 1.921 | 0.949 | 2.02 | 1.552 | 0.904 | 1.72 (1.31–1.94) | 0.106 / 0.240 | 30.7 / 10.7 | 65.2 % | 6.4e-15 | não aplicável |
| Dipolo (ψ₀ = 0,1) | 256 | 100 | 4.538 | 3.156 | 1.44 | 4.143 | 3.103 | 1.34 (1.26–1.53) | 0.097 / 0.047 | 42.8 / 23.5 | 45.1 % | 7.7e-15 | não aplicável |
| Taylor–Green | 16 | 100 | 0.537 | 0.035 | 15.40 | 0.197 | 5.870e-03 | 33.54 (26.96–42.57) | 0.117 / 0.042 | 24.6 / 6.6 | 73.1 % | 1.7e-14 | não aplicável |
| Taylor–Green | 32 | 100 | 0.644 | 0.054 | 11.99 | 0.292 | 0.023 | 12.53 (9.95–22.26) | 0.265 / 0.042 | 25.1 / 6.9 | 72.5 % | 8.4e-15 | não aplicável |
| Taylor–Green | 64 | 100 | 0.809 | 0.221 | 3.66 | 0.450 | 0.190 | 2.37 (1.29–3.12) | 0.123 / 0.226 | 25.5 / 7.1 | 72.2 % | 5.7e-15 | não aplicável |
| Taylor–Green | 128 | 100 | 1.547 | 0.693 | 2.23 | 1.226 | 0.663 | 1.85 (1.57–2.53) | 0.123 / 0.088 | 28.4 / 9.2 | 67.7 % | 3.5e-15 | não aplicável |
| Taylor–Green | 256 | 100 | 3.861 | 2.594 | 1.49 | 3.534 | 2.563 | 1.38 (1.17–1.44) | 0.037 / 0.070 | 40.4 / 17.5 | 56.7 % | 3.6e-15 | não aplicável |

### Custo por passo e vazão (passos_fixos)

| Caso | N | Linguagem | T/passo (ms) | ns por célula·passo | Mcélulas·passo/s | Fração fora do solver | CPU/parede | Memória incremental (MiB) |
|---|---|---|---|---|---|---|---|---|
| Kelvin–Helmholtz (caso 1) | 16 | fortran | 0.088 | 345.1 | 2.90 | 0.754 | 0.869 | 0.44 |
| Kelvin–Helmholtz (caso 1) | 16 | python | 2.598 | 1.0e+04 | 0.10 | 0.599 | 0.795 | 0.26 |
| Kelvin–Helmholtz (caso 1) | 32 | fortran | 0.329 | 321.4 | 3.11 | 0.469 | 0.756 | 0.68 |
| Kelvin–Helmholtz (caso 1) | 32 | python | 3.490 | 3408.5 | 0.29 | 0.527 | 0.816 | 0.58 |
| Kelvin–Helmholtz (caso 1) | 64 | fortran | 2.246 | 548.3 | 1.82 | 0.113 | 0.926 | 1.17 |
| Kelvin–Helmholtz (caso 1) | 64 | python | 5.404 | 1319.2 | 0.76 | 0.401 | 0.867 | 1.22 |
| Dipolo (ψ₀ = 0,1) | 32 | fortran | 0.309 | 301.8 | 3.31 | 0.468 | 0.806 | 0.67 |
| Dipolo (ψ₀ = 0,1) | 32 | python | 3.194 | 3118.9 | 0.32 | 0.526 | 0.858 | 0.49 |
| Dipolo (ψ₀ = 0,1) | 64 | fortran | 2.254 | 550.3 | 1.82 | 0.117 | 0.949 | 1.16 |
| Dipolo (ψ₀ = 0,1) | 64 | python | 5.424 | 1324.2 | 0.76 | 0.394 | 0.899 | 1.18 |
| Dipolo (ψ₀ = 0,1) | 128 | fortran | 9.040 | 551.8 | 1.81 | 0.047 | 0.889 | 4.45 |
| Dipolo (ψ₀ = 0,1) | 128 | python | 15.516 | 947.0 | 1.06 | 0.192 | 0.907 | 4.23 |
| Dipolo (ψ₀ = 0,1) | 256 | fortran | 31.026 | 473.4 | 2.11 | 0.017 | 0.968 | 17.28 |
| Dipolo (ψ₀ = 0,1) | 256 | python | 41.425 | 632.1 | 1.58 | 0.087 | 0.950 | 16.41 |
| Taylor–Green | 16 | fortran | 0.059 | 229.3 | 4.36 | 0.832 | 0.672 | 0.38 |
| Taylor–Green | 16 | python | 1.968 | 7689.4 | 0.13 | 0.633 | 0.786 | -1.86 |
| Taylor–Green | 32 | fortran | 0.233 | 227.2 | 4.40 | 0.567 | 0.873 | 0.66 |
| Taylor–Green | 32 | python | 2.915 | 2846.9 | 0.35 | 0.547 | 0.777 | -1.37 |
| Taylor–Green | 64 | fortran | 1.897 | 463.0 | 2.16 | 0.142 | 0.919 | 0.84 |
| Taylor–Green | 64 | python | 4.501 | 1098.9 | 0.91 | 0.444 | 0.791 | -0.95 |
| Taylor–Green | 128 | fortran | 6.631 | 404.7 | 2.47 | 0.043 | 0.924 | 2.97 |
| Taylor–Green | 128 | python | 12.261 | 748.3 | 1.34 | 0.207 | 0.859 | 2.02 |
| Taylor–Green | 256 | fortran | 25.629 | 391.1 | 2.56 | 0.012 | 0.937 | 11.25 |
| Taylor–Green | 256 | python | 35.344 | 539.3 | 1.85 | 0.085 | 0.913 | 13.99 |

## Cenário tempo_fisico

| Caso | N | Passos | T_py total | T_f total | S total | T_py solver | T_f solver | S solver (pares mín–máx) | CV py / f (solver) | RSS py / f (MiB) | Redução RSS | Dif. rel. Py×F | = etapa 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Kelvin–Helmholtz (caso 1) | 16 | 840 | 2.369 | 0.096 | 24.66 | 2.022 | 0.067 | 30.02 (9.97–32.65) | 0.057 / 0.569 | 28.3 / 6.8 | 76.1 % | 3.1e-14 | True |
| Kelvin–Helmholtz (caso 1) | 32 | 840 | 3.452 | 0.302 | 11.42 | 3.062 | 0.272 | 11.25 (9.60–13.65) | 0.093 / 0.028 | 28.9 / 7.1 | 75.4 % | 1.9e-14 | True |
| Kelvin–Helmholtz (caso 1) | 64 | 840 | 5.169 | 1.227 | 4.21 | 4.746 | 1.195 | 3.97 (3.65–4.77) | 0.062 / 0.060 | 30.6 / 8.8 | 71.1 % | 8.7e-15 | True |
| Dipolo (ψ₀ = 0,1) | 32 | 1607 | 7.013 | 0.643 | 10.91 | 6.589 | 0.607 | 10.85 (9.87–12.69) | 0.049 / 0.063 | 30.7 / 7.2 | 76.5 % | 6.2e-15 | True |
| Dipolo (ψ₀ = 0,1) | 64 | 1607 | 11.281 | 2.510 | 4.50 | 10.580 | 2.479 | 4.27 (3.68–4.88) | 0.087 / 0.081 | 32.2 / 8.9 | 72.4 % | 4.5e-15 | True |
| Dipolo (ψ₀ = 0,1) | 128 | 1607 | 27.462 | 12.887 | 2.13 | 26.928 | 12.848 | 2.10 (1.66–2.46) | 0.071 / 0.072 | 40.6 / 13.8 | 65.9 % | 5.3e-15 | True |
| Dipolo (ψ₀ = 0,1) | 256 | 1607 | 73.421 | 50.858 | 1.44 | 72.603 | 50.791 | 1.43 (1.32–1.51) | 0.040 / 0.031 | 68.2 / 34.8 | 49.0 % | 7.8e-15 | True |
| Taylor–Green | 16 | 160 | 0.589 | 0.036 | 16.47 | 0.265 | 8.998e-03 | 29.44 (27.02–42.94) | 0.135 / 0.034 | 24.7 / 6.6 | 73.1 % | 2.4e-14 | True |
| Taylor–Green | 32 | 160 | 0.636 | 0.060 | 10.56 | 0.358 | 0.033 | 11.01 (10.31–11.66) | 0.043 / 0.011 | 25.1 / 6.9 | 72.6 % | 1.1e-14 | True |
| Taylor–Green | 64 | 160 | 0.885 | 0.292 | 3.04 | 0.594 | 0.264 | 2.25 (2.14–2.39) | 0.011 / 0.039 | 25.6 / 7.1 | 72.3 % | 7.1e-15 | True |
| Taylor–Green | 128 | 160 | 1.846 | 0.946 | 1.95 | 1.566 | 0.919 | 1.70 (1.67–1.84) | 0.022 / 0.028 | 28.6 / 9.3 | 67.3 % | 4.1e-15 | True |
| Taylor–Green | 256 | 320 | 10.911 | 7.979 | 1.37 | 10.606 | 7.941 | 1.34 (0.98–1.51) | 0.110 / 0.113 | 40.7 / 21.4 | 47.4 % | 4.3e-15 | True |

### Custo por passo e vazão (tempo_fisico)

| Caso | N | Linguagem | T/passo (ms) | ns por célula·passo | Mcélulas·passo/s | Fração fora do solver | CPU/parede | Memória incremental (MiB) |
|---|---|---|---|---|---|---|---|---|
| Kelvin–Helmholtz (caso 1) | 16 | fortran | 0.080 | 313.3 | 3.19 | 0.298 | 0.813 | 0.54 |
| Kelvin–Helmholtz (caso 1) | 16 | python | 2.408 | 9405.0 | 0.11 | 0.146 | 0.917 | 1.92 |
| Kelvin–Helmholtz (caso 1) | 32 | fortran | 0.324 | 316.4 | 3.16 | 0.100 | 0.930 | 0.87 |
| Kelvin–Helmholtz (caso 1) | 32 | python | 3.646 | 3560.3 | 0.28 | 0.113 | 0.878 | 2.49 |
| Kelvin–Helmholtz (caso 1) | 64 | fortran | 1.422 | 347.2 | 2.88 | 0.026 | 0.949 | 2.58 |
| Kelvin–Helmholtz (caso 1) | 64 | python | 5.650 | 1379.5 | 0.72 | 0.082 | 0.931 | 4.13 |
| Dipolo (ψ₀ = 0,1) | 32 | fortran | 0.378 | 369.1 | 2.71 | 0.055 | 0.802 | 0.98 |
| Dipolo (ψ₀ = 0,1) | 32 | python | 4.100 | 4004.4 | 0.25 | 0.060 | 0.818 | 4.27 |
| Dipolo (ψ₀ = 0,1) | 64 | fortran | 1.543 | 376.7 | 2.65 | 0.012 | 0.813 | 2.66 |
| Dipolo (ψ₀ = 0,1) | 64 | python | 6.584 | 1607.4 | 0.62 | 0.062 | 0.823 | 5.81 |
| Dipolo (ψ₀ = 0,1) | 128 | fortran | 7.995 | 488.0 | 2.05 | 3.010e-03 | 0.815 | 7.60 |
| Dipolo (ψ₀ = 0,1) | 128 | python | 16.757 | 1022.7 | 0.98 | 0.019 | 0.819 | 14.14 |
| Dipolo (ψ₀ = 0,1) | 256 | fortran | 31.606 | 482.3 | 2.07 | 1.329e-03 | 0.867 | 28.55 |
| Dipolo (ψ₀ = 0,1) | 256 | python | 45.179 | 689.4 | 1.45 | 0.011 | 0.862 | 41.78 |
| Taylor–Green | 16 | fortran | 0.056 | 219.7 | 4.55 | 0.748 | 0.874 | 0.40 |
| Taylor–Green | 16 | python | 1.656 | 6467.8 | 0.15 | 0.550 | 0.770 | -1.73 |
| Taylor–Green | 32 | fortran | 0.203 | 198.6 | 5.04 | 0.460 | 1.038 | 0.67 |
| Taylor–Green | 32 | python | 2.238 | 2185.6 | 0.46 | 0.437 | 0.897 | -1.28 |
| Taylor–Green | 64 | fortran | 1.651 | 403.1 | 2.48 | 0.094 | 0.965 | 0.85 |
| Taylor–Green | 64 | python | 3.714 | 906.8 | 1.10 | 0.329 | 0.918 | -0.84 |
| Taylor–Green | 128 | fortran | 5.741 | 350.4 | 2.85 | 0.029 | 0.991 | 3.11 |
| Taylor–Green | 128 | python | 9.787 | 597.4 | 1.67 | 0.152 | 0.952 | 2.13 |
| Taylor–Green | 256 | fortran | 24.817 | 378.7 | 2.64 | 4.678e-03 | 0.916 | 15.18 |
| Taylor–Green | 256 | python | 33.144 | 505.7 | 1.98 | 0.028 | 0.887 | 14.25 |

## Escalabilidade (expoente α em grandeza ∝ células^α)

| Cenário | Caso | Linguagem | Grandeza | Malhas | α locais | α regressão | R² |
|---|---|---|---|---|---|---|---|
| passos_fixos | Taylor–Green | python | tempo_por_passo_s | 16 32 64 128 256 | 0.283 0.313 0.723 0.764 | 0.520 | 0.9501 |
| passos_fixos | Taylor–Green | python | memoria_incremental_mib | 16 32 64 128 256 | - - - 1.397 | - | - |
| passos_fixos | Taylor–Green | fortran | tempo_por_passo_s | 16 32 64 128 256 | 0.993 1.514 0.903 0.975 | 1.119 | 0.9923 |
| passos_fixos | Taylor–Green | fortran | memoria_incremental_mib | 16 32 64 128 256 | 0.391 0.179 0.907 0.961 | 0.596 | 0.9237 |
| passos_fixos | Kelvin–Helmholtz (caso 1) | python | tempo_por_passo_s | 16 32 64 | 0.213 0.315 | 0.264 | 0.9877 |
| passos_fixos | Kelvin–Helmholtz (caso 1) | python | memoria_incremental_mib | 16 32 64 | 0.595 0.532 | 0.564 | 0.9989 |
| passos_fixos | Kelvin–Helmholtz (caso 1) | fortran | tempo_por_passo_s | 16 32 64 | 0.949 1.385 | 1.167 | 0.9885 |
| passos_fixos | Kelvin–Helmholtz (caso 1) | fortran | memoria_incremental_mib | 16 32 64 | 0.321 0.393 | 0.357 | 0.9966 |
| passos_fixos | Dipolo (ψ₀ = 0,1) | python | tempo_por_passo_s | 32 64 128 256 | 0.382 0.758 0.708 | 0.630 | 0.9824 |
| passos_fixos | Dipolo (ψ₀ = 0,1) | python | memoria_incremental_mib | 32 64 128 256 | 0.631 0.921 0.978 | 0.851 | 0.9910 |
| passos_fixos | Dipolo (ψ₀ = 0,1) | fortran | tempo_por_passo_s | 32 64 128 256 | 1.433 1.002 0.890 | 1.098 | 0.9871 |
| passos_fixos | Dipolo (ψ₀ = 0,1) | fortran | memoria_incremental_mib | 32 64 128 256 | 0.399 0.968 0.979 | 0.801 | 0.9699 |
| tempo_fisico | Taylor–Green | python | tempo_por_passo_s | 16 32 64 128 256 | 0.217 0.365 0.699 0.880 | 0.539 | 0.9361 |
| tempo_fisico | Taylor–Green | python | memoria_incremental_mib | 16 32 64 128 256 | - - - 1.372 | - | - |
| tempo_fisico | Taylor–Green | fortran | tempo_por_passo_s | 16 32 64 128 256 | 0.927 1.511 0.899 1.056 | 1.120 | 0.9935 |
| tempo_fisico | Taylor–Green | fortran | memoria_incremental_mib | 16 32 64 128 256 | 0.369 0.172 0.938 1.144 | 0.635 | 0.9033 |
| tempo_fisico | Kelvin–Helmholtz (caso 1) | python | tempo_por_passo_s | 16 32 64 | 0.299 0.316 | 0.308 | 0.9998 |
| tempo_fisico | Kelvin–Helmholtz (caso 1) | python | memoria_incremental_mib | 16 32 64 | 0.187 0.366 | 0.277 | 0.9663 |
| tempo_fisico | Kelvin–Helmholtz (caso 1) | fortran | tempo_por_passo_s | 16 32 64 | 1.007 1.067 | 1.037 | 0.9997 |
| tempo_fisico | Kelvin–Helmholtz (caso 1) | fortran | memoria_incremental_mib | 16 32 64 | 0.336 0.789 | 0.563 | 0.9487 |
| tempo_fisico | Dipolo (ψ₀ = 0,1) | python | tempo_por_passo_s | 32 64 128 256 | 0.342 0.674 0.715 | 0.587 | 0.9777 |
| tempo_fisico | Dipolo (ψ₀ = 0,1) | python | memoria_incremental_mib | 32 64 128 256 | 0.222 0.642 0.782 | 0.558 | 0.9499 |
| tempo_fisico | Dipolo (ψ₀ = 0,1) | fortran | tempo_por_passo_s | 32 64 128 256 | 1.015 1.187 0.992 | 1.077 | 0.9988 |
| tempo_fisico | Dipolo (ψ₀ = 0,1) | fortran | memoria_incremental_mib | 32 64 128 256 | 0.724 0.756 0.954 | 0.806 | 0.9955 |
