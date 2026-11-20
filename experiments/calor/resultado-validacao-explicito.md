# Validação do calor periódico por Euler explícito — etapa 4.5

[FONTE] Caso do Exercício 12.2 de Danaila et al. (2007, capítulo 12, seção 12.8.2, pp. 271–273). A formulação, a solução analítica e os critérios definidos antes da execução estão na [[docs/monografia/etapas/04-equacao-do-calor|nota da etapa 4]].

## Configuração e critérios

[DECISÃO DE IMPLEMENTAÇÃO] Domínio $[0,1)\times[0,2)$, malha com $N_x=20$ e $N_y=50$ pontos periódicos independentes, $\Delta x=0{,}05$, $\Delta y=0{,}04$, $c_{\mathrm{fl}}=1$, $\Delta t=1/2050$, $u^0=0$ e $f=5\pi^2\sin(2\pi x)\cos(\pi y)$. O campo ocupa $(x_i^c,y_j^m)$.

[DECISÃO DE IMPLEMENTAÇÃO] Parar quando $\varepsilon_n=[\Delta x\Delta y\sum(u^{n+1}-u^n)^2]^{1/2}<10^{-6}$, em no máximo 1000 passos. Comparar o passo 100 com $u(t_{100},x,y)=(1-e^{-5\pi^2t_{100}})\sin(2\pi x)\cos(\pi y)$ e a solução final com $u_{\mathrm{ex}}=\sin(2\pi x)\cos(\pi y)$. Para ambos, exigir $L_2\leq0{,}005$ e $L_\infty\leq0{,}01$, com $L_2$ discreto normalizado (RMS). Exigir ainda média final de módulo $\leq10^{-12}$ e a suíte Python aprovada. Os limites foram justificados na nota antes da execução.

**Ambiente:** Python 3.10.11; NumPy 2.2.6.

**Comandos na raiz do repositório:**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -B -m experiments.calor.valida_calor_explicit
```

## Resultados observados em 2026-11-19

[RESULTADO EXPERIMENTAL] Os 30 testes da suíte terminaram com `OK`. O script encerrou no passo 404, com tempo **simulado** $t=0{,}1970731707317$ e $\varepsilon_n=9{,}903155100330\times10^{-7}$. O passo usado foi $4{,}878048780488\times10^{-4}$.

| Comparação | $L_2$ normalizado | $L_\infty$ | Critério |
| --- | ---: | ---: | --- |
| Passo 100 × solução transiente contínua | $3{,}693499927745\times10^{-3}$ | $7{,}372423298675\times10^{-3}$ | Atendido. |
| Passo 404 × solução estacionária contínua | $3{,}405423988968\times10^{-3}$ | $6{,}797408325241\times10^{-3}$ | Atendido. |
| Passo 404 × equilíbrio da equação discreta | $2{,}858946283694\times10^{-5}$ | $5{,}706609612544\times10^{-5}$ | Informativo. |

[RESULTADO EXPERIMENTAL] A média espacial final foi $-5{,}773159728051\times10^{-18}$, dentro do limite definido. Não foi medido tempo de execução em relógio nem custo computacional nesta microetapa.

[INTERPRETAÇÃO] O critério de parada confirma que a mudança entre passos ficou pequena, enquanto os erros contra a solução contínua continuam da ordem de $10^{-3}$ a $10^{-2}$ nesta malha. A diferença muito menor para o equilíbrio discreto mostra que a solução final está perto do equilíbrio do esquema, mas mantém o viés espacial previsto pela discretização. Estes valores descrevem apenas o caso executado; o refinamento e a análise do custo pertencem à microetapa 4.6.
