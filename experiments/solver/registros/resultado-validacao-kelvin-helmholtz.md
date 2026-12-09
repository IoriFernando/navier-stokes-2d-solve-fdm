# Microetapa 9.3 — Condição inicial de Kelvin–Helmholtz

## Configuração e método

[FONTE] O perfil do jato e a perturbação longitudinal seguem as equações 12.62–12.64 do capítulo 12 de Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*.

[DECISÃO DE IMPLEMENTAÇÃO] Os 65 pontos primários por direção do caso de referência são representados por 64 células periódicas independentes em cada direção. A condição original é amostrada nas faces de `u` e `v`. Uma projeção inicial resolve $\Delta_h\psi=D_h\mathbf{u}^*$ por FFT2 e corrige as velocidades com $G_h\psi$. Essa projeção é uma adaptação metodológica do TCC; não usa passo temporal nem atualiza a pressão.

Parâmetros comuns: $L_x=2$, $L_y=1$, $N_x=N_y=64$, $U_0=1$, $P_j=20$, $R_j=0{,}25$, $A_x=0{,}5$. Os comprimentos de onda são $\lambda_x=1$ (caso 1) e $0{,}5$ (caso 2). $Re$ e CFL só serão usados na integração temporal posterior.

## Execução

Na raiz do repositório, com o Python do ambiente virtual:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -p test_initial_conditions.py -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -p test_initial_projection.py -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.validacao.valida_kelvin_helmholtz
```

[RESULTADO EXPERIMENTAL] No ambiente `.venv` com Python 3.10.11 e NumPy 2.2.6, a suíte anterior aprovou 173 testes. As duas suítes novas aprovaram 8 e 6 testes, respectivamente. A suíte completa aprovou 187 testes, com zero reprovações, nesta execução. A tentativa com o Python global não executou os testes por ausência de NumPy; os números abaixo usam `.venv`.

| Métrica | Caso 1 | Caso 2 |
| --- | ---: | ---: |
| Dimensão dos campos | 64 × 64 | 64 × 64 |
| $\Delta x$ | 0,03125 | 0,03125 |
| $\Delta y$ | 0,015625 | 0,015625 |
| $\lambda_x$ | 1,0 | 0,5 |
| Mínimo de $u^*$ | 1,925370973765439 × 10⁻⁹ | 1,925370973765439 × 10⁻⁹ |
| Máximo de $u^*$ | 1,499999994223887 | 1,499999994223887 |
| $\|D_h\mathbf u^*\|_\infty$ | 3,121445140238176 | 6,122934894263604 |
| $\|D_h\mathbf u_0\|_\infty$ | 1,4921397450962104 × 10⁻¹³ | 1,7053025658242404 × 10⁻¹³ |
| $\|v_0\|_\infty$ | 0,20361580748017882 | 0,2002230661670199 |
| Média de $u^*$ | 0,5 | 0,5 |
| Média de $u_0$ | 0,5 | 0,5 |
| $\|D_h\mathbf u_0\|_\infty<10^{-12}$ | Sim | Sim |

[INTERPRETAÇÃO] A divergência original é compatível com a diferença progressiva discreta em $x$. A projeção impõe a continuidade discreta dentro do limite fixado e preserva a média horizontal. O perfil hiperbólico iguala os valores nas bordas transversais; sua extensão periódica tem uma pequena descontinuidade de derivada na junção. Estes resultados não avaliam a evolução temporal da instabilidade.
