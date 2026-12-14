# Etapa 4 — equação do calor bidimensional

**Estado:** microetapas 4.1–4.6 concluídas nos casos registrados; etapa 4 validada nesses casos.

**Roteiro:** [[docs/roteiro-de-desenvolvimento#4. ROADMAP DE IMPLEMENTAÇÃO (MICROETAPAS)|etapa 4]]

**Dependência validada:** [[docs/monografia/etapas/03-malha-e-operadores|malha e operadores periódicos da etapa 3]]

A explicação teórica consolidada está nas seções [[docs/monografia/capitulos/cap2/2.4-discretizacao-espacial-e-temporal|2.4]] e [[docs/monografia/capitulos/cap2/2.7-estabilidade-e-condicao-cfl|2.7]] do Capítulo 2. Esta nota preserva a sequência das decisões, os critérios definidos antes do código e as evidências de cada microetapa.

## 4.1 — Fundamentos do problema

[FONTE] Danaila, Joly, Kaber e Postel, *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB* (2007), capítulo 12, seção 12.8.2, pp. 271–273, apresentam a equação do calor bidimensional com fonte e contorno periódico, a solução estacionária conhecida e o Exercício 12.2. As equações (12.72)–(12.75) definem o problema e a solução de referência. O texto propõe Euler explícito e um critério de parada nas equações (12.76)–(12.79); sua discretização e estabilidade pertencem às microetapas 4.2 e 4.3.

[DECISÃO DE IMPLEMENTAÇÃO] Nesta etapa, $u$ denota apenas o campo escalar do problema do calor; não representa a componente horizontal da velocidade do futuro solver de Navier–Stokes. Considerar, para $t\geq0$, o domínio periódico $\Omega=[0,1)\times[0,2)$ e o problema

$$
\frac{\partial u}{\partial t}=\Delta u+f(x,y),\qquad
u(0,x,y)=0,\qquad
f(x,y)=5\pi^2\sin(2\pi x)\cos(\pi y).
$$

[DECISÃO DE IMPLEMENTAÇÃO] As condições periódicas identificam $x=1$ com $x=0$ e $y=2$ com $y=0$: $u(t,x+1,y)=u(t,x,y)$ e $u(t,x,y+2)=u(t,x,y)$. Os intervalos semiabertos expressam a convenção dos arrays de [[docs/monografia/capitulos/cap3/3.2-malha-e-condicoes-de-contorno|metodologia 3.2]]; a descrição contínua fechada do livro representa o mesmo domínio periódico, incluindo os extremos identificados.

[DERIVAÇÃO] Seja $g(x,y)=\sin(2\pi x)\cos(\pi y)$. Como $\partial_{xx}g=-4\pi^2g$ e $\partial_{yy}g=-\pi^2g$, segue que $\Delta g=-5\pi^2g$ e $f=-\Delta g$. Portanto,

$$
u_{\mathrm{ex}}(x,y)=g(x,y)=\sin(2\pi x)\cos(\pi y)
$$

é uma solução estacionária da equação $-\Delta u=f$. Sua periodicidade é compatível com ambos os lados do domínio.

[DERIVAÇÃO] A condição inicial nula permite ainda uma referência analítica para qualquer tempo. Substituindo $u(t,x,y)=A(t)g(x,y)$ na equação do calor, obtemos $A'(t)=5\pi^2[1-A(t)]$, com $A(0)=0$. Logo,

$$
u(t,x,y)=\bigl(1-e^{-5\pi^2t}\bigr)\sin(2\pi x)\cos(\pi y),
\qquad \lim_{t\to\infty}u(t,x,y)=u_{\mathrm{ex}}(x,y).
$$

[DERIVAÇÃO] No domínio periódico, uma constante pode ser somada a qualquer solução estacionária de $-\Delta u=f$. Neste caso, a média espacial de $f$ é zero; integrar a equação no domínio mostra que a média de $u$ permanece igual à média inicial, também zero. Essa condição fixa a constante da solução estacionária alcançada a partir de $u(0,x,y)=0$.

[INTERPRETAÇÃO] A referência dependente do tempo permite medir erro de evolução antes do equilíbrio. Já a comparação com $u_{\mathrm{ex}}$ mede a aproximação do estado estacionário. Uma diferença pequena entre duas iterações, por si só, não garante erro pequeno em relação à solução analítica; essa distinção é quantificada na microetapa 4.5.

## Convenção de malha do Exercício 12.2

[FONTE] O Exercício 12.2 da seção 12.8.2 especifica $L_x=1$, $L_y=2$, $n_x=21$, $n_y=51$ e $c_{\mathrm{fl}}=1$. A relação entre malha com extremos duplicados e pontos periódicos independentes segue a convenção descrita na [[docs/monografia/capitulos/cap3/3.2-malha-e-condicoes-de-contorno|metodologia 3.2]].

[DECISÃO DE IMPLEMENTAÇÃO] Na notação do código existente, esses parâmetros correspondem a $N_x=20$ e $N_y=50$ posições periódicas independentes, com $\Delta x=1/20$ e $\Delta y=2/50$. O valor de $\delta t$ e a condição de estabilidade estão derivados na microetapa 4.3; $c_{\mathrm{fl}}=1$ é um parâmetro do exercício, não um resultado experimental desta etapa.

[FONTE] Na equação (12.77), Danaila et al. amostram esse campo escalar nas posições $(x^c,y^m)$. Essa é a posição chamada `u` pela malha escalonada da etapa 3, embora aqui o campo represente temperatura e não velocidade. A correspondência será usada na discretização da microetapa 4.2.

## Checkpoint da microetapa 4.1

- **STATUS:** concluída como fundamentação teórica; etapa 4 ainda parcial.
- **IMPLEMENTADO:** nenhuma rotina numérica nova.
- **VALIDADO:** a identidade analítica $-\Delta u_{\mathrm{ex}}=f$, a condição inicial e a periodicidade foram conferidas por derivação.
- **EVIDÊNCIAS:** equações e fonte identificadas nesta nota; não há resultados numéricos da etapa 4.
- **METODOLOGIA:** problema e domínio descritos na seção 3.1; as escolhas de discretização e validação serão registradas nas seções 3.3, 3.6 e 3.8.
- **DECISÕES:** campo escalar $u$, domínio periódico semiaberto, condição inicial nula e referência analítica transiente e estacionária.
- **PENDÊNCIAS:** derivar o esquema de Euler explícito, o limite de estabilidade, as métricas e os critérios de aceite antes do código.
- **PRÓXIMO PASSO:** microetapa 4.2 — discretização temporal e pseudocódigo.

## 4.2 — Discretização por Euler explícito

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.8.2, pp. 272–273, equações (12.76)–(12.77)) avançam a equação do calor por Euler explícito e aproximam o Laplaciano por diferenças centrais com vizinhos periódicos. A derivação a seguir usa a convenção de índices da [[docs/monografia/capitulos/cap3/3.2-malha-e-condicoes-de-contorno|metodologia 3.2]].

[DERIVAÇÃO] Escrever $t_n=n\delta t$ e $u^n_{i,j}\approx u(t_n,x_i^c,y_j^m)$. A expansão de Taylor no tempo fornece, para uma solução suficientemente suave,

$$
u(t_n+\delta t,x_i^c,y_j^m)
=u(t_n,x_i^c,y_j^m)
+\delta t\,\partial_tu(t_n,x_i^c,y_j^m)+O(\delta t^2).
$$

[DERIVAÇÃO] Substituir $\partial_tu=\Delta u+f$ e aproximar $\Delta u$ pelo operador já definido na etapa 3 produz a atualização

$$
\boxed{u^{n+1}_{i,j}=u^n_{i,j}+\delta t\bigl[(\Delta_hu^n)_{i,j}+f_{i,j}\bigr]},
\qquad u^0_{i,j}=0.
$$

[DERIVAÇÃO] Para $i=0,\ldots,N_x-1$ e $j=0,\ldots,N_y-1$, o Laplaciano é

$$
(\Delta_hu^n)_{i,j}=
\frac{u^n_{i+1,j}-2u^n_{i,j}+u^n_{i-1,j}}{\Delta x^2}
+\frac{u^n_{i,j+1}-2u^n_{i,j}+u^n_{i,j-1}}{\Delta y^2},
$$

com índices $i\pm1$ e $j\pm1$ tomados módulo $N_x$ e $N_y$. A fonte fixa é $f_{i,j}=5\pi^2\sin(2\pi x_i^c)\cos(\pi y_j^m)$. Todos os termos do lado direito usam o estado $u^n$; o array $u^{n+1}$ é formado antes de substituir o estado anterior.

[DERIVAÇÃO] A diferença temporal progressiva tem erro $O(\delta t)$ ao aproximar $\partial_tu$, e o Laplaciano central tem erro $O(\Delta x^2+\Delta y^2)$ para a solução suave deste problema. Portanto, a equação discreta tem erro de truncamento $O(\delta t+\Delta x^2+\Delta y^2)$. Essa ordem local de consistência não estabelece a estabilidade nem a ordem observada da solução numérica; ambas exigem análise e medição próprias.

### Correspondência com o código previsto

[DECISÃO DE IMPLEMENTAÇÃO] `create_grid(1, 2, 20, 50)` fornece $x^c$, $y^m$, $\Delta x$ e $\Delta y$. O campo escalar $u^n$ e a fonte têm forma $(20,50)$, com $x$ no eixo 0 e $y$ no eixo 1. A função `laplacian(u, grid)` de `src/python/operators.py` realiza exatamente $\Delta_hu^n$ com os vizinhos periódicos. A futura rotina em `heat_explicit.py` deverá apenas montar a fonte e aplicar a atualização temporal; `operators.py` não precisa ser alterado para este passo.

### Pseudocódigo de um avanço com número de passos definido

```text
grid ← create_grid(1, 2, 20, 50)
x, y ← grid["u"]                   # posições (x^c, y^m)
f[i,j] ← 5π² sin(2π x[i]) cos(π y[j])
u ← zeros(20, 50)
δt ← c_fl / [2 (1/Δx² + 1/Δy²)]   # 0 < c_fl ≤ 1
para n = 0, ..., numero_de_passos - 1:
    lap ← laplacian(u, grid)
    u_novo ← u + δt (lap + f)
    u ← u_novo
```

[DECISÃO DE IMPLEMENTAÇÃO] O pseudocódigo descreve apenas a atualização. A microetapa 4.3 fixa $\delta t$; a microetapa 4.5 define a parada por $\varepsilon_n$ e compara o resultado com as soluções analíticas. Nesta microetapa 4.2 ainda não havia valores de erro ou tempo.

## Checkpoint da microetapa 4.2

- **STATUS:** concluída como formulação e pseudocódigo; etapa 4 ainda parcial.
- **IMPLEMENTADO:** nenhuma rotina numérica nova.
- **VALIDADO:** a atualização decorre da equação do calor e usa o Laplaciano periódico previamente validado; não houve execução temporal.
- **EVIDÊNCIAS:** derivação, fórmula discreta e correspondência com `grid.py` e `operators.py` nesta nota.
- **METODOLOGIA:** seção 3.3 para a formulação discretizada; seção 3.4 será completada após a implementação Python.
- **DECISÕES:** Euler explícito, fonte amostrada em $(x^c,y^m)$, atualização simultânea de todos os pontos.
- **PENDÊNCIAS:** derivar e fixar o limite de estabilidade, os valores de $\delta t$, as métricas e os critérios de aceite antes do código.
- **PRÓXIMO PASSO:** microetapa 4.3 — estabilidade e cálculo de $\delta t$.

## 4.3 — Estabilidade e cálculo do passo de tempo

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.8.2, p. 272, equação (12.79)) estabelecem para o Euler explícito da equação do calor bidimensional a condição $\delta t(1/\Delta x^2+1/\Delta y^2)=c_{\mathrm{fl}}/2$, com $c_{\mathrm{fl}}\leq1$. O Exercício 12.2 adota $c_{\mathrm{fl}}=1$. A análise abaixo explicita por que essa restrição se aplica ao Laplaciano periódico usado no projeto.

[DERIVAÇÃO] A fonte fixa se cancela ao comparar duas soluções discretas, de modo que a estabilidade é determinada pela evolução de uma perturbação $v^n$. Para um modo periódico $v^n_{i,j}=G^n e^{\mathrm{i}(i\theta_x+j\theta_y)}$, o Laplaciano discreto da microetapa 4.2 multiplica o modo por

$$
-4\left(\frac{\sin^2(\theta_x/2)}{\Delta x^2}
+\frac{\sin^2(\theta_y/2)}{\Delta y^2}\right).
$$

[DERIVAÇÃO] A atualização de Euler explícito tem, portanto, fator de amplificação

$$
G(\theta_x,\theta_y)=1-4\delta t\left(
\frac{\sin^2(\theta_x/2)}{\Delta x^2}
+\frac{\sin^2(\theta_y/2)}{\Delta y^2}\right).
$$

[DERIVAÇÃO] Para $\delta t>0$, já temos $G\leq1$. Exigir $G\geq-1$ para todos os modos e usar $\sin^2\leq1$ fornece

$$
\boxed{\delta t\left(\frac{1}{\Delta x^2}+\frac{1}{\Delta y^2}\right)\leq\frac12},
\qquad
\boxed{\delta t=\frac{c_{\mathrm{fl}}}{2(1/\Delta x^2+1/\Delta y^2)}},
\quad 0<c_{\mathrm{fl}}\leq1.
$$

[DERIVAÇÃO] Os valores do Exercício 12.2, convertidos para as posições independentes da malha do projeto, são $N_x=20$, $N_y=50$, $\Delta x=1/20=0{,}05$ e $\Delta y=2/50=0{,}04$. Logo, $1/\Delta x^2=400$, $1/\Delta y^2=625$ e

$$
\boxed{\delta t=\frac{1}{2(400+625)}=\frac1{2050}
\approx 0{,}000487804878},\qquad c_{\mathrm{fl}}=1.
$$

[INTERPRETAÇÃO] Como $N_x$ e $N_y$ são pares, a malha admite o modo de maior frequência com $\theta_x=\theta_y=\pi$. Nele, $c_{\mathrm{fl}}=1$ dá $G=-1$: a perturbação troca de sinal a cada passo e não é amortecida. O esquema fica no limite de estabilidade para esse modo. Valores $0<c_{\mathrm{fl}}<1$ dão margem estrita; por exemplo, $c_{\mathrm{fl}}=0{,}8$ resulta em $\delta t=0{,}000390243902439$. O caso principal conserva $c_{\mathrm{fl}}=1$ para reproduzir o Exercício 12.2; a margem pode ser usada em uma verificação adicional.

[DECISÃO DE IMPLEMENTAÇÃO] Calcular um único $\delta t$ a partir dos espaçamentos da malha e de $c_{\mathrm{fl}}$, antes do laço temporal, e mantê-lo constante. O teste de estabilidade deverá verificar que $\delta t>0$ e $\delta t(1/\Delta x^2+1/\Delta y^2)\leq1/2$ nos parâmetros usados. Isso é um critério sobre o passo escolhido, não uma medição de erro da solução. Antes do código da microetapa 4.4, registrar também os critérios de erro e parada contra as referências analíticas da microetapa 4.1.

## Checkpoint da microetapa 4.3

- **STATUS:** concluída como análise teórica e cálculo do passo; etapa 4 ainda parcial.
- **IMPLEMENTADO:** nenhuma rotina numérica nova.
- **VALIDADO:** substituição de $\Delta x=0{,}05$ e $\Delta y=0{,}04$ na condição de estabilidade; $\delta t=1/2050$ para $c_{\mathrm{fl}}=1$.
- **EVIDÊNCIAS:** fator de amplificação, desigualdade e cálculo aritmético nesta nota; não houve execução do solver do calor.
- **METODOLOGIA:** condição e parâmetros registrados na seção 3.3; fundamento de estabilidade na seção 2.7.
- **DECISÕES:** caso principal com $c_{\mathrm{fl}}=1$ conforme o exercício; passo constante; registrar o caráter limítrofe desse valor.
- **PENDÊNCIAS:** critérios quantitativos de erro e parada, implementação Python e validação numérica.
- **PRÓXIMO PASSO:** microetapa 4.4 — definir os critérios numéricos antes do código e implementar Euler explícito em Python.

## 4.4 — Implementação Python: critérios definidos antes do código

[DECISÃO DE IMPLEMENTAÇÃO] Criar `src/python/heat_explicit.py` com uma função para calcular $\delta t$ a partir de $c_{\mathrm{fl}}$ e uma função para realizar um passo $u^{n+1}=u^n+\delta t(\Delta_hu^n+f)$. Receber campo, fonte e malha por parâmetros; manter a fonte e a condição inicial do Exercício 12.2 nos testes e experimentos. Reutilizar `laplacian` sem alterar `operators.py`. A validação completa do estado estacionário e os registros de erros pertencem à microetapa 4.5.

[DERIVAÇÃO] No domínio do exercício, o campo $g_{i,j}=\sin(2\pi x_i^c)\cos(\pi y_j^m)$ é um autovetor do Laplaciano discreto: $(\Delta_hg)_{i,j}=-\lambda_hg_{i,j}$, com

$$
\lambda_h=\frac{4\sin^2(\pi/N_x)}{\Delta x^2}
+\frac{4\sin^2(\pi/N_y)}{\Delta y^2}.
$$

[DERIVAÇÃO] Como $f=5\pi^2g$ e $u^0=0$, após $n$ passos a amplitude discreta prevista é

$$
u^n_{i,j}=A_n g_{i,j},\qquad
A_n=\frac{5\pi^2}{\lambda_h}
\left[1-(1-\delta t\lambda_h)^n\right].
$$

[DECISÃO DE IMPLEMENTAÇÃO] Critérios de aceite da rotina isolada, fixados antes de escrevê-la: (1) com $N_x=20$, $N_y=50$ e $c_{\mathrm{fl}}=1$, obter $|\delta t-1/2050|\leq10^{-15}$ e satisfazer $\delta t(1/\Delta x^2+1/\Delta y^2)\leq1/2$; (2) partindo de $u^0=0$, obter $\|u^1-\delta t f\|_\infty\leq10^{-12}$; (3) após dez passos, obter $\|u^{10}-A_{10}g\|_\infty\leq10^{-12}$; (4) preservar os arrays de entrada; (5) rejeitar campo ou fonte de forma incompatível, valores não finitos, $c_{\mathrm{fl}}\notin(0,1]$ e $\delta t$ fora do limite estável; (6) manter aprovados os testes anteriores. As tolerâncias de $10^{-12}$ verificam identidades do mesmo problema em dupla precisão, não representam o erro permitido em relação à solução contínua. Este último será definido e medido na microetapa 4.5.

[DECISÃO DE IMPLEMENTAÇÃO] `stable_time_step(grid, cfl)` implementa a fórmula da microetapa 4.3. `heat_step(u, source, grid, dt)` recebe o campo e a fonte, verifica forma, finitude e passo estável, e retorna um novo array em `float64` com a atualização de Euler explícito. A fonte do Exercício 12.2 é montada no teste; não há leitura de arquivo nem impressão no módulo numérico. O módulo `operators.py` foi reutilizado sem alteração.

[RESULTADO EXPERIMENTAL] Em 2026-11-19, com Python 3.10.11 e NumPy 2.2.6, foram executados na raiz do repositório:

```powershell
.\.venv\Scripts\python.exe -B -m unittest tests.test_heat_explicit -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
```

[RESULTADO EXPERIMENTAL] Os quatro testes isolados da microetapa 4.4 e os 30 testes da suíte completa terminaram com `OK`. Foram aprovadas a igualdade do passo com $1/2050$ dentro de $10^{-15}$, a primeira atualização, a comparação após dez passos com $A_{10}g$ dentro de $10^{-12}$, a preservação das entradas e a rejeição das entradas inválidas especificadas acima. Esses testes não medem ainda o erro em relação à solução contínua nem a aproximação do estado estacionário.

## Checkpoint da microetapa 4.4

- **STATUS:** concluída para a rotina isolada; etapa 4 ainda parcial.
- **IMPLEMENTADO:** cálculo do passo estável e atualização de Euler explícito em `src/python/heat_explicit.py`.
- **VALIDADO:** quatro testes novos e 30 testes totais aprovados, incluindo comparação com a amplitude discreta após dez passos.
- **EVIDÊNCIAS:** `tests/test_heat_explicit.py`, comandos e resultados registrados nesta nota; experimento de evolução longa ainda pendente.
- **METODOLOGIA:** seções 3.3, 3.4 e 3.6.
- **DECISÕES:** `float64`, fonte fornecida por parâmetro, sem alteração de `operators.py` e entradas preservadas.
- **PENDÊNCIAS:** definir parada e erro contínuo, executar até o estado estacionário, registrar $L_2$, $L_\infty$, tempo e passos.
- **PRÓXIMO PASSO:** microetapa 4.5 — validação numérica contra as soluções transiente e estacionária.

## 4.5 — Validação numérica: critérios definidos antes do experimento

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.8.2, p. 272, equação (12.78)) propõem parar o avanço quando $\varepsilon_n=\|u^{n+1}-u^n\|_2<10^{-6}$, usando a norma espacial baseada na integral de $|u^{n+1}-u^n|^2$. Para a malha uniforme periódica, aproximar essa integral por $\Delta x\Delta y$ vezes a soma nos pontos distintos.

[DECISÃO DE IMPLEMENTAÇÃO] Reproduzir o Exercício 12.2 com $L_x=1$, $L_y=2$, $N_x=20$, $N_y=50$, $c_{\mathrm{fl}}=1$, $\delta t=1/2050$, $u^0=0$ e $f=5\pi^2g$. A cada passo, calcular

$$
\varepsilon_n=\left[\Delta x\Delta y\sum_{i,j}(u^{n+1}_{i,j}-u^n_{i,j})^2\right]^{1/2}.
$$

[DECISÃO DE IMPLEMENTAÇÃO] Interromper ao obter $\varepsilon_n<10^{-6}$; usar 1000 passos como limite de segurança e falhar explicitamente caso a parada não ocorra. Guardar também a solução após 100 passos para comparar com $u(t_{100},x_i^c,y_j^m)$, onde $t_{100}=100\delta t$. Na parada, comparar com $u_{\mathrm{ex}}=g$ e com o equilíbrio da equação discreta $u_h^*=(5\pi^2/\lambda_h)g$.

[DECISÃO DE IMPLEMENTAÇÃO] Para cada comparação, usar $e_{i,j}=u^n_{i,j}-u_{\mathrm{ref}}(x_i^c,y_j^m)$ e registrar $L_2=\sqrt{\sum e_{i,j}^2/(N_xN_y)}$ (RMS normalizado, conforme a metodologia 3.8) e $L_\infty=\max|e_{i,j}|$. A norma da parada é uma aproximação da integral usada pela fonte; neste domínio de área 2, ela vale $\sqrt{2}$ vezes o RMS da diferença entre passos. Registrar também $n$, $t_n=n\delta t$, $\delta t$ e $\varepsilon_n$.

[DERIVAÇÃO] A solução discreta do modo senoidal na microetapa 4.4 prevê, antes da execução, diferença de amplitude $|A_{100}-(1-e^{-5\pi^2t_{100}})|\approx0{,}007387$ no passo 100 e viés espacial estacionário $|5\pi^2/\lambda_h-1|\approx0{,}006868$. Como $|g_{i,j}|\leq1$ e seu RMS nesta malha é $0{,}5$, esses valores justificam limites de aceite $L_\infty\leq0{,}01$ e $L_2\leq0{,}005$ para as comparações transiente e estacionária. Essas estimativas são analíticas da discretização; não são resultados medidos do experimento.

[DECISÃO DE IMPLEMENTAÇÃO] Aprovar a microetapa 4.5 somente se: (1) os 30 testes existentes continuarem passando; (2) a parada ocorrer até o passo 1000 com $\varepsilon_n<10^{-6}$; (3) os erros $L_2$ e $L_\infty$ no passo 100 e na parada forem finitos e não excederem $0{,}005$ e $0{,}01$, respectivamente; (4) a média espacial do campo na parada tiver módulo $\leq10^{-12}$, compatível com a condição inicial e a fonte de média nula; e (5) as métricas e os comandos ficarem registrados em `experiments/calor/`. A diferença para $u_h^*$ será informada separadamente para mostrar o quanto ainda falta até o equilíbrio discreto.

[RESULTADO EXPERIMENTAL] Em 2026-11-19, a suíte Python teve 30 testes com `OK`. O [[experiments/calor/resultado-calor-explicito#Solução de referência|experimento reproduzível]] atingiu a parada no passo 404, com tempo simulado $0{,}1970731707317$ e $\varepsilon_n=9{,}903155100330\times10^{-7}$. No passo 100, os erros $L_2$ e $L_\infty$ frente à solução transiente foram $3{,}693499927745\times10^{-3}$ e $7{,}372423298675\times10^{-3}$. Na parada, os erros frente a $u_{\mathrm{ex}}$ foram $3{,}405423988968\times10^{-3}$ e $6{,}797408325241\times10^{-3}$. Todos os critérios de aceite foram atendidos.

[INTERPRETAÇÃO] A solução final ficou muito mais próxima do equilíbrio discreto, com $L_\infty=5{,}706609612544\times10^{-5}$, do que do estado estacionário contínuo, com $L_\infty=6{,}797408325241\times10^{-3}$. A parada por mudança entre passos e a precisão espacial são medidas distintas. O caso em uma única malha não estabelece ordem de convergência nem custo de refinamento.

## Checkpoint da microetapa 4.5

- **STATUS:** concluída no caso analítico executado; etapa 4 ainda parcial.
- **IMPLEMENTADO:** experimento de evolução e comparação analítica em `experiments/calor/valida_calor_explicit.py`.
- **VALIDADO:** parada até 1000 passos, erros abaixo dos limites, média preservada e 30 testes aprovados.
- **EVIDÊNCIAS:** [[experiments/calor/resultado-calor-explicito#Solução de referência|registro experimental]] com comandos, ambiente e métricas.
- **METODOLOGIA:** seções 3.6 e 3.8; resultados relacionados às seções 4.1 e 4.4.
- **DECISÕES:** norma integral para $\varepsilon_n$, RMS normalizado para o erro $L_2$, comparação transiente no passo 100.
- **PENDÊNCIAS:** refinar a malha, examinar erro e custo sob configurações reproduzíveis e consolidar a documentação da etapa 4.
- **PRÓXIMO PASSO:** microetapa 4.6 — refinamento de malha e documentação.

## 4.6 — Refinamento de malha: critérios definidos antes do experimento

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.8.2, pp. 271–273) fornecem o problema periódico do calor e sua solução estacionária. A solução transiente derivada na seção 2.4 e a definição da ordem observada na seção 2.8 do Capítulo 2 permitem comparar a evolução em malhas sucessivas.

[DERIVAÇÃO] Para solução suave, Euler explícito tem erro global temporal de ordem $O(\delta t)$, e o Laplaciano central tem erro espacial de ordem $O(\Delta x^2+\Delta y^2)$. Com $c_{\mathrm{fl}}=1$ fixo e ambos os espaçamentos reduzidos à metade, $\delta t$ diminui por um fator quatro. Assim, espera-se erro global $O(h^2)$ em tempo físico fixo, desde que o modo estudado seja estável. A ordem medida nesta experiência reúne os efeitos espacial e temporal: não isola a ordem do Laplaciano.

[DECISÃO DE IMPLEMENTAÇÃO] No domínio $[0,1)\times[0,2)$, executar as malhas de pontos independentes $(N_x,N_y)=(20,50),(40,100),(80,200)$, com fonte $f=5\pi^2g$, $u^0=0$ e $c_{\mathrm{fl}}=1$. Para o alvo $t_*=0{,}05$, usar $n=\lceil t_*/\delta t\rceil$ passos e comparar $u^n$ com $u(t_n)$, onde $t_n=n\delta t$; essa escolha mantém $\delta t$ estável e considera o pequeno excesso de tempo do primeiro caso. Medir $E_2=\sqrt{\sum_{i,j}(u^n_{i,j}-u(t_n,x_i^c,y_j^m))^2/(N_xN_y)}$, $E_\infty=\max_{i,j}|u^n_{i,j}-u(t_n,x_i^c,y_j^m)|$ e $p=\log_2(E_h/E_{h/2})$ em cada norma. Registrar $N_xN_y n$ atualizações de célula como indicador reproduzível de custo; o tempo de parede, se informado, será apenas uma observação do ambiente de execução.

[DECISÃO DE IMPLEMENTAÇÃO] Critérios de aceite fixados antes do script: (1) todas as simulações alcançam $t_n\geq t_*$, com $\delta t$ positivo e dentro do limite CFL; (2) $E_2$ e $E_\infty$ são positivos e finitos, diminuem estritamente em cada refinamento e dão $p\geq1{,}8$ nas duas transições; (3) a solução em cada malha coincide com a amplitude discreta $A_ng$ da seção 2.4 com erro máximo de até $10^{-10}$; (4) a suíte de testes anterior continua aprovada. O limite $p\geq1{,}8$ admite os termos de ordem superior presentes em malhas finitas e verifica a tendência esperada de segunda ordem neste caso suave.

[RESULTADO EXPERIMENTAL] Em 2026-11-19, o [[experiments/calor/resultado-calor-explicito#Refinamento|experimento de refinamento]] terminou nas três malhas e a suíte de 30 testes passou com `OK`. Para $(N_x,N_y)=(20,50),(40,100),(80,200)$, os erros $E_2$ foram $3{,}691192720144\times10^{-3}$, $9{,}197194068265\times10^{-4}$ e $2{,}297310025458\times10^{-4}$. As ordens nas duas transições foram $2{,}004821376$ e $2{,}001248219$ em $E_2$, e $2{,}002683793$ e $2{,}000714153$ em $E_\infty$. O maior desvio da amplitude discreta foi $3{,}330669073875\times10^{-15}$.

[INTERPRETAÇÃO] As ordens medidas superaram $1{,}8$ e são compatíveis com a previsão combinada $O(h^2)$ para este problema e este acoplamento de $\delta t$ à malha. O número de atualizações $N_xN_yn$ foi 103000, 1640000 e 26240000, respectivamente. Esse indicador conta trabalho lógico; não houve medição de tempo de parede nem comparação de linguagens.

## Checkpoint da microetapa 4.6 e da etapa 4

- **STATUS:** concluída nos casos analíticos e malhas registrados.
- **IMPLEMENTADO:** experimento reproduzível de refinamento em `experiments/calor/refina_calor.py` e documentação da etapa 4.
- **VALIDADO:** erros finitos e decrescentes, $p\geq1{,}8$ nas duas normas e transições, amplitude discreta dentro de $10^{-10}$ e 30 testes aprovados.
- **EVIDÊNCIAS:** [[experiments/calor/resultado-calor-explicito#Refinamento|registro do refinamento]] e [[experiments/calor/resultado-calor-explicito#Solução de referência|registro da validação anterior]].
- **METODOLOGIA:** seções 3.6–3.9, com resultados nas seções 4.4, 4.5 e 4.9.
- **DECISÕES:** três malhas proporcionais, comparação transiente no tempo efetivamente alcançado, $c_{\mathrm{fl}}=1$ e custo contado em atualizações de célula.
- **PENDÊNCIAS:** nenhuma para o aceite da etapa 4; tempo de parede, memória e comparação Python–Fortran pertencem às etapas posteriores de desempenho.
- **PRÓXIMO PASSO:** etapa 5 — fundamentação de ADI/Helmholtz e validação isolada.

## Complemento visual — Figura 12.4

[FONTE] Danaila et al. (2007, capítulo 12, seção 12.8.2, Fig. 12.4, p. 274) apresentam, lado a lado, isocontornos das soluções estacionárias numérica e exata e a evolução de $\varepsilon_n$ em escala logarítmica. A referência visual foi conferida no exemplar PDF local. A figura desta atividade será produzida a partir dos campos e do histórico calculados pelo código do projeto.

[DECISÃO DE IMPLEMENTAÇÃO] Reusar `heat_step` sem alterar o núcleo numérico. Registrar cada $\varepsilon_n=[\Delta x\Delta y\sum(u^{n+1}-u^n)^2]^{1/2}$ no laço já existente em `experiments/calor/valida_calor_explicit.py` e devolver o histórico junto de $u$, $u_{\mathrm{ex}}$, $\delta t$, iterações e erro final. Gerar dois PNGs em `figures/` por um script de `scripts/`, de acordo com a arquitetura do repositório: um para os isocontornos e outro para o histórico. Os contornos usarão as coordenadas reais $(x^c,y^m)$, os mesmos níveis e estilos distintos; o degradê representa o valor da solução analítica. Para o erro em relação ao estado estacionário, informar tanto $E_{L_2}=\sqrt{\Delta x\Delta y\sum(u-u_{\mathrm{ex}})^2}$ solicitado nesta atividade quanto o $L_2$ normalizado já registrado na microetapa 4.5; neste domínio, $E_{L_2}=\sqrt{2}\,L_2$ normalizado.

[DECISÃO DE IMPLEMENTAÇÃO] Critérios prévios para as figuras: malha $(20,50)$ em `float64`, $\Delta x=0{,}05$, $\Delta y=0{,}04$, $\delta t=1/2050$ dentro de $10^{-15}$, histórico finito e positivo com um valor por iteração, parada com $\varepsilon_n<10^{-6}$, campos e erros finitos, dois conjuntos de isocontornos nos mesmos níveis, histórico real na escala semilogarítmica e arquivos PNG salvos a pelo menos 300 dpi. As figuras não substituem os testes numéricos da etapa 4.

[RESULTADO EXPERIMENTAL] O [[experiments/calor/resultado-calor-explicito#Figuras|registro visual]] reúne os comandos, versões, valores, conferência dos PNGs e comparação com a figura do livro. As duas figuras foram produzidas a 300 dpi, com parada após 404 iterações e 31 testes aprovados. O cálculo numérico anterior manteve os mesmos resultados registrados na microetapa 4.5.

## Checkpoint do complemento visual

- **STATUS:** concluído e validado no caso do Exercício 12.2; etapa 4 permanece concluída.
- **IMPLEMENTADO:** histórico de $\varepsilon_n$ no experimento existente e visualização separada em `experiments/calor/visualiza_calor_explicit.py`.
- **VALIDADO:** duas figuras inspecionadas, histórico com 404 valores, parada abaixo de $10^{-6}$, erros finitos e 31 testes aprovados.
- **EVIDÊNCIAS:** [[figures/heat_contours.png|isocontornos]], [[figures/heat_convergence.png|convergência]] e [[experiments/calor/resultado-calor-explicito#Figuras|registro experimental]].
- **METODOLOGIA:** seções 3.6, 3.8 e 3.9; resultados na seção 4.4.
- **DECISÕES:** manter o núcleo `heat_explicit.py` como rotina de um passo, usar `figures/` para o PNG e informar $L_2$ integral e normalizado.
- **PENDÊNCIAS:** nenhuma para esta atividade visual.
- **PRÓXIMO PASSO:** somente mediante nova solicitação; não iniciar a etapa 5 nesta atividade.

## Checkpoint retrospectivo para a redação (R1)

Síntese dos registros da etapa 4; a restrição do checkpoint visual acima dizia respeito àquela atividade, não ao estado atual do projeto.

**🟢 CHECKPOINT — RETROSPECTIVO**
- **STATUS:** CONCLUÍDA para o problema analítico e as malhas ensaiadas.
- **IMPLEMENTADO:** avanço explícito, condição de estabilidade do ensaio, solução de referência e visualização separada.
- **VALIDADO:** parada em 404 passos no caso de referência; ordens $L_2$ `2,0048` e `2,0012` nos dois refinamentos; 31 testes no complemento visual.
- **EVIDÊNCIAS:** [registro do calor explícito](../../../experiments/calor/resultado-calor-explicito.md), [isocontornos](../../../figures/heat_contours.png) e [convergência](../../../figures/heat_convergence.png).
- **METODOLOGIA:** 3.3, 3.4, 3.6 e 3.8; resultados em 4.1, 4.4 e 4.5.
- **DECISÕES:** separar erro transiente, erro estacionário e critério de parada.
- **PENDÊNCIAS:** a condição de estabilidade analisada vale para o calor explícito; não estabelece o limite de estabilidade do solver de Navier–Stokes.
- **PRÓXIMO PASSO:** etapa 5 — ADI/Helmholtz, já registrada separadamente.
