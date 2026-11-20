# Refinamento da equação do calor por Euler explícito

[FONTE] Caso periódico do Exercício 12.2 em Danaila, Joly, Kaber e Postel, *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB* (2007), capítulo 12, seção 12.8.2, pp. 271–273.

[DECISÃO DE IMPLEMENTAÇÃO] Os critérios de aceite foram registrados antes do script na [[docs/monografia/etapas/04-equacao-do-calor#4.6 — Refinamento de malha: critérios definidos antes do experimento|nota da microetapa 4.6]]. As três malhas têm $N_x\times N_y$ pontos periódicos independentes no domínio $[0,1)\times[0,2)$. Em cada malha, usar $u^0=0$, $f=5\pi^2\sin(2\pi x)\cos(\pi y)$, $c_{\mathrm{fl}}=1$ e o primeiro passo $n$ com $t_n=n\Delta t\geq0{,}05$. A referência é $u(t_n,x,y)=(1-e^{-5\pi^2t_n})\sin(2\pi x)\cos(\pi y)$. Os erros $L_2$ normalizado e $L_\infty$ seguem a seção 3.8 da metodologia.

[RESULTADO EXPERIMENTAL] Em 2026-11-19, com Python 3.10.11 e NumPy 2.2.6, os seguintes comandos foram executados na raiz do repositório:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.calor.refina_calor_explicit
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
```

[RESULTADO EXPERIMENTAL] O script produziu:

```text
Nx Ny passos dt tempo L2_normalizado Linf erro_discreto atualizacoes p_L2 p_Linf
20 50 103 4.878048780488e-04 5.024390243902e-02 3.691192720144e-03 7.367817988967e-03 6.661338147751e-16 103000 - -
40 100 410 1.219512195122e-04 5.000000000000e-02 9.197194068265e-04 1.838531161638e-03 1.776356839400e-15 1640000 2.004821376 2.002683793
80 200 1640 3.048780487805e-05 5.000000000000e-02 2.297310025458e-04 4.594053224043e-04 3.330669073875e-15 26240000 2.001248219 2.000714153
```

[RESULTADO EXPERIMENTAL] A suíte terminou com `Ran 30 tests` e `OK`. Os erros foram positivos, finitos e estritamente decrescentes. Todas as ordens ficaram acima do limite $p\geq1{,}8$; o maior erro contra a amplitude discreta foi $3{,}330669073875\times10^{-15}$, abaixo de $10^{-10}$.

[INTERPRETAÇÃO] A redução aproximadamente quadrática é compatível com a ordem global prevista para este modo suave, com $\Delta t\propto h^2$. Ela combina o erro temporal de Euler e o erro espacial do Laplaciano. O número de células cresce de 1000 para 4000 e 16000, enquanto os passos crescem de 103 para 410 e 1640. O indicador de custo $N_xN_yn$ cresce de 103000 para 1640000 e 26240000 atualizações, aproximadamente 16 vezes por refinamento. Não houve medição de tempo de parede ou memória; esses valores não são medições de desempenho Python–Fortran.
