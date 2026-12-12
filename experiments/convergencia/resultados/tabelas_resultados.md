# Tabelas da etapa 12 — erro e convergência
Geradas por `experiments/convergencia/analise/analisa_convergencia.py`. Ordens com — indicam erro nulo, não finito ou dados insuficientes.

## Auditoria

224 de 224 verificações aprovadas.

## Taylor–Green: erros contra a solução analítica (série do protocolo, Python)

**u**

| N | δt | L1 | L2 | L∞ | L1 rel. | L2 rel. | L∞ rel. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 0.00625 | 0.03332 | 0.006585 | 0.002056 | 0.00256 | 0.00256 | 0.00256 |
| 32 | 0.00625 | 0.008395 | 0.001651 | 5.230e-04 | 6.419e-04 | 6.419e-04 | 6.419e-04 |
| 64 | 0.00625 | 0.002103 | 4.131e-04 | 1.313e-04 | 1.606e-04 | 1.606e-04 | 1.606e-04 |
| 128 | 0.00625 | 5.259e-04 | 1.033e-04 | 3.286e-05 | 4.015e-05 | 4.015e-05 | 4.015e-05 |
| 256 | 0.003125 | 1.315e-04 | 2.582e-05 | 8.218e-06 | 1.004e-05 | 1.004e-05 | 1.004e-05 |

**omega**

| N | δt | L1 | L2 | L∞ | L1 rel. | L2 rel. | L∞ rel. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 0.00625 | 0.09878 | 0.0199 | 0.006336 | 0.003869 | 0.003869 | 0.003869 |
| 32 | 0.00625 | 0.02511 | 0.004963 | 0.00158 | 9.647e-04 | 9.647e-04 | 9.647e-04 |
| 64 | 0.00625 | 0.006304 | 0.00124 | 3.947e-04 | 2.410e-04 | 2.410e-04 | 2.410e-04 |
| 128 | 0.00625 | 0.001578 | 3.099e-04 | 9.866e-05 | 6.025e-05 | 6.025e-05 | 6.025e-05 |
| 256 | 0.003125 | 3.946e-04 | 7.748e-05 | 2.466e-05 | 1.506e-05 | 1.506e-05 | 1.506e-05 |

**p_bruta**

| N | δt | L1 | L2 | L∞ | L1 rel. | L2 rel. | L∞ rel. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 0.00625 | 0.1666 | 0.03363 | 0.009889 | 0.03194 | 0.03194 | 0.03194 |
| 32 | 0.00625 | 0.03783 | 0.007477 | 0.002334 | 0.007101 | 0.007101 | 0.007101 |
| 64 | 0.00625 | 0.00451 | 8.870e-04 | 2.810e-04 | 8.424e-04 | 8.424e-04 | 8.424e-04 |
| 128 | 0.00625 | 0.003889 | 7.639e-04 | 2.429e-04 | 7.255e-04 | 7.255e-04 | 7.255e-04 |
| 256 | 0.003125 | 0.002649 | 5.201e-04 | 1.655e-04 | 4.940e-04 | 4.940e-04 | 4.940e-04 |

**p_alinhada**

| N | δt | L1 | L2 | L∞ | L1 rel. | L2 rel. | L∞ rel. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 0.00625 | 0.1728 | 0.03488 | 0.01026 | 0.03313 | 0.03313 | 0.03313 |
| 32 | 0.00625 | 0.0444 | 0.008776 | 0.00274 | 0.008335 | 0.008335 | 0.008335 |
| 64 | 0.00625 | 0.01117 | 0.002197 | 6.959e-04 | 0.002086 | 0.002086 | 0.002086 |
| 128 | 0.00625 | 0.002794 | 5.488e-04 | 1.745e-04 | 5.212e-04 | 5.212e-04 | 5.212e-04 |
| 256 | 0.003125 | 6.988e-04 | 1.372e-04 | 4.366e-05 | 1.303e-04 | 1.303e-04 | 1.303e-04 |


## Taylor–Green: ordens espaciais (L2; Python)

| Série | Campo | 16→32 | 32→64 | 64→128 | 128→256 | Incl. 16–256 | R² | Incl. 64–256 | R² |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| protocolo | u | 1.996 | 1.999 | 2 | 2 | 1.999 | 1 | 2 | 1 |
| protocolo | v | 1.996 | 1.999 | 2 | 2 | 1.999 | 1 | 2 | 1 |
| protocolo | omega | 2.004 | 2.001 | 2 | 2 | 2.001 | 1 | 2 | 1 |
| protocolo | p_bruta | 2.169 | 3.076 | 0.2155 | 0.5546 | 1.532 | 0.8743 | 0.385 | 0.9393 |
| protocolo | p_alinhada | 1.991 | 1.998 | 2.001 | 2 | 1.998 | 1 | 2 | 1 |
| dt_1_320 | u | 1.996 | 1.999 | 2 | 2 | 1.999 | 1 | 2 | 1 |
| dt_1_320 | v | 1.996 | 1.999 | 2 | 2 | 1.999 | 1 | 2 | 1 |
| dt_1_320 | omega | 2.004 | 2.001 | 2 | 2 | 2.001 | 1 | 2 | 1 |
| dt_1_320 | p_bruta | 2.076 | 2.398 | 3.842 | -2.274 | 1.832 | 0.7889 | 0.7839 | 0.1647 |
| dt_1_320 | p_alinhada | 1.991 | 1.998 | 2 | 2.001 | 1.998 | 1 | 2.001 | 1 |
| dt_1_640 | u | 1.996 | 1.999 | 2 | 2 | 1.999 | 1 | 2 | 1 |
| dt_1_640 | v | 1.996 | 1.999 | 2 | 2 | 1.999 | 1 | 2 | 1 |
| dt_1_640 | omega | 2.004 | 2.001 | 2 | 2 | 2.001 | 1 | 2 | 1 |
| dt_1_640 | p_bruta | 2.032 | 2.176 | 3.081 | 0.2066 | 2.025 | 0.9592 | 1.644 | 0.7969 |

Normas L1 e L∞ e Fortran: `tg_ordens_espaciais.csv` e `tg_regressoes_espaciais.csv`.

## Taylor–Green: ordens temporais em 64² (L2)

| Método | Linguagem | Campo | Passos | Ordens locais | Inclinação | R² |
| --- | --- | --- | --- | --- | --- | --- |
| referencia_etapa9 | python | u | 20–320 | 2, 2, 2.001, 2.004 | 2.001 | 1 |
| referencia_etapa9 | python | v | 20–320 | 2, 2, 2.001, 2.004 | 2.001 | 1 |
| referencia_etapa9 | python | p_bruta | 20–320 | 0.9923, 0.9963, 0.9982, 0.9991 | 0.9966 | 1 |
| referencia_etapa9 | fortran | u | 20–320 | 2, 2, 2.001, 2.004 | 2.001 | 1 |
| referencia_etapa9 | fortran | v | 20–320 | 2, 2, 2.001, 2.004 | 2.001 | 1 |
| referencia_etapa9 | fortran | p_bruta | 20–320 | 0.9923, 0.9963, 0.9982, 0.9991 | 0.9966 | 1 |
| autoconvergencia_64 | python | u | 20–320 | 2, 2, 2, 2 | 2 | 1 |
| autoconvergencia_64 | python | v | 20–320 | 2, 2, 2, 2 | 2 | 1 |
| autoconvergencia_64 | python | omega | 20–320 | 2, 2, 2, 2 | 2 | 1 |
| autoconvergencia_64 | python | p_bruta | 20–320 | 0.9883, 0.9944, 0.9972, 0.9986 | 0.9949 | 1 |
| autoconvergencia_64 | python | p_alinhada | 20–160 | 2.041, 2.021, 2.01 | 2.024 | 1 |
| autoconvergencia_64 | fortran | u | 20–320 | 2, 2, 2, 2 | 2 | 1 |
| autoconvergencia_64 | fortran | v | 20–320 | 2, 2, 2, 2 | 2 | 1 |
| autoconvergencia_64 | fortran | omega | 20–320 | 2, 2, 2, 2 | 2 | 1 |
| autoconvergencia_64 | fortran | p_bruta | 20–320 | 0.9883, 0.9944, 0.9972, 0.9986 | 0.9949 | 1 |
| autoconvergencia_64 | fortran | p_alinhada | 20–160 | 2.041, 2.021, 2.01 | 2.024 | 1 |

Três níveis por malha (δt, δt/2, δt/4; L2; Python):

| N | Passos base | Campo | Ordem |
| --- | --- | --- | --- |
| 16 | 160 | u | 2 |
| 16 | 160 | v | 2 |
| 16 | 160 | omega | 2 |
| 16 | 160 | p_bruta | 0.9986 |
| 32 | 160 | u | 2 |
| 32 | 160 | v | 2 |
| 32 | 160 | omega | 2 |
| 32 | 160 | p_bruta | 0.9986 |
| 64 | 160 | u | 2 |
| 64 | 160 | v | 2 |
| 64 | 160 | omega | 2 |
| 64 | 160 | p_bruta | 0.9986 |
| 128 | 160 | u | 2 |
| 128 | 160 | v | 2 |
| 128 | 160 | omega | 2 |
| 128 | 160 | p_bruta | 0.9986 |
| 256 | 320 | u | 2 |
| 256 | 320 | v | 2 |
| 256 | 320 | omega | 2 |
| 256 | 320 | p_bruta | 0.9993 |

## Casos físicos: ordens aparentes (diferenças sucessivas, L2, instante final)

| Caso | Linguagem | Campo | Malhas | Ordem aparente |
| --- | --- | --- | --- | --- |
| caso1 | python | u | 16-32-64 | 1.286 |
| caso1 | python | v | 16-32-64 | 1.03 |
| caso1 | python | p | 16-32-64 | 1.153 |
| caso1 | python | omega | 16-32-64 | 0.9237 |
| caso1 | python | chi | 16-32-64 | 1.307 |
| caso1 | fortran | u | 16-32-64 | 1.286 |
| caso1 | fortran | u | 32-64-128 | 1.855 |
| caso1 | fortran | v | 16-32-64 | 1.03 |
| caso1 | fortran | v | 32-64-128 | 2.182 |
| caso1 | fortran | p | 16-32-64 | 1.153 |
| caso1 | fortran | p | 32-64-128 | 2.119 |
| caso1 | fortran | omega | 16-32-64 | 0.9237 |
| caso1 | fortran | omega | 32-64-128 | 1.71 |
| caso1 | fortran | chi | 16-32-64 | 1.307 |
| caso1 | fortran | chi | 32-64-128 | 1.577 |
| caso3_01 | python | u | 32-64-128 | 1.955 |
| caso3_01 | python | u | 64-128-256 | 1.963 |
| caso3_01 | python | v | 32-64-128 | 1.963 |
| caso3_01 | python | v | 64-128-256 | 1.972 |
| caso3_01 | python | p | 32-64-128 | 1.969 |
| caso3_01 | python | p | 64-128-256 | 1.969 |
| caso3_01 | python | omega | 32-64-128 | 1.968 |
| caso3_01 | python | omega | 64-128-256 | 1.975 |
| caso3_01 | fortran | u | 32-64-128 | 1.955 |
| caso3_01 | fortran | u | 64-128-256 | 1.963 |
| caso3_01 | fortran | v | 32-64-128 | 1.963 |
| caso3_01 | fortran | v | 64-128-256 | 1.972 |
| caso3_01 | fortran | p | 32-64-128 | 1.969 |
| caso3_01 | fortran | p | 64-128-256 | 1.969 |
| caso3_01 | fortran | omega | 32-64-128 | 1.968 |
| caso3_01 | fortran | omega | 64-128-256 | 1.975 |

Grandezas escalares no instante final:

| Caso | Linguagem | Grandeza | Malhas | Valores | Classificação | R | Ordem |
| --- | --- | --- | --- | --- | --- | --- | --- |
| caso1 | python | energia | 16-32-64 | 0.229467, 0.226992, 0.22667 | monotônica | 0.1298 | 2.946 |
| caso1 | python | enstrofia | 16-32-64 | 7.29065, 6.5758, 6.53313 | monotônica | 0.05969 | 4.066 |
| caso1 | python | variancia_chi | 16-32-64 | 0.23271, 0.225661, 0.223081 | monotônica | 0.366 | 1.45 |
| caso1 | fortran | energia | 16-32-64 | 0.229467, 0.226992, 0.22667 | monotônica | 0.1298 | 2.946 |
| caso1 | fortran | energia | 32-64-128 | 0.226992, 0.22667, 0.226586 | monotônica | 0.2617 | 1.934 |
| caso1 | fortran | enstrofia | 16-32-64 | 7.29065, 6.5758, 6.53313 | monotônica | 0.05969 | 4.066 |
| caso1 | fortran | enstrofia | 32-64-128 | 6.5758, 6.53313, 6.53084 | monotônica | 0.0536 | 4.222 |
| caso1 | fortran | variancia_chi | 16-32-64 | 0.23271, 0.225661, 0.223081 | monotônica | 0.366 | 1.45 |
| caso1 | fortran | variancia_chi | 32-64-128 | 0.225661, 0.223081, 0.222255 | monotônica | 0.3198 | 1.645 |
| caso3_01 | python | energia | 32-64-128 | 0.00514364, 0.00507914, 0.00505981 | monotônica | 0.2995 | 1.739 |
| caso3_01 | python | energia | 64-128-256 | 0.00507914, 0.00505981, 0.00505461 | monotônica | 0.2694 | 1.892 |
| caso3_01 | python | enstrofia | 32-64-128 | 0.909206, 0.915064, 0.916063 | monotônica | 0.1704 | 2.553 |
| caso3_01 | python | enstrofia | 64-128-256 | 0.915064, 0.916063, 0.916278 | monotônica | 0.2157 | 2.213 |
| caso3_01 | python | x_dipolo | 32-64-128 | 0.5625, 0.546875, 0.546875 | diferença nula | — | — |
| caso3_01 | python | x_dipolo | 64-128-256 | 0.546875, 0.546875, 0.550781 | diferença nula | — | — |
| caso3_01 | fortran | energia | 32-64-128 | 0.00514364, 0.00507914, 0.00505981 | monotônica | 0.2995 | 1.739 |
| caso3_01 | fortran | energia | 64-128-256 | 0.00507914, 0.00505981, 0.00505461 | monotônica | 0.2694 | 1.892 |
| caso3_01 | fortran | enstrofia | 32-64-128 | 0.909206, 0.915064, 0.916063 | monotônica | 0.1704 | 2.553 |
| caso3_01 | fortran | enstrofia | 64-128-256 | 0.915064, 0.916063, 0.916278 | monotônica | 0.2157 | 2.213 |
| caso3_01 | fortran | x_dipolo | 32-64-128 | 0.5625, 0.546875, 0.546875 | diferença nula | — | — |
| caso3_01 | fortran | x_dipolo | 64-128-256 | 0.546875, 0.546875, 0.550781 | diferença nula | — | — |

## Kelvin–Helmholtz: resolução e extremos do escalar

| Linguagem | N | Δy | δ/Δy | U0 Δy Re | max|ω| (t=0) | min χ | max χ | Só Fortran |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| python | 16 | 0.0625 | 0.4 | 62.5 | 20.36 | -0.1661 | 1.771 | não |
| python | 32 | 0.03125 | 0.8 | 31.25 | 26.62 | -0.2011 | 1.645 | não |
| python | 64 | 0.01562 | 1.6 | 15.62 | 29.06 | -0.06391 | 1.5 | não |
| fortran | 16 | 0.0625 | 0.4 | 62.5 | 20.36 | -0.1661 | 1.771 | não |
| fortran | 32 | 0.03125 | 0.8 | 31.25 | 26.62 | -0.2011 | 1.645 | não |
| fortran | 64 | 0.01562 | 1.6 | 15.62 | 29.06 | -0.06391 | 1.5 | não |
| fortran | 128 | 0.007812 | 3.2 | 7.812 | 29.76 | 1.410e-09 | 1.5 | sim |

δ = 2Rj/Pj = 0.025; pico de |ω| do campo contínuo antes da projeção: (1 + Ax) U0 Pj/(4Rj) = 30.

## Python × Fortran

| N | Dif. rel. máx. dos campos | Menor erro rel. L2 | Razão |
| --- | --- | --- | --- |
| 16 | 8.531e-14 | 0.00256 | 3.332e-11 |
| 32 | 5.301e-14 | 6.419e-04 | 8.258e-11 |
| 64 | 2.543e-14 | 1.606e-04 | 1.583e-10 |
| 128 | 1.525e-14 | 4.015e-05 | 3.799e-10 |
| 256 | 1.665e-14 | 1.004e-05 | 1.659e-09 |

Diferença relativa máxima entre os erros de Taylor–Green: L1 1.331e-11, L2 1.543e-11, L∞ 3.296e-11; maior diferença absoluta entre ordens: 1.205e-07; diferença relativa máxima entre as normas das diferenças dos casos: 2.172e-13; campos de Taylor–Green bit a bit iguais: 0 de 60.

| Caso | N | Dif. rel. máx. | L = 64NGε | G extrapolado | Equivalente |
| --- | --- | --- | --- | --- | --- |
| caso1 | 16 | 3.434e-14 | 5.540e-10 | sim | sim |
| caso1 | 32 | 2.479e-14 | 5.540e-10 | sim | sim |
| caso1 | 64 | 1.567e-14 | 5.540e-10 | não | sim |
| caso3_01 | 32 | 1.324e-14 | 3.888e-10 | sim | sim |
| caso3_01 | 64 | 7.627e-15 | 3.888e-10 | não | sim |
| caso3_01 | 128 | 8.114e-15 | 3.888e-10 | sim | sim |
| caso3_01 | 256 | 1.037e-14 | 3.888e-10 | sim | sim |
