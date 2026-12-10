# Verificação funcional da integração de Navier–Stokes 2D

**Microetapa 8.9 · 2026-12-09**

**Seções da monografia** — 2.4, 3.3, 3.4, 3.6 e 3.8.

## Formulação e organização

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.3, pp. 254–255, passos A–E do Algoritmo 12.1 e equação (12.20). A seção 12.5, p. 263, discretiza a correção das velocidades e a atualização da pressão nas equações (12.53)–(12.55). [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] Dados os campos intermediários $\mathbf q^*=(u^*,v^*)$, a projeção resolve $\Delta_h\phi=D_h\mathbf q^*/\delta t$ e aplica $\mathbf q^{n+1}=\mathbf q^*-\delta t G_h\phi$. A pressão é atualizada por

$$
\widetilde p^{n+1}=p^n+\phi-\frac{\delta t}{2\mathrm{Re}}\Delta_h\phi,
\qquad
p^{n+1}=\widetilde p^{n+1}-\overline{\widetilde p^{n+1}}.
$$

O gradiente discreto anula constantes. Assim, a normalização fixa a referência da pressão periódica. A correção usa o Laplaciano aplicado a $\phi$.

[DECISÃO DE IMPLEMENTAÇÃO] `solve_navier_stokes` usa `prepare_adi` com $\kappa=1/\mathrm{Re}$ e `prepare_poisson_fft` uma vez por execução com passos positivos. `advance_step` chama `predictor` e `project_velocity`, que já resolve Poisson e atualiza a pressão. O solver guarda $H_u^n,H_v^n$ do preditor no estado novo, após concluir as verificações. A ausência dos dois históricos inicializa a parcela convectiva por Euler. São preservados os campos de entrada e mantidos apenas o estado corrente e os diagnósticos escalares.

```mermaid
flowchart TD
    S[Estado no instante n e histórico] --> P[Preditor AB2, CN e ADI]
    P --> Q[Poisson periódico por FFT2]
    Q --> C[Correção de velocidades e atualização difusiva da pressão]
    C --> N[Normalizar pressão e verificar campos]
    N --> H[Registrar estado novo e termos convectivos atuais]
    H --> D[Calcular diagnósticos]
```

## Casos e critérios definidos antes da execução

[DECISÃO DE IMPLEMENTAÇÃO] Definir $S_D=\|u\|_\infty/\Delta x+\|v\|_\infty/\Delta y$. A divergência normalizada é $\|D_h\mathbf q\|_\infty/S_D$ para $S_D>0$, e usa o valor absoluto para a escala nula. O solver rejeita velocidades iniciais com divergência normalizada superior a $10^{-12}$ e normaliza a pressão inicial. Com zero passos, retorna cópias dos campos iniciais na referência de pressão adotada, históricos vazios e somente o diagnóstico inicial. Para a verificação funcional, exigir divergência normalizada de até $10^{-12}$ após cada projeção.

[DECISÃO DE IMPLEMENTAÇÃO] Registrar $E=\Delta x\Delta y\sum(u^2+v^2)/2$, $M_x=\Delta x\Delta y\sum u$, $M_y=\Delta x\Delta y\sum v$, $\mathrm{CFL}=\delta t S_D$, média da pressão, tempo, iteração, máximos de velocidade e divergência máxima. A divergência intermediária é registrada antes da projeção a partir do primeiro avanço. O CFL é um diagnóstico do passo informado.

[DECISÃO DE IMPLEMENTAÇÃO] Nos três casos, usar $[0,2\pi]^2$, $\mathrm{Re}=10$ e $\delta t=0{,}01$.

| Caso | Malha e duração | Campos iniciais e referência |
| --- | --- | --- |
| A — Uniforme | $32\times32$, 100 passos | $u_0=2$, $v_0=-1$, $p_0=0$. Comparar com o próprio estado inicial. |
| B — Difusão | $64\times64$, 100 passos | $u_0=\sin y$ nas faces de $u$, $v_0=p_0=0$. Comparar com $e^{-t/\mathrm{Re}}u_0$ e $e^{\lambda_h t/\mathrm{Re}}u_0$, onde $\lambda_h=-4\sin^2(\Delta y/2)/\Delta y^2$. |
| C — Acoplamento | $32\times24$, 80 passos | Função de corrente periódica da validação da projeção, com médias de velocidade adicionadas e pressão inicial não constante. |

[DECISÃO DE IMPLEMENTAÇÃO] Para o caso A, exigir varições das velocidades e da energia menores ou iguais a $64\epsilon_{64}(n+1)$ vezes a escala inicial de cada grandeza, com piso unitário. Para os três casos, limitar o desvio de cada momento até o último passo por $64\epsilon_{64}(n+1)L_xL_y\max(1,\|u_0\|_\infty,\|v_0\|_\infty)$. O balanço exato cancela as diferenças de fluxo, os gradientes e os Laplacianos periódicos. O fator $n+1$ permite o acúmulo de arredondamento pela sucessão de avanços. Limitar a média de pressão em módulo por $64\epsilon_{64}\max(1,\|p^0\|_\infty)$ nos ensaios.

[DECISÃO DE IMPLEMENTAÇÃO] No caso B, o termo misto da fatoração se anula no modo exato. Além dos erros $L_2$ contra as soluções contínua e semidiscreta, comparar a solução numérica com $g^{100}u_0$, onde $g=(1+\alpha\lambda_h)/(1-\alpha\lambda_h)$ é o ganho de Crank–Nicolson. Exigir diferença $L_2$ até $64\epsilon_{64}(n+1)\|u_0\|_2$ e a mesma margem para a norma $L_2$ de $v$. No caso C, confirmar convecção e pressão iniciais não triviais e movimento intermediário mensurável, e verificar incompressibilidade após a projeção.

## Reprodução

**Ambiente** — Windows x64, Python 3.12.10, NumPy 2.3.5 e Matplotlib 3.10.7 com backend `Agg`. Na execução, o Python portátil foi chamado por caminho absoluto. Com o Python disponível no `PATH`, execute na raiz:

```powershell
python -B -X utf8 -W error -m unittest discover -s tests
python -B -X utf8 -W error -m unittest discover -s tests -p test_navier_stokes.py -v
python -B -X utf8 -W error -m experiments.solver.validacao.valida_integracao
```

A suíte completa foi executada antes e depois da implementação. O [experimento](../validacao/valida_integracao.py) gerou [283 registros escalares](resultado-validacao-integracao.csv), contando o instante inicial de cada caso, e as figuras abaixo. A reexecução reproduziu o CSV byte a byte. As células da divergência intermediária e do resíduo de Poisson em $t=0$ ficam vazias porque o primeiro avanço ainda não ocorreu. O resíduo de Poisson registrado é $\|D_h\mathbf q^*/\delta t-\Delta_h\phi\|_\infty$, calculado com o RHS original e a solução usada na correção.

## Resultados

[RESULTADO EXPERIMENTAL] A tabela apresenta a energia nos dois extremos e as maiores divergências e resíduos medidos nos avanços. A divergência intermediária e o resíduo de Poisson estão em valor absoluto. A divergência após a correção está normalizada por $S_D$ do campo corrigido.

| Caso | Passos | $E(0)$ | $E(t_f)$ | Máx. divergência intermediária | Máx. divergência corrigida normalizada | Máx. resíduo de Poisson |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 100 | 9,869604401e1 | 9,869604401e1 | 0 | 0 | 0 |
| B | 100 | 9,869604401e0 | 8,081846241e0 | 3,280034247e−15 | 1,214909259e−16 | 2,398137152e−28 |
| C | 80 | 3,003976431e0 | 2,851816136e0 | 1,155159219e−2 | 1,190556515e−16 | 9,769962617e−15 |

| Caso | Máx. desvio de $M_x$ | Máx. desvio de $M_y$ | Limite para cada momento | Máx. CFL | Maior módulo da pressão média |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 0 | 0 | 1,133264555e−10 | 1,527887454e−1 | 0 |
| B | 1,336176357e−15 | 1,009808854e−32 | 5,666322775e−11 | 1,017364698e−1 | 2,465190329e−32 |
| C | 1,776356839e−15 | 1,776356839e−15 | 4,544278661e−11 | 4,017581638e−2 | 5,601711225e−19 |

[RESULTADO EXPERIMENTAL] No caso A, $u=2$ e $v=-1$ foram preservados ponto a ponto. A energia e os momentos permaneceram constantes nos 100 avanços. No caso B, foram medidos os seguintes erros em $t=1$.

| Métrica $L_2$ discreta integral | Valor |
| --- | ---: |
| $u$ contra a referência semidiscreta | 3,342277943e−8 |
| $u$ contra a referência contínua | 3,227653491e−4 |
| $u$ contra o ganho discreto de Crank–Nicolson | 5,356096369e−15 |
| $v$ contra zero | 1,268119546e−16 |
| Limite para a comparação com o ganho e para $v$ | 6,376853559e−12 |

[RESULTADO EXPERIMENTAL] No caso C, o maior módulo dos termos convectivos iniciais foi $1{,}394637366\times10^{-1}$. A divergência inicial normalizada foi $1{,}407612599\times10^{-16}$, e a divergência máxima absoluta após a projeção foi $4{,}440892099\times10^{-16}$. Os máximos de $|u|$ e $|v|$ passaram de 0,4925352152 e 0,3950867931 para 0,4596644476 e 0,3578013514, respectivamente.

[RESULTADO EXPERIMENTAL] A linha de base aprovou **144 testes**. Após a integração, os **17 testes novos** e os **161 testes da suíte completa** passaram, com **0 falhas, 0 erros e 0 ignorados**. Os avisos do Python foram tratados como erros. A instrumentação dos testes confirmou uma preparação por método e uma resolução de Poisson por avanço, a atualização difusiva da pressão e a preservação do estado anterior diante de falha durante a projeção.

## Evidências gráficas

[DECISÃO DE IMPLEMENTAÇÃO] As figuras são exportadas em PNG de 300 DPI para `figures/png/` e em PDF vetorial para `figures/pdf/`. Os mapas de velocidades mantêm as posições escalonadas. A cópia da face periódica serve para fechar o desenho.

### Divergência antes e depois da projeção

![Divergência máxima intermediária e corrigida no caso acoplado](../figures/png/integracao_divergencia.png)

[PDF vetorial da divergência](../figures/pdf/integracao_divergencia.pdf)

[INTERPRETAÇÃO] A escala logarítmica mostra a diferença entre os campos intermediário e corrigido. O primeiro avanço tem a maior divergência intermediária do ensaio, seguido por valores menores. O campo corrigido permanece na escala do arredondamento.

### Energia cinética

![Energia cinética relativa ao valor inicial nos três casos de integração](../figures/png/integracao_energia.png)

[PDF vetorial da energia](../figures/pdf/integracao_energia.pdf)

[INTERPRETAÇÃO] O escoamento uniforme conserva sua energia. Nos casos B e C, a energia diminui ao longo dos intervalos ensaiados. A normalização $E(t)/E(0)$ coloca os três casos na mesma escala.

### Quantidade de movimento

![Variações dos momentos horizontal e vertical no caso acoplado](../figures/png/integracao_momento.png)

[PDF vetorial da quantidade de movimento](../figures/pdf/integracao_momento.pdf)

[INTERPRETAÇÃO] Os desvios em relação aos momentos iniciais são da ordem de $10^{-15}$, abaixo da margem da soma global ao longo dos avanços.

### Número de CFL

![CFL advectivo nos três casos com o mesmo passo de tempo](../figures/png/integracao_cfl.png)

[PDF vetorial do CFL](../figures/pdf/integracao_cfl.pdf)

[INTERPRETAÇÃO] O caso uniforme mantém CFL constante. Nos outros dois casos, o diagnóstico decresce junto com os máximos da velocidade, com o mesmo passo temporal prescrito.

### Difusão periódica

![Campos semidiscreto e numérico e erro absoluto de u em t igual a 1](../figures/png/integracao_difusao.png)

[PDF vetorial da difusão](../figures/pdf/integracao_difusao.pdf)

[INTERPRETAÇÃO] As soluções semidiscreta e numérica são mostradas na mesma escala. A barra à direita identifica os erros absolutos na ordem de $10^{-9}$ no campo de $u$.

### Campos do caso acoplado

![Campos iniciais e finais de u, v e p com uma escala por componente](../figures/png/integracao_campos.png)

[PDF vetorial dos campos](../figures/pdf/integracao_campos.pdf)

[INTERPRETAÇÃO] Cada linha usa uma escala comum para o campo inicial e o final. A comparação mostra a evolução das estruturas de velocidade e a mudança de amplitude da pressão depois do avanço acoplado, com a mesma referência de média nula.

## Parecer

[INTERPRETAÇÃO] A **microetapa 8.9 está aprovada** para a verificação funcional do solver periódico integrado nos casos A–C. Os resultados cobrem a composição dos passos A–E, a atualização do histórico e da pressão, a preservação do caso uniforme e a comparação do caso de difusão com referências conhecidas. O caso C verifica o acoplamento sem uma solução exata prescrita para a trajetória. A estabilidade e a convergência global do solver e a validação de casos físicos exigem evidências próprias.
