# Etapa 5 — ADI e equação de Helmholtz

**Estado:** microetapas 5.1 a 5.7 concluídas. Etapa 5 validada nos casos registrados.

**Roteiro:** [[docs/roteiro-de-desenvolvimento#4. ROADMAP DE IMPLEMENTAÇÃO (MICROETAPAS)|etapa 5]]

**Dependências validadas nos casos registrados:** [[docs/monografia/etapas/02-thomas-periodico|Thomas periódico]], [[docs/monografia/etapas/03-malha-e-operadores|malha e operadores periódicos]] e [[docs/monografia/etapas/04-equacao-do-calor|calor por Euler explícito]].

## Objetivo e fundamentação

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB* (2007), capítulo 12, seção 12.8.2, pp. 273–274, equações (12.81)–(12.82) e Exercício 12.3, apresentam o avanço implícito do calor com fonte fixa e contorno periódico. A resolução em duas direções e o termo misto da fatoração estão na [[docs/monografia/capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas|seção 2.6]]. A montagem do lado direito está na [[docs/monografia/capitulos/3-metodologia/3.3-formulacao-discretizada#3.3.6 Equação de Helmholtz|seção 3.3.6]].

[DECISÃO DE IMPLEMENTAÇÃO] Validar primeiro a organização dos campos e os sistemas unidimensionais. Em seguida, validar uma aplicação do ADI, um avanço térmico e o laço até o equilíbrio. O calor fornece um problema escalar de referência para a futura resolução das equações de Helmholtz do método de projeção.

## Plano incremental

| Microetapa | Implementação prevista | Critério de aceite |
| --- | --- | --- |
| **5.1 — Organização dos campos e dimensões** | Reutilizar `create_grid` e preparar o estado inicial, a fonte e a referência analítica do caso periódico. Fixar a convenção de fatiamento que será usada nas varreduras. | Verificar forma, precisão, valores e fatias em $4\times3$ e $20\times50$. Executar a regressão do experimento explícito. |
| **5.2 — Preparação do Thomas periódico** | Em `thomas.py`, separar o cálculo dos pivôs, da solução auxiliar e do denominador da resolução com o lado direito. Preservar a interface `Thomas.cyclic_thomas(a, b, c, d)`. | Reutilizar uma preparação em dois lados direitos distintos e comparar com solução conhecida, `numpy.linalg.solve` e resíduo. Manter aprovada a suíte de Thomas. |
| **5.3 — Sistemas direcionais** | Em `adi.py`, montar e preparar $A_x$ e $A_y$ com $\beta_x=\delta t/(2\Delta x^2)$ e $\beta_y=\delta t/(2\Delta y^2)$. | Verificar diagonais, cantos periódicos e resíduo de cada direção isolada em uma malha com $N_x\ne N_y$ e $\Delta x\ne\Delta y$. |
| **5.4 — Aplicação do ADI** | Em `adi.py`, compor $A_xw=b^n$ e $A_y\delta u=w$. | Comparar com a resolução direta de $A_xA_y\delta u=b^n$, montada independentemente em uma malha pequena. Usar erro e resíduo relativos de até $10^{-12}$ no caso em dupla precisão. |
| **5.5 — Um passo do calor implícito** | Em `heat_implicit.py`, reutilizar `laplacian`, montar $b^n=\delta t(f+\Delta_hu^n)$ e atualizar $u^{n+1}=u^n+\delta u$. | Para $u^0=0$, verificar $b^0=\delta t f$ e comparar $u^1$ com a amplitude discreta esperada do modo senoidal. |
| **5.6 — Laço temporal** | Preparar os sistemas uma vez e avançar até a tolerância do incremento ou o limite de iterações. Retornar campo, iterações, incremento final em norma e motivo da parada. | Exercitar as duas saídas do laço e registrar o resíduo estacionário e os erros contra as referências discreta e contínua. |
| **5.7 — Experimento de comparação** | Em `experiments/calor/compara_calor.py`, executar o Exercício 12.3 com $\delta t=2/41$ na malha de referência. Comparar com Euler explícito. | Registrar erros, passos, tempo simulado e tempo de execução. Para medir desempenho, comparar os dois métodos na mesma malha e com o mesmo alvo de resíduo estacionário. |

[DECISÃO DE IMPLEMENTAÇÃO] Usar inicialmente laços por direção e avaliar a vetorização após a validação da versão de referência. Para o primeiro experimento térmico, propor `tol = 1e-6` e `max_iter = 1000` a partir do caso explícito. Os limites de erro e resíduo do experimento implícito serão fixados na microetapa correspondente.

## 5.1 — Organização dos campos e dimensões

[DECISÃO DE IMPLEMENTAÇÃO] Reutilizar a [[docs/monografia/capitulos/3-metodologia/3.2-malha-e-condicoes-de-contorno|malha periódica da seção 3.2]] no domínio $[0,1)\times[0,2)$. Nas posições $(x_i^c,y_j^m)$ do campo térmico, amostrar $u_{\mathrm{ex}}=\sin(2\pi x_i^c)\cos(\pi y_j^m)$, calcular $f=5\pi^2u_{\mathrm{ex}}$ e inicializar $u^0=0$. Os três campos têm forma $(N_x,N_y)$ e precisão `float64`. A rotina de preparação pertence aos experimentos do calor, pois a fonte e a referência são específicas deste caso.

[DERIVAÇÃO] Os índices $i$ e $j$ percorrem, respectivamente, os eixos 0 e 1. Os futuros campos $b^n$, $w$ e $\delta u$ ocupam as mesmas posições. Na primeira varredura, fixar $j$ deixa $N_x$ incógnitas em `rhs[:, j]`. Na segunda, fixar $i$ deixa $N_y$ incógnitas em `w[i, :]`.

| Malha | Varredura em $x$ | Varredura em $y$ |
| --- | --- | --- |
| $4\times3$ | 3 sistemas de 4 incógnitas | 4 sistemas de 3 incógnitas |
| $20\times50$ | 50 sistemas de 20 incógnitas | 20 sistemas de 50 incógnitas |

### Critérios definidos antes do código

- Verificar forma, tipo, valores finitos e condição inicial exatamente nula nas duas malhas. Conferir $\Delta x=0{,}05$ e $\Delta y=0{,}04$ na malha de referência.
- Na malha $4\times3$, conferir as fatias `u_exact[:, 0]` e `u_exact[1, :]` contra os vetores analíticos $(0,1/2,0,-1/2)$ e $(1/2,-1,1/2)$. Usar tolerância absoluta de $10^{-14}$ para acomodar o arredondamento de seno e cosseno em dupla precisão.
- Conferir a fonte nas mesmas posições e contar as fatias de cada direção nas duas malhas. Aprovar a suíte Python e reproduzir a parada e os limites de erro do [[experiments/calor/resultado-calor-explicito#Solução de referência|experimento explícito]] após reutilizar a preparação dos campos.

### Implementação e validação

[DECISÃO DE IMPLEMENTAÇÃO] `experiments/calor/caso_periodico.py` contém `create_heat_case(nx, ny)`, que retorna a malha, o estado inicial, a fonte e a referência estacionária. `valida_calor_explicit.py` chama essa função para preparar o caso de referência. `tests/test_heat_periodic_case.py` verifica as dimensões e as amostras em cada eixo.

[RESULTADO EXPERIMENTAL] Em 2026-12-07, os 33 testes passaram com Python 3.12.10 e NumPy 2.2.6. Nos dois casos de malha, as formas, o tipo, os valores e as fatias atenderam aos critérios. A regressão explícita parou em 404 passos com $\varepsilon=9{,}903155100330\times10^{-7}$, erro estacionário $L_2$ normalizado de $3{,}405423988968\times10^{-3}$ e $L_\infty$ de $6{,}797408325241\times10^{-3}$ contra a solução contínua. Esses valores coincidem com a precisão exibida no registro da etapa 4.5.

Comandos executados na raiz com o interpretador Python portátil em diretório temporário:

```powershell
python -B -m unittest discover -s tests -v
python -B -m experiments.calor.valida_calor_explicit
```

### Checkpoint da microetapa 5.1

- **STATUS:** concluída nas malhas $4\times3$ e $20\times50$.
- **IMPLEMENTADO:** preparação compartilhada da malha e dos três campos do caso periódico.
- **VALIDADO:** formas, precisão, coordenadas, condição inicial, fonte, amostras e fatias direcionais. Suíte com 33 testes aprovados e regressão do caso explícito.
- **EVIDÊNCIAS:** `tests/test_heat_periodic_case.py` e resultados de execução acima.
- **METODOLOGIA:** aplicação dos eixos da seção 3.2, das posições e da fonte da seção 3.3.6 e da preparação dos campos na seção 3.4.
- **DECISÕES:** eixo 0 para $x$, eixo 1 para $y$ e preparação do caso analítico em `experiments/calor/`.
- **PENDÊNCIAS:** testar a preparação e o reaproveitamento do Thomas periódico antes de montar os sistemas direcionais.
- **PRÓXIMO PASSO:** 5.2 — Preparação do Thomas periódico.

## 5.2 — Preparação do Thomas periódico

[FONTE] Danaila et al. (2007), *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.8.2, p. 274, Exercício 12.3, propõem calcular uma única vez os termos independentes do lado direito quando a matriz direcional permanece fixa. A decomposição adotada pelo projeto está na [[docs/monografia/capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas#Princípio do Thomas periódico|seção 2.6]].

[DERIVAÇÃO] Para o sistema periódico $A\mathbf x=\mathbf d$, escrever $A=T+\mathbf v\mathbf w^{\mathsf T}$, com $T$ tridiagonal, $\mathbf v=(a_1,0,\ldots,0,c_n)^{\mathsf T}$ e $\mathbf w=(1,0,\ldots,0,1)^{\mathsf T}$. Com $A$ fixa, os multiplicadores $m_i=a_i/b'_{i-1}$ e os pivôs $b'_i=b_i^*-m_ic_{i-1}$ do Thomas dependem somente das diagonais de $T$. A mesma fatoração também fornece $\mathbf z=T^{-1}\mathbf v$ e $\eta=1+z_1+z_n$. Para cada $\mathbf d$, resolve-se $T\mathbf y=\mathbf d$ com os coeficientes preparados e calcula-se

$$
\mathbf x=\mathbf y-\frac{y_1+y_n}{\eta}\mathbf z.
$$

Os módulos dos pivôs em $T$ e do denominador de correção devem atingir o limiar numérico de $10^{-12}$. Uma mudança nas diagonais exige nova preparação. A preparação e cada resolução usam armazenamento e trabalho de ordem linear em $n$.

[DECISÃO DE IMPLEMENTAÇÃO] Separar `Thomas.prepare_cyclic_thomas(a, b, c)` de `Thomas.solve_cyclic_thomas(prepared, d)`. A interface `Thomas.cyclic_thomas(a, b, c, d)` combina ambas em uma única chamada. A preparação deve guardar os dados necessários para resolver a matriz original mesmo quando o chamador modifica os vetores usados para construí-la.

### Critérios definidos antes do código

- Preparar uma matriz periódica com cantos distintos e resolver dois lados direitos com a mesma preparação. Para ambos, exigir erro absoluto, erro relativo, diferença para `numpy.linalg.solve` e norma do resíduo de até $10^{-12}$, usando a norma euclidiana e coeficientes de ordem unitária.
- Verificar que as diagonais e os lados direitos recebidos são preservados. Verificar também que a preparação pode ser reutilizada depois de o chamador modificar as diagonais originais.
- Testar dimensão inválida na preparação e na resolução e manter a regressão dos casos de pivô e denominador inadequados. Executar novamente a suíte Python e a validação periódica da etapa 2.

### Implementação e validação

[DECISÃO DE IMPLEMENTAÇÃO] `src/python/thomas.py` compartilha a fatoração e a substituição entre Thomas convencional e periódico. A preparação guarda multiplicadores, pivôs, cópia da superdiagonal interna, $\mathbf z$ e $\eta$. Cada resolução trabalha sobre uma cópia de $\mathbf d$. O método `cyclic_thomas` continua disponível para chamadas com um único lado direito.

[RESULTADO EXPERIMENTAL] No [[experiments/tomas/resultado-validacao-periodico-preparado|registro da validação]], os 35 testes e as regressões de Thomas passaram. Para dois lados direitos e uma única preparação, o maior resíduo em norma euclidiana foi $1{,}790180836525\times10^{-15}$ e a maior diferença para NumPy foi $4{,}965068306495\times10^{-16}$.

### Checkpoint da microetapa 5.2

- **STATUS:** concluída nos casos testados.
- **IMPLEMENTADO:** preparação reutilizável e resolução por lado direito, com a interface de chamada única preservada.
- **VALIDADO:** dois lados direitos com solução conhecida, resolução direta do NumPy, resíduo, preservação das entradas e regressão dos casos inválidos.
- **EVIDÊNCIAS:** `tests/test_cyclic_thomas.py` e [[experiments/tomas/resultado-validacao-periodico-preparado|registro experimental]].
- **METODOLOGIA:** seção 3.4, com a separação entre a preparação da matriz e a resolução.
- **DECISÕES:** compartilhar as operações do Thomas e manter o limiar de $10^{-12}$ para pivôs e denominador.
- **PENDÊNCIAS:** montar os sistemas de cada direção e validar seus cantos e resíduos em uma malha retangular.
- **PRÓXIMO PASSO:** 5.3 — Sistemas direcionais.

## 5.3 — Sistemas direcionais

[FONTE] Danaila et al. (2007), *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.8.2, p. 274, equação (12.82), usam duas resoluções direcionais periódicas. A [[docs/monografia/capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas#Resolução dos sistemas periódicos|seção 2.6]] deriva os coeficientes de cada sistema a partir das diferenças centrais.

[DERIVAÇÃO] Em uma direção com espaçamento $h$, $n$ pontos independentes e passo temporal $\delta t>0$, o operador direcional $I-(\delta t/2)D_{hh}$ tem a forma

$$
(1+2\beta)v_k-\beta(v_{(k-1)\bmod n}+v_{(k+1)\bmod n})=d_k,
\qquad \beta=\frac{\delta t}{2h^2}.
$$

Para $n\geq3$ os vizinhos são distintos. Nas extremidades, os vizinhos periódicos geram os dois cantos de valor $-\beta$. A soma de uma linha é um e, em aritmética exata, o módulo da diagonal excede em um a soma dos módulos dos vizinhos. Esses sistemas usam a preparação do Thomas periódico da microetapa 5.2.

[DECISÃO DE IMPLEMENTAÇÃO] `prepare_adi(grid, dt)` vai receber uma malha de `create_grid` e preparar os sistemas na ordem $(x,y)$, com tamanhos $N_x$ e $N_y$ e espaçamentos $\Delta x$ e $\Delta y$. Cada sistema é representado pelos vetores de coeficientes fornecidos ao Thomas periódico, com `a[0]` e `c[-1]` nos cantos. As duas preparações podem ser chamadas separadamente com `Thomas.solve_cyclic_thomas`. A composição das varreduras pertence à microetapa 5.4.

### Critérios definidos antes do código

- Usar $L_x=2$, $L_y=3$, $N_x=4$, $N_y=3$ e $\delta t=1/2$. Com $\Delta x=1/2$ e $\Delta y=1$, obter $\beta_x=1$ e $\beta_y=1/4$. Montar matrizes de referência independentes com diagonais $3$ e $1{,}5$ e cantos $-1$ e $-1/4$, respectivamente. Usar os vetores da base canônica para verificar cada coluna por meio da resolução separada.
- Na malha do Exercício 12.3, $20\times50$ com $\delta t=2/41$, resolver um sistema independente por direção para uma solução conhecida. Exigir erro absoluto, diferença para NumPy e norma do resíduo de até $10^{-12}$ nos dois casos. Usar norma euclidiana e coeficientes e soluções de escala moderada.
- Rejeitar passo temporal não positivo ou não finito e espaçamentos ou coeficientes que inviabilizem a montagem em dupla precisão. Manter aprovada a suíte Python e repetir a validação do Thomas periódico preparado.

### Implementação e validação

[DECISÃO DE IMPLEMENTAÇÃO] `src/python/adi.py` prepara $A_x$ e $A_y$ com a mesma rotina, usando o tamanho e o espaçamento de cada direção. A rotina passa os vetores ao Thomas periódico da microetapa 5.2 e retorna as duas preparações.

[RESULTADO EXPERIMENTAL] Os 38 testes passaram. Na malha $20\times50$, as normas dos resíduos foram $8{,}764435557747\times10^{-15}$ em $x$ e $1{,}640577581525\times10^{-14}$ em $y$. A regressão do Thomas preparado reproduziu os resultados anteriores. [[experiments/calor/resultado-calor-implicito#Sistemas direcionais|Registro experimental]]

### Checkpoint da microetapa 5.3

- **STATUS:** concluída nos casos testados.
- **IMPLEMENTADO:** montagem e preparação separada de $A_x$ e $A_y$ em `adi.py`.
- **VALIDADO:** tamanhos, coeficientes e cantos em $4\times3$, soluções e resíduos em $20\times50$, entradas inválidas e regressão do Thomas preparado.
- **EVIDÊNCIAS:** `tests/test_adi.py` e [[experiments/calor/resultado-calor-implicito#Sistemas direcionais|registro experimental]].
- **METODOLOGIA:** seções 3.3.6 e 3.4, com correspondência entre o estêncil direcional e os vetores do Thomas.
- **DECISÕES:** manter os coeficientes em vetores e retornar as preparações na ordem $(x,y)$.
- **PENDÊNCIAS:** compor as varreduras e comparar o incremento com a solução direta do sistema fatorado.
- **PRÓXIMO PASSO:** 5.4 — Aplicação do ADI.

## 5.4 — Aplicação do ADI

[FONTE] Danaila et al. (2007), *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.8.2, p. 274, equação (12.82), aplicam as resoluções em $x$ e $y$ nessa ordem. A [[docs/monografia/capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas#Resolução dos sistemas periódicos|seção 2.6]] identifica o campo intermediário $w$ e o incremento $\delta u$.

[DERIVAÇÃO] Com os sistemas da microetapa 5.3, resolver $A_xw=b$ para cada coluna e $A_y\delta u=w$ para cada linha. Para validar a composição, numerar os pontos por $k=i+N_xj$. Nessa ordem, com $x$ variando primeiro, o produto fatorado é representado pela matriz de Kronecker $A_y\otimes A_x$. O termo misto da fatoração está incluído nessa matriz de referência.

[DECISÃO DE IMPLEMENTAÇÃO] `solve_adi(rhs, prepared)` recebe o lado direito bidimensional e as duas preparações de `prepare_adi`. Usa `rhs[:, j]` para preencher `w[:, j]` e, em seguida, `w[i, :]` para preencher `delta_u[i, :]`. As matrizes densas ficam reservadas à validação.

### Critérios definidos antes do código

- Em malha $4\times3$ com $\Delta x=1/2$, $\Delta y=1$ e $\delta t=1/2$, montar $A_y\otimes A_x$ independentemente. Usar um campo conhecido com variação nas duas direções e comparar o incremento com esse campo e com `numpy.linalg.solve`. Exigir erros e resíduo relativos de até $10^{-12}$ em norma euclidiana.
- Verificar a forma, a precisão dupla e a preservação do lado direito. Rejeitar entradas vazias, dimensões incompatíveis e valores não finitos.
- Aprovar a suíte Python e reproduzir a validação isolada dos sistemas direcionais antes de implementar o passo térmico da 5.5.

### Checkpoint da microetapa 5.4

- **STATUS:** concluída no caso testado.
- **IMPLEMENTADO:** `solve_adi` compõe as resoluções em $x$ e $y$ com os coeficientes preparados.
- **VALIDADO:** 40 testes aprovados, regressão da 5.3 reproduzida e comparação com a solução direta do sistema fatorado.
- **EVIDÊNCIAS:** resíduo relativo de $8{,}437345635541\times10^{-17}$ e diferença relativa para NumPy de $5{,}086951771393\times10^{-16}$. [[experiments/calor/resultado-calor-implicito#Aplicação do ADI|Registro experimental]]
- **METODOLOGIA:** seção 3.4, com o fatiamento do lado direito e do campo intermediário.
- **DECISÕES:** reaproveitar os sistemas preparados e aplicar as varreduras em $x$ e depois em $y$.
- **PENDÊNCIAS:** montar o lado direito do calor, aplicar o incremento e comparar um passo com a referência discreta.
- **PRÓXIMO PASSO:** 5.5 — Um passo do calor implícito.

## 5.5 — Um passo do calor implícito

[FONTE] Danaila et al. (2007), *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.8.2, pp. 273–274, equações (12.81)–(12.82), obtêm a forma incremental de Crank–Nicolson e a resolvem por ADI. A [[docs/monografia/capitulos/3-metodologia/3.3-formulacao-discretizada#3.3.6 Equação de Helmholtz|seção 3.3.6]] estabelece o lado direito $b^n=\delta t(f+\Delta_hu^n)$.

[DERIVAÇÃO] No problema periódico de referência, seja $g_{i,j}=\sin(2\pi x_i^c)\cos(\pi y_j^m)$, $f=5\pi^2g$ e $u^n=a_ng$. As diferenças centrais de segunda ordem nas direções $x$ e $y$ multiplicam $g$ por $-\lambda_x$ e $-\lambda_y$, respectivamente, com

$$
\lambda_x=\frac{4\sin^2(\pi/N_x)}{\Delta x^2},\qquad
\lambda_y=\frac{4\sin^2(\pi/N_y)}{\Delta y^2}.
$$

Logo, o lado direito é $\delta t[5\pi^2-(\lambda_x+\lambda_y)a_n]g$. A aplicação de $A_xA_y$ a $g$ multiplica o modo por $(1+\delta t\lambda_x/2)(1+\delta t\lambda_y/2)$. A amplitude esperada após a atualização $u^{n+1}=u^n+\delta u$ é

$$
a_{n+1}=a_n+
\frac{\delta t[5\pi^2-(\lambda_x+\lambda_y)a_n]}
{(1+\delta t\lambda_x/2)(1+\delta t\lambda_y/2)}.
$$

[DECISÃO DE IMPLEMENTAÇÃO] `heat_step(u, source, grid, dt, prepared)`, em `heat_implicit.py`, vai reutilizar `laplacian` e `solve_adi`. O chamador prepara os sistemas para a mesma malha e o mesmo passo temporal fornecidos à rotina. Os parâmetros e as referências do Exercício 12.3 ficam no experimento.

### Critérios definidos antes do código

- Na malha $20\times50$ com $\delta t=2/41$, verificar que o lado direito recebido pelo ADI é $b^0=\delta t f$ quando a condição inicial é nula. Comparar um passo partindo de $a_n=0$ e um passo partindo de $a_n=1/4$ com a amplitude discreta acima. Exigir erro máximo de até $10^{-12}$ em dupla precisão.
- Preservar os campos de entrada e a forma $(N_x,N_y)$. Rejeitar formas incompatíveis, entradas não finitas e passo inválido. Uma operação que exceda a faixa numérica deve sinalizar falha.
- Aprovar a suíte Python e repetir as validações da aplicação do ADI e do calor explícito.

### Implementação e validação

[DECISÃO DE IMPLEMENTAÇÃO] `heat_step` recebe os campos em dupla precisão, calcula $b^n$ com o Laplaciano periódico e retorna $u^n$ somado ao incremento do ADI. O mesmo par de sistemas preparados pode ser usado em novos passos com a mesma malha e $\delta t$.

[RESULTADO EXPERIMENTAL] A suíte inteira, com 45 testes, passou. Na malha $20\times50$ e com $\delta t=2/41$, os erros máximos foram $7{,}771561172376\times10^{-16}$ e $8{,}881784197001\times10^{-16}$ nas amplitudes iniciais $0$ e $1/4$. [[experiments/calor/resultado-calor-implicito#Um passo implícito|Registro experimental]]

### Checkpoint da microetapa 5.5

- **STATUS:** concluída nos casos testados.
- **IMPLEMENTADO:** atualização de um passo em `heat_implicit.py`.
- **VALIDADO:** lado direito inicial, amplitude discreta de dois avanços, preservação das entradas, falhas numéricas e regressões do ADI e do calor explícito.
- **EVIDÊNCIAS:** `tests/test_heat_implicit.py` e [[experiments/calor/resultado-calor-implicito#Um passo implícito|registro experimental]].
- **METODOLOGIA:** seções 3.3.6 e 3.4, com a formação do lado direito e a atualização do campo.
- **DECISÕES:** reutilizar `laplacian` e o ADI preparado, e usar a solução discreta do modo como referência para um passo.
- **PENDÊNCIAS:** integrar o laço temporal e testar a parada pela tolerância e pelo limite de passos.
- **PRÓXIMO PASSO:** 5.6 — Laço temporal.

## 5.6 — Laço temporal

[FONTE] Danaila et al. (2007), *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.8.2, equação (12.78) e Exercício 12.3, usam a norma espacial da diferença entre dois passos como critério de parada do problema do calor. A [[docs/monografia/capitulos/3-metodologia/3.8-metricas-de-erro-convergencia-e-desempenho|seção 3.8]] distingue essa norma integral das normas usadas para medir o erro.

[DERIVAÇÃO] Para cada avanço concluído, o incremento medido no campo é $\delta u=u^{n+1}-u^n$. A norma de parada e o tempo simulado são

$$
\varepsilon_n=\sqrt{\Delta x\,\Delta y\sum_{i,j}(\delta u_{i,j})^2},
\qquad t_n=n\delta t.
$$

O resíduo do campo final é $r_{\mathrm{est}}=f+\Delta_hu^n$. Para $f=5\pi^2g$ e $\Delta_hg=-(\lambda_x+\lambda_y)g$, o equilíbrio discreto de média nula é $[5\pi^2/(\lambda_x+\lambda_y)]g$. A referência contínua é $g$. Essas referências permitem medir separadamente quanto falta para o equilíbrio da malha e a diferença em relação à solução contínua.

[DECISÃO DE IMPLEMENTAÇÃO] `solve_heat(u, source, grid, dt, tol, max_iter)` prepara os sistemas uma vez e reutiliza `heat_step`. A rotina retornará o campo da última atualização, o contador, a última norma do incremento e `stop_reason`. A condição $\varepsilon_n<\mathrm{tol}$ produz `tolerance`, inclusive se for satisfeita no último passo disponível. Esgotar o limite com $\varepsilon_n\geq\mathrm{tol}$ produz `max_iter`.

### Critérios definidos antes do código

- No Exercício 12.3, usar malha $20\times50$, $\delta t=2/41$, $u^0=0$, `tol = 1e-6` e `max_iter = 1000`. A recorrência da 5.5 prevê $\varepsilon$ de aproximadamente $1{,}97\times10^{-6}$ após quatro passos e $2{,}77\times10^{-8}$ após cinco. Exigir parada por tolerância em cinco passos, campo final compatível com a recorrência e norma em acordo com a diferença entre o quarto e o quinto campos.
- Com `max_iter = 1` e a mesma tolerância, exigir um passo, motivo `max_iter` e retorno do campo desse passo. Testar o limiar estrito e a prioridade da tolerância quando atingida no último passo.
- Na parada por tolerância, exigir $\|r_{\mathrm{est}}\|_\infty\leq10^{-5}$ e erro máximo de até $10^{-7}$ contra o equilíbrio discreto. Contra a referência contínua, usar os limites da etapa 4.5, $L_2$ normalizado de $0{,}005$ e $L_\infty$ de $0{,}01$.
- Confirmar uma única preparação dos sistemas durante a evolução, a preservação das entradas e a rejeição de tolerância não positiva ou não finita e de limite de passos que não seja inteiro positivo.

### Implementação e validação

[DECISÃO DE IMPLEMENTAÇÃO] `solve_heat` retorna as chaves `u`, `iterations`, `epsilon` e `stop_reason`. A norma é calculada ponderando o incremento por $\sqrt{\Delta x}\sqrt{\Delta y}$ e aplicando uma redução por `hypot`, que evita elevar ao quadrado incrementos muito pequenos. O experimento calcula o resíduo estacionário e os erros após receber o campo final.

[RESULTADO EXPERIMENTAL] Os 50 testes passaram. Na malha de referência, a tolerância foi atingida em cinco passos, com $\varepsilon=2{,}772250838657\times10^{-8}$, e o resíduo estacionário em norma máxima foi $2{,}742136473444\times10^{-8}$. O erro máximo foi $5{,}594882335203\times10^{-10}$ contra o equilíbrio discreto e $6{,}854473861879\times10^{-3}$ contra o contínuo. A execução limitada retornou o campo após um passo com `stop_reason = "max_iter"`. [[experiments/calor/resultado-calor-implicito#Laço temporal|Registro experimental]]

### Checkpoint da microetapa 5.6

- **STATUS:** concluída nos casos testados.
- **IMPLEMENTADO:** laço temporal em `heat_implicit.py` com uma preparação dos sistemas e retorno do motivo da parada.
- **VALIDADO:** ambas as saídas, comparação com a recorrência discreta, limiar estrito, preservação das entradas e métricas finais do caso de referência.
- **EVIDÊNCIAS:** 50 testes aprovados e [[experiments/calor/resultado-calor-implicito#Laço temporal|registro experimental]] com resíduo e erros.
- **METODOLOGIA:** seção 3.4 para o laço e seção 3.8 para a norma de parada e as métricas finais.
- **DECISÕES:** dar prioridade à tolerância quando satisfeita no último passo e calcular os diagnósticos do equilíbrio no experimento.
- **PENDÊNCIAS:** comparar precisão e tempo de execução com Euler explícito para um mesmo alvo de resíduo estacionário.
- **PRÓXIMO PASSO:** 5.7 — Experimento de comparação.

## 5.7 — Experimento de comparação

[FONTE] Danaila et al. (2007), *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.8.2, p. 274, Exercício 12.3, propõem comparar o tempo necessário para atingir o estado estacionário nos métodos implícito e explícito.

[DECISÃO DE IMPLEMENTAÇÃO] Usar a mesma malha periódica $20\times50$, a mesma fonte, $u^0=0$ e a mesma precisão dupla. Usar $\delta t_{\mathrm{exp}}=1/2050$ e $\delta t_{\mathrm{ADI}}=2/41$, correspondentes a $c_{\mathrm{fl}}=1$ e $100$ nos exercícios de referência. O experimento aplicará a ambos os métodos o primeiro atendimento de $\|f+\Delta_hu^n\|_\infty\leq10^{-5}$, com até 1000 avanços.

[DERIVAÇÃO] Para o modo do caso de referência, o resíduo após $n$ avanços a partir de zero é $G^n f$. Com $\lambda_h=\lambda_x+\lambda_y$, os fatores de amplificação são

$$
G_{\mathrm{exp}}=1-\delta t_{\mathrm{exp}}\lambda_h,\qquad
G_{\mathrm{ADI}}=1-\frac{\delta t_{\mathrm{ADI}}\lambda_h}
{(1+\delta t_{\mathrm{ADI}}\lambda_x/2)(1+\delta t_{\mathrm{ADI}}\lambda_y/2)}.
$$

Com os espaçamentos da malha, a primeira passagem pelo alvo é prevista em 637 avanços para Euler explícito e quatro para ADI. O número de avanços determina o tempo simulado $t_n=n\delta t$ de cada método.

[DECISÃO DE IMPLEMENTAÇÃO] Medir o tempo de execução com `perf_counter`, desde a preparação do avanço até a satisfação do alvo. O intervalo inclui a preparação do Thomas periódico uma vez por execução do ADI e a avaliação do resíduo em ambos os métodos. Amostrar uma execução de aquecimento e sete execuções medidas por método, alternando a ordem. Registrar a mediana, o intervalo das medidas e a razão entre as medianas. A construção do caso, a impressão e a avaliação dos erros ficarão fora do intervalo medido.

### Critérios definidos antes do código

- Confirmar a primeira passagem pelo alvo nos números de passos previstos. Relatar os resíduos finais observados, pois um avanço pode cruzar o alvo com margem diferente.
- Exigir erro máximo de até $3\times10^{-7}$ contra o equilíbrio discreto. Nesse modo, o alvo de resíduo corresponde a um erro de até $10^{-5}/\lambda_h\approx2{,}04\times10^{-7}$. Contra o equilíbrio contínuo, manter os limites $L_2$ normalizado de $0{,}005$ e $L_\infty$ de $0{,}01$.
- Registrar sete medidas positivas e finitas por método. A conclusão de desempenho usará os tempos observados para essa malha e essa execução.
- Aprovar a suíte Python e repetir a validação do laço implícito da 5.6.

### Implementação e validação

[DECISÃO DE IMPLEMENTAÇÃO] `experiments/calor/compara_calor.py` reutiliza os avanços validados e aplica o mesmo laço de avaliação do resíduo a ambos. O código dos solucionadores permanece separado das medições.

[RESULTADO EXPERIMENTAL] Euler explícito atingiu o alvo em 637 passos com resíduo de $9{,}954521111410\times10^{-6}$. O ADI atingiu o mesmo alvo em quatro passos com resíduo de $1{,}945148973448\times10^{-6}$. As medianas foram $0{,}1398584$ s e $0{,}0118369$ s, respectivamente, e os 50 testes passaram. [[experiments/calor/resultado-desempenho-calor#Euler explícito e ADI até o equilíbrio|Registro experimental]]

### Checkpoint da microetapa 5.7 e da etapa 5

- **STATUS:** concluída nos casos testados.
- **IMPLEMENTADO:** comparação reproduzível de Euler explícito e ADI até um alvo comum de resíduo.
- **VALIDADO:** primeira passagem prevista pelo alvo, erros contra os dois equilíbrios, medições de tempo e regressão da microetapa 5.6.
- **EVIDÊNCIAS:** 50 testes aprovados e [[experiments/calor/resultado-desempenho-calor#Euler explícito e ADI até o equilíbrio|registro experimental]] com as amostras de tempo.
- **METODOLOGIA:** seções 3.8 e 3.9 para o protocolo e o ambiente. Resultados nas seções 4.4 e 4.8.
- **DECISÕES:** usar resíduo estacionário comum e mediana de sete medições por método, incluindo a preparação dos sistemas.
- **PENDÊNCIAS:** a comparação caracteriza o caso do calor na malha $20\times50$. Outros tamanhos, casos físicos e Fortran pertencem às etapas seguintes.
- **PRÓXIMO PASSO:** Etapa 6 — Poisson periódico.

## Revisão pós-auditoria

[DERIVAÇÃO] Para difusividade constante $\kappa\geq0$, a forma incremental usa $b^n=\delta t(f+\kappa\Delta_hu^n)$ e $A_d=I-(\kappa\delta t/2)D_{dd,h}$ para $d\in\{x,y\}$. Assim, $\beta_d=\kappa\delta t/(2h_d^2)$. A preparação deve registrar dimensões, espaçamentos, passo e difusividade. A validação compara todos esses valores com os usados na montagem do lado direito.

[DECISÃO DE IMPLEMENTAÇÃO] No Thomas, medir a magnitude do pivô em relação ao maior coeficiente em módulo da sua linha original em $T$. Aplicar o limiar relativo de $10^{-12}$ e rejeitar pivô exatamente nulo. O denominador da correção periódica é adimensional e mantém o limiar absoluto próprio. Nas varreduras do ADI, manter as recorrências sequenciais e aplicar cada operação simultaneamente aos lados direitos independentes.

[DECISÃO DE IMPLEMENTAÇÃO] Expor o histórico de $\varepsilon_n$ e o resíduo final $\|f+\kappa\Delta_hu\|_\infty$. Quando solicitado, exigir também um limite para esse resíduo antes de indicar parada por tolerância. Registrar as correções de leitura das páginas 260–261 e do Exercício 12.1 na fundamentação.

### Critérios definidos antes da revisão

- Rejeitar preparações incompatíveis em qualquer parâmetro e validar o avanço com $\kappa\ne1$ contra a amplitude discreta. Verificar também o limite $\kappa=0$.
- Rejeitar entradas não finitas no Thomas. Comparar sistemas escalados e múltiplos lados direitos com soluções de referência, preservando os dados recebidos e os diagnósticos de pivô e denominador.
- Exercitar a parada com resíduo requerido e o caso de passo muito pequeno da auditoria. A regressão da configuração original do Exercício 12.3 deve reproduzir a parada em cinco avanços. Conferir o último valor do histórico com a norma retornada.
- Versionar ensaios de conservação da média, estabilidade modal, ordem temporal, ordem espacial e erro da fatoração. Exigir ordem observada de 1,9 a 2,1 nos refinamentos temporal e espacial.
- Comparar as varreduras por sistema e em lote nas malhas $20\times50$, $40\times100$ e $80\times200$. Exigir concordância numérica e reportar sete amostras por método com preparação comum. O ganho de tempo será apurado pelo experimento.

### Evidências da revisão

[RESULTADO EXPERIMENTAL] Os 61 testes passaram. Os refinamentos confirmaram ordem próxima de dois no tempo e no espaço. A diferença máxima entre as resoluções por sistema e em lote foi zero nas três malhas medidas. A solução em lote reduziu a mediana de tempo das duas varreduras por fatores de $6{,}19$, $10{,}74$ e $18{,}74$, respectivamente. [[experiments/calor/resultado-desempenho-calor#Varreduras por sistema e em lote|Registro experimental da revisão]]

[DECISÃO DE IMPLEMENTAÇÃO] O fluxo térmico aceita `kappa` e `residual_tol` como parâmetros opcionais. O padrão permanece $\kappa=1$ para o Exercício 12.3. O laço retorna `epsilon_history` e `stationary_residual`. A rotina de produção usa duas chamadas em lote, e o código por sistema é a referência usada no experimento comparativo. As correções de leitura do capítulo 12 estão na [[docs/monografia/capitulos/2-fundamentação/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas#Correções de leitura do capítulo 12|fundamentação]].

## Checkpoint retrospectivo para a redação (R1)

Síntese documental das microetapas 5.1–5.7 e da revisão posterior, sem reexecutar ensaios.

**🟢 CHECKPOINT — RETROSPECTIVO**
- **STATUS:** CONCLUÍDA nos casos térmicos, sistemas e malhas registrados.
- **IMPLEMENTADO:** fatoração ADI incremental com Thomas periódico preparado e solução em lote.
- **VALIDADO:** 61 testes na revisão; ordens próximas de dois no espaço e no tempo; resultados em lote iguais aos da referência por sistema nas três malhas.
- **EVIDÊNCIAS:** [calor implícito](../../../experiments/calor/resultado-calor-implicito.md) e [comparação de desempenho](../../../experiments/calor/resultado-desempenho-calor.md); no alvo estacionário comum, 637 passos explícitos e quatro ADI.
- **METODOLOGIA:** 3.3, 3.4, 3.6 e 3.8; fundamentação em 2.4 e 2.6, resultados em 4.1.
- **DECISÕES:** comparar métodos com o mesmo resíduo alvo; preparação comum e varreduras em lote.
- **PENDÊNCIAS:** ganhos medidos no calor não quantificam o ganho do solver completo; manter explícitas as correções de leitura do livro.
- **PRÓXIMO PASSO:** etapa 6 — Poisson periódico, já registrada separadamente.
