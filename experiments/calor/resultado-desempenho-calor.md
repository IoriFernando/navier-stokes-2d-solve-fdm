# Desempenho dos experimentos de calor

**Ambiente:** Windows 11 (build 26100), Intel Xeon E5-2640 v3 a 2,60 GHz, 16 processadores lógicos visíveis, Python 3.12.10 e NumPy 2.2.6. Protocolo com aquecimento e sete medições em ordem alternada por método, no mesmo processo.

```powershell
python -B -m experiments.calor.compara_calor
```

## Euler explícito e ADI até o equilíbrio

[DECISÃO DE IMPLEMENTAÇÃO] Para a malha periódica $20\times50$, usar a mesma condição inicial, fonte e alvo $\|f+\Delta_hu\|_\infty\leq10^{-5}$, com limite de 1000 passos. Os passos são $1/2050$ para Euler e $2/41$ para ADI. Medir a preparação, os avanços e as avaliações do resíduo. O cálculo dos erros finais e a impressão ficam fora do intervalo medido. [[docs/monografia/etapas/05-adi-helmholtz#5.7 — Experimento de comparação|Critérios da 5.7]]

[RESULTADO EXPERIMENTAL] O registro original da microetapa 5.7, em 2026-12-07, produziu os valores abaixo. A razão das medianas de Euler explícito e ADI foi $11{,}815458$.

| Método | Passos | Tempo simulado | Resíduo final $L_\infty$ |
| --- | ---: | ---: | ---: |
| Euler explícito | 637 | `3.107317073171e-01` | `9.954521111410e-06` |
| ADI | 4 | `1.951219512195e-01` | `1.945148973448e-06` |

| Método | $L_2$ normalizado discreto | $L_\infty$ discreto | $L_2$ normalizado contínuo | $L_\infty$ contínuo |
| --- | ---: | ---: | ---: | ---: |
| Euler explícito | `1.017538850473e-07` | `2.031061940855e-07` | `3.433911697920e-03` | `6.854271315172e-03` |
| ADI | `1.988307082824e-08` | `3.968767270379e-08` | `3.433993568734e-03` | `6.854434733695e-03` |

| Método | Mediana (s) | Mínimo (s) | Máximo (s) |
| --- | ---: | ---: | ---: |
| Euler explícito | 0,1398584 | 0,1166333 | 0,2164027 |
| ADI | 0,0118369 | 0,0106008 | 0,0236241 |

Amostras em segundos, na ordem de coleta de cada método.

- **Euler explícito** — `0.216402700`, `0.143852600`, `0.140461800`, `0.119706300`, `0.120343600`, `0.116633300`, `0.139858400`.
- **ADI** — `0.023624100`, `0.013367400`, `0.013170600`, `0.010849300`, `0.010600800`, `0.011836900`, `0.011258800`.

[RESULTADO EXPERIMENTAL] Na revisão pós-auditoria, com o ADI em lote, Euler explícito e ADI atingiram o alvo nos mesmos 637 e quatro passos. Os resíduos finais foram $9{,}95452\times10^{-6}$ e $1{,}94515\times10^{-6}$. As medianas medidas foram 160,0963 ms e 3,7921 ms, com razão de 42,2184 nessa execução.

## Varreduras por sistema e em lote

[DECISÃO DE IMPLEMENTAÇÃO] Usar $\kappa=1/4$, $\delta t=50/(\Delta x^{-2}+\Delta y^{-2})$ e um lado direito determinístico por malha, gerado com semente 186. A preparação é comum e fica fora da medição. Medir as duas varreduras, com uma execução de aquecimento e sete medições em ordem alternada por configuração.

| Malha | Mediana por sistema (ms) | Mediana em lote (ms) | Razão | Diferença máxima |
| --- | ---: | ---: | ---: | ---: |
| $20\times50$ | 4,1292 | 0,6666 | 6,1944 | 0 |
| $40\times100$ | 12,8501 | 1,1969 | 10,7362 | 0 |
| $80\times200$ | 46,7283 | 2,4933 | 18,7415 | 0 |

As faixas observadas por sistema e em lote foram, respectivamente, 4,0074–4,7376 e 0,6276–0,6845 ms em $20\times50$, 12,7968–13,2511 e 1,1779–1,2322 ms em $40\times100$, e 40,7880–47,0345 e 1,9395–2,8412 ms em $80\times200$. As razões caracterizam o custo das varreduras neste ambiente.

[INTERPRETAÇÃO] Os tempos até o alvo e os tempos das varreduras medem trechos distintos do cálculo. As razões caracterizam as configurações e o ambiente de cada ensaio. A [[experiments/calor/resultado-calor-implicito|validação do ADI]] reúne os resultados de precisão e refinamento.
