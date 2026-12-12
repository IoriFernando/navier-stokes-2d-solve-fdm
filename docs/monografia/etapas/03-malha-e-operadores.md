# Etapa 3 — malha e operadores de diferenças finitas

**Data do planejamento:** 2026-11-17  
**Estado:** etapa 3 concluída nos casos de validação registrados, incluindo a microetapa 3.4.  
**Roteiro:** [[docs/roteiro-de-desenvolvimento#4. ROADMAP DE IMPLEMENTAÇÃO (MICROETAPAS)|etapa 3]]  
**Etapa anterior:** [[docs/monografia/etapas/02-thomas-periodico|Thomas periódico]]

## Objetivo e dependências

[DECISÃO DE IMPLEMENTAÇÃO] Construir primeiro a malha e os índices periódicos; depois, implementar e validar isoladamente as derivadas, o Laplaciano, o gradiente, a divergência e a vorticidade. Esta etapa prepara a discretização espacial usada na equação do calor e, posteriormente, no método de projeção. A implementação continua em Python; a tradução para Fortran pertence à etapa 10.

[RESULTADO EXPERIMENTAL] As etapas 1 e 2 têm solução conhecida, comparação com NumPy, resíduo e testes registrados em [[experiments/tomas/resultado-validacao|Thomas convencional]] e [[experiments/tomas/resultado-validacao-periodico|Thomas periódico]]. A etapa 2 foi reverificada em 2026-11-17 na [[docs/monografia/etapas/02-thomas-periodico|nota correspondente]]. Esses resultados liberam o planejamento da etapa 3, mas não validam seus operadores.

## Fundamentação teórica — microetapa 3.0

[FONTE] Ferziger e Perić, *Computational Methods for Fluid Dynamics*, 3ª edição (2002), seção 7.2.2, pp. 166–167, fundamentam a localização escalonada de pressão e componentes da velocidade e sua relação com o acoplamento pressão–velocidade. O exemplar da 3ª edição está em `docs/referencias/Computational methods for fluid dynamics.pdf`; a referência bibliográfica está em [[docs/referencias/zz-referencias|zz-referencias.md]].

[FONTE] Danaila, Joly, Kaber e Postel, *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.4, pp. 255–256, descrevem domínio retangular, malhas primária e secundária, posições de $u$, $v$ e $p$ e contorno periódico; a seção 12.5, pp. 256–257, apresenta os índices periódicos. O trecho está em `docs/referencias/`. LeVeque, *Finite Difference Methods for Ordinary and Partial Differential Equations: Steady-State and Time-Dependent Problems* (2007), capítulo 1, seções 1.1–1.3, pp. 5–9, fundamenta as aproximações por Taylor e os erros de truncamento; as seções e páginas foram conferidas no exemplar local.

[DERIVAÇÃO] O [[docs/monografia/capitulos/cap2/2.3-metodo-das-diferencas-finitas|Capítulo 2.3]] deriva por Taylor as diferenças progressiva e regressiva, com erro $O(h)$, e as diferenças centrais de primeira e segunda derivadas, com erro $O(h^2)$. Também deriva a diferença centrada entre posições deslocadas de meio passo, usada no gradiente, na divergência e na vorticidade. A [[docs/monografia/capitulos/cap2/2.4-discretizacao-espacial-e-temporal|seção 2.4]] relaciona essas fórmulas à malha escalonada e à periodicidade. As escolhas de domínio, posições e operadores estão nas seções 3.2–3.3 da metodologia; a seção 3.1 será completada quando o problema físico do solver for definido.

O aceite da microetapa 3.0 exige: fontes identificadas por obra e seção; hipóteses de suavidade e periodicidade explícitas; derivação das fórmulas usadas abaixo e de seu erro de truncamento; convenção de índices e posições sem ambiguidade; correspondência entre fórmulas e módulos planejados; e casos analíticos, métricas e tolerâncias definidos antes do código. Esses itens estão registrados nas seções citadas e no critério de aceite abaixo. Nenhum resultado numérico é atribuído à fundamentação.

## Convenções e fórmulas previstas

[DECISÃO DE IMPLEMENTAÇÃO] Adotar como convenção inicial o domínio periódico $[0,L_x)\times[0,L_y)$, com $L_x,L_y>0$, $N_x,N_y\geq3$ células e posições periódicas distintas por direção e $\Delta x=L_x/N_x$, $\Delta y=L_y/N_y$. Não duplicar o ponto final de cada direção nos arrays. Usar índices Python $i=0,\ldots,N_x-1$ e $j=0,\ldots,N_y-1$, com vizinhos $i\pm1$ e $j\pm1$ calculados módulo $N_x$ e $N_y$.

[DERIVAÇÃO] Há $N_y$ intervalos de largura $\Delta y$ ao percorrer o período: do nó $j=0$ até o nó virtual $j=N_y$ em $y=L_y$, que coincide com $j=0$. Portanto, $N_y\Delta y=L_y$. A fórmula $L_y/(n_y-1)$ seria usada se $n_y$ contasse ambos os extremos como nós da descrição da malha; essa diferença não decorre de iniciar os índices em zero. Vale igualmente para a direção $x$.

[DECISÃO DE IMPLEMENTAÇÃO] Na malha escalonada, situar $p_{i,j}$ no centro $((i+1/2)\Delta x,(j+1/2)\Delta y)$, $u_{i,j}$ na face vertical $(i\Delta x,(j+1/2)\Delta y)$ e $v_{i,j}$ na face horizontal $((i+1/2)\Delta x,j\Delta y)$. Cada array terá forma $(N_x,N_y)$, com o primeiro eixo associado a $x$ e o segundo a $y$, conforme a metodologia 3.2. A convenção representa apenas a posição espacial; não define ainda o avanço temporal ou as condições iniciais do solver.

[DECISÃO DE IMPLEMENTAÇÃO] Nas expressões dos operadores, $u(i,j)$ e $v(i,j)$ indicam os valores desses arrays nas posições de face já definidas, equivalentes a $u_{i,j}$ e $v_{i,j}$ na descrição da malha.

[DERIVAÇÃO] Para uma grandeza escalar $f$ nos pontos de uma mesma malha, as aproximações centrais são

$$
(D_x f)_{i,j}=\frac{f_{i+1,j}-f_{i-1,j}}{2\Delta x},\qquad
(D_{xx}f)_{i,j}=\frac{f_{i+1,j}-2f_{i,j}+f_{i-1,j}}{\Delta x^2},
$$

[DERIVAÇÃO] Aqui, $(D_x f)_{i,j}$ aproxima a primeira derivada $\partial_x f$ na posição de índices $(i,j)$, enquanto $(D_{xx}f)_{i,j}$ aproxima a segunda derivada $\partial_x^2 f$ na mesma posição. Há expressões análogas em $y$, e $\Delta_h f=D_{xx}f+D_{yy}f$ é o Laplaciano discreto, que soma as segundas derivadas nas duas direções. Os índices periódicos fornecem os vizinhos também nas bordas. A ordem da derivada não deve ser confundida com a ordem de precisão: estas diferenças centrais têm erro de truncamento $O(\Delta x^2)$ ou $O(\Delta y^2)$ para campos suaves.

[DERIVAÇÃO] Para a posição escalonada definida acima, usar diferenças entre centros adjacentes para o gradiente da pressão nas faces e diferenças entre faces adjacentes para a divergência no centro:

$$
(G_xp)_{i,j}=\frac{p_{i,j}-p_{i-1,j}}{\Delta x},\qquad
(G_yp)_{i,j}=\frac{p_{i,j}-p_{i,j-1}}{\Delta y},
$$

[DECISÃO DE IMPLEMENTAÇÃO] $(G_xp)_{i,j}$ e $(G_yp)_{i,j}$ são as aproximações das derivadas da pressão em $x$ e $y$. A primeira é calculada na face de $u$, e a segunda, na face de $v$.

$$
\boxed{
\operatorname{div}_h(u,v)_{i,j}
=
\frac{u(i+1,j)-u(i,j)}{\Delta x}
+
\frac{v(i,j+1)-v(i,j)}{\Delta y}
}
$$

[DERIVAÇÃO] $\operatorname{div}_h(u,v)_{i,j}$ aproxima $\partial_xu+\partial_yv$ no centro da célula usando as velocidades de faces opostas. Assim, aplicar a divergência ao gradiente discreto resulta algebricamente no Laplaciano de cinco pontos da pressão:

$$
\operatorname{div}_h(G_xp,G_yp)_{i,j}=
\frac{p_{i+1,j}-2p_{i,j}+p_{i-1,j}}{\Delta x^2}
+\frac{p_{i,j+1}-2p_{i,j}+p_{i,j-1}}{\Delta y^2}
=(\Delta_h p)_{i,j}.
$$

A vorticidade $\omega=\partial_xv-\partial_yu$ será avaliada nos vértices $(i\Delta x,j\Delta y)$ por

$$
\omega_{i,j}=\frac{v(i,j)-v(i-1,j)}{\Delta x}
-\frac{u(i,j)-u(i,j-1)}{\Delta y}.
$$

[DERIVAÇÃO] Portanto, $\omega_{i,j}$ representa a aproximação numérica, no vértice de índices $(i,j)$, da componente da vorticidade perpendicular ao plano.

**Correspondência com os módulos previstos:** `grid.py` representará $L_x,L_y,N_x,N_y$, os espaçamentos, as coordenadas primárias e secundárias e os vizinhos periódicos. `operators.py` receberá campos nessa convenção e calculará $D_x$, $D_y$, $\Delta_h$, $G_x$, $G_y$, $\operatorname{div}_h(u,v)$ e $\omega$; `tests/test_grid.py` e `tests/test_operators.py` verificarão, respectivamente, posições/índices e aproximações/identidades. Nenhum desses arquivos foi criado nesta microetapa teórica.

**Pseudocódigo conceitual da etapa 3:**

```text
Receber Lx, Ly, Nx, Ny; verificar comprimentos positivos e Nx, Ny ≥ 3
Calcular Δx = Lx/Nx, Δy = Ly/Ny e as coordenadas primárias e secundárias
Para cada índice (i, j), obter vizinhos por módulo Nx e Ny
Para cada campo escalar, avaliar diferenças centrais e Laplaciano
Para p, u e v nas posições escalonadas, avaliar gradiente, divergência e vorticidade
Comparar cada operador com os campos analíticos e verificar div_h(Gx p, Gy p) = Δh p
Registrar erros e critérios de aceite antes de integrar os operadores
```

## Sequência de trabalho

| Ordem | Entrega | Arquivos previstos | Validação antes de avançar |
| --- | --- | --- | --- |
| 3.0 | Fundamentação de diferenças finitas, malha e operadores | `docs/monografia/capitulos/cap2/02-fundamentacao.md`, `docs/monografia/capitulos/cap3/03-metodologia.md`, esta nota | Derivações, hipóteses, fontes e critérios de aceite completos e consistentes. |
| 3.1 | Domínio, coordenadas e índices periódicos | `src/python/grid.py`, `tests/test_grid.py` | Dimensões, espaçamentos, posições e vizinhos nas bordas, inclusive cantos. |
| 3.2 | Derivadas centrais e Laplaciano escalar | `src/python/operators.py`, `tests/test_operators.py` | Campo constante e funções periódicas com derivadas conhecidas. |
| 3.3 | Gradiente, divergência e vorticidade escalonados | mesmos módulos de operadores e testes | Posições e formas corretas; comparação analítica; $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$. |
| 3.4 | Experimento de refinamento e registro | `experiments/` e esta nota | Erros, ordem observada, comandos e ambiente registrados sem inventar valores. |

Cada linha só começa após a validação da anterior. Não integrar esses operadores à equação do calor ou ao solver de Navier–Stokes nesta etapa.

## Critério de aceite definido antes da implementação

Para os testes analíticos, usar funções periódicas suaves, por exemplo $f(x,y)=\sin(2\pi x)\sin(2\pi y)$ no domínio unitário, avaliadas nas posições próprias de cada variável. Usar $p=u=v=f$ como campos contínuos de referência, amostrados separadamente nas posições escalonadas, e comparar cada aproximação com a derivada analítica na posição de seu resultado. Para cada campo de erro $e_{i,j}$, calcular $L_2=\sqrt{\sum_{i,j}e_{i,j}^2/(N_xN_y)}$ e $L_\infty=\max_{i,j}|e_{i,j}|$, por componente quando necessário. Registrar ambas as normas nas malhas $16\times16$, $32\times32$ e $64\times64$; para cada operador aproximado com ordem 2, exigir erro finito e decrescente e ordem observada $p=\log_2(E_h/E_{h/2})\geq1{,}8$ entre as duas malhas mais finas, quando os erros forem não nulos. A tolerância da identidade discreta $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$ será $10^{-10}$ em norma máxima para esse caso unitário. Testar separadamente dimensões inválidas, incompatibilidade de formas e a periodicidade nas bordas.

Esses limites verificam os casos escolhidos; não constituem uma afirmação de convergência para qualquer campo ou malha. Se um critério falhar, registrar o erro e permanecer na operação correspondente até explicá-lo.

## Registro metodológico e evidências pendentes

[DECISÃO DE IMPLEMENTAÇÃO] As convenções de domínio e posição das variáveis alimentarão as seções [[docs/monografia/capitulos/cap3/3.1-problema-e-dominio-computacional|3.1]] e [[docs/monografia/capitulos/cap3/3.2-malha-e-condicoes-de-contorno|3.2]]. As fórmulas e escolhas de operadores alimentarão a seção [[docs/monografia/capitulos/cap3/3.3-formulacao-discretizada|3.3]]; o procedimento e as métricas, as seções 3.6 e 3.8. Valores observados pertencem a um registro experimental em `experiments/` e, depois de verificados, ao capítulo 4.

**Checkpoint teórico 3.0 concluído:** fontes e páginas foram conferidas; as hipóteses, derivações de Taylor, erros de truncamento, malha periódica, operadores previstos e critérios de validação estão registrados. A conclusão vale para a formulação teórica da etapa 3. Nenhum código, teste ou resultado numérico da etapa 3 foi produzido. A próxima microetapa é 3.1 — domínio, coordenadas e índices periódicos em Python, com validação isolada antes dos operadores.

## Checkpoint da microetapa 3.1 — malha e índices periódicos

[DECISÃO DE IMPLEMENTAÇÃO] `src/python/grid.py` implementa `create_grid` para $L_x,L_y,N_x,N_y$, espaçamentos e vetores de coordenadas primárias e secundárias. Os pares `p`, `u` e `v` indicam as coordenadas de cada campo escalonado, com forma $(N_x,N_y)$. `periodic_index` associa qualquer índice inteiro à posição equivalente módulo $N$, sem armazenar o extremo duplicado. Os testes isolados estão em `tests/test_grid.py`.

[RESULTADO EXPERIMENTAL] Em 2026-11-17, a partir da raiz do repositório, `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_grid.py -v` executou seis testes da malha com `OK`: espaçamentos, coordenadas e posições de $p$, $u$ e $v$; vizinhos nas duas bordas e nos cantos; comprimentos, dimensões e índice inválidos. `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v` executou 17 testes com `OK`, incluindo os 11 anteriores dos algoritmos de Thomas. O caso de coordenadas usa $L_x=2$, $L_y=3$, $N_x=4$, $N_y=3$, para verificar explicitamente $\Delta x=0{,}5$, $\Delta y=1$ e a ausência dos extremos duplicados.

[INTERPRETAÇÃO] Os casos executados atendem ao critério da microetapa 3.1: dimensões, espaçamentos, posições escalonadas e vizinhança periódica foram verificados isoladamente. Ainda não há implementação ou evidência de correção das derivadas, do Laplaciano ou dos operadores vetoriais. A próxima microetapa é 3.2 — derivadas centrais e Laplaciano escalar.

## Checkpoint da microetapa 3.2 — operadores escalares

[DECISÃO DE IMPLEMENTAÇÃO] `src/python/operators.py` contém `derivative_x`, `derivative_y` e `laplacian` para campos escalares periódicos de forma $(N_x,N_y)$. O eixo 0 corresponde a $x$ e o eixo 1 a $y$; `np.roll` realiza o retorno periódico. `tests/test_operators.py` verifica as funções isoladamente. O experimento reproduzível está em `experiments/operadores/valida_operadores_escalares.py`.

[RESULTADO EXPERIMENTAL] Em 2026-11-17, no ambiente Python 3.10.11 e NumPy 2.2.6, `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_operators.py -v` terminou com quatro testes `OK`. A suíte completa, executada por `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`, terminou com 21 testes `OK`. Campo constante, vizinhos periódicos, orientação dos eixos, formas inválidas e convergência foram verificados. O comando `.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalares` produziu as normas RMS e máxima nas malhas $16\times16$, $32\times32$ e $64\times64$, separadamente nas posições de $p$, $u$ e $v$; todos os valores estão em [[experiments/operadores/resultado-validacao-escalares|resultado-validacao-escalares.md]].

[INTERPRETAÇÃO] Os erros foram finitos e decrescentes nas três resoluções; a menor ordem observada entre as duas malhas mais finas foi $1{,}987464$, acima do critério $1{,}8$. A microetapa 3.2 está concluída nos casos testados. A próxima é 3.3 — gradiente, divergência e vorticidade escalonados, incluindo a identidade $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$.

## Checkpoint da microetapa 3.3 — operadores escalonados

[DECISÃO DE IMPLEMENTAÇÃO] `src/python/operators.py` agora inclui `pressure_gradient`, `divergence` e `vorticity`, com posições de saída nas faces de $u$ e $v$, nos centros e nos vértices, respectivamente. As entradas têm forma $(N_x,N_y)$ e são verificadas antes do cálculo. Os testes estão em `tests/test_operators.py`; o script reproduzível está em `experiments/operadores/valida_operadores_escalonados.py`.

[RESULTADO EXPERIMENTAL] Em 2026-11-17, com Python 3.10.11 e NumPy 2.2.6, `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_operators.py -v` terminou com nove testes `OK`, e `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v` terminou com 26 testes `OK`. O comando `.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalonados` registrou normas RMS e máxima nas malhas $16\times16$, $32\times32$ e $64\times64$, além do erro máximo da identidade $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$; os valores estão em [[experiments/operadores/resultado-validacao-escalonados|resultado-validacao-escalonados.md]]. Os testes também cobrem constantes, bordas periódicas, formas inválidas e a identidade em uma malha retangular.

[INTERPRETAÇÃO] Todos os erros das quatro saídas foram finitos e decrescentes; a menor ordem observada entre as duas malhas mais finas foi $1{,}994254$, acima do limite $1{,}8$. O maior desvio da identidade no domínio unitário foi $9{,}094947018\times10^{-13}$, abaixo de $10^{-10}$. A microetapa 3.3 está concluída nos casos testados. A próxima microetapa é 3.4 — consolidação do refinamento e do registro experimental da etapa 3.

## Checkpoint da microetapa 3.4 — consolidação da etapa 3

[DECISÃO DE IMPLEMENTAÇÃO] A [[experiments/operadores/resultado-validacao-etapa-3|síntese experimental]] reúne os critérios definidos antes da implementação e aponta para os dois registros com erros por operador e malha. A fundamentação de erro e ordem observada foi completada na seção 2.8; o procedimento de refinamento espacial está na metodologia 3.7. Os resultados verificados alimentam as seções 4.1, 4.4 e 4.5, sem repetir todas as tabelas dos experimentos.

[RESULTADO EXPERIMENTAL] Em 2026-11-17, os comandos `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`, `.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalares` e `.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalonados` foram repetidos. Os 26 testes terminaram com `OK`, e ambos os scripts reproduziram os valores registrados. Todos os erros RMS e máximos foram finitos e decrescentes nas malhas $16\times16$, $32\times32$ e $64\times64$. A menor ordem observada entre todos os operadores foi $1{,}987464$, acima do limite $1{,}8$; o maior desvio de $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$ foi $9{,}094947018\times10^{-13}$, abaixo do limite $10^{-10}$.

[INTERPRETAÇÃO] Os critérios da etapa 3 foram atendidos nos casos testados. A conclusão se limita aos componentes espaciais periódicos e ao campo analítico escolhido; não valida ainda avanço temporal ou escoamento de Navier–Stokes.

**Status:** concluída nos casos registrados.  
**Implementado:** malha periódica, derivadas centrais, Laplaciano, gradiente, divergência e vorticidade em Python.  
**Validado:** dimensões, posições, bordas, casos analíticos, ordem observada e identidade discreta.  
**Evidências:** 26 testes com `OK` e três registros em `experiments/operadores/`.  
**Metodologia:** seções 3.2–3.4 e 3.6–3.9; resultados nas seções 4.1, 4.4 e 4.5.  
**Decisões:** malha uniforme periódica sem extremos duplicados, campos de forma $(N_x,N_y)$ e normas RMS e máxima.  
**Pendências:** fundamentar e validar o avanço temporal da equação do calor na etapa 4.  
**Próximo passo:** etapa 4 — problema analítico da equação do calor, começando pela fundamentação teórica e pelo critério de validação.

## Checkpoint retrospectivo para a redação (R1)

Consolidação documental dos ensaios anteriores, sem repetir testes ou modificar operadores.

**🟢 CHECKPOINT — RETROSPECTIVO**
- **STATUS:** CONCLUÍDA nos campos periódicos e malhas testados.
- **IMPLEMENTADO:** malha escalonada e operadores escalares e vetoriais em Python.
- **VALIDADO:** 26 testes no encerramento da etapa; menor ordem observada `1,987464` e maior desvio de $D_hG_h=\Delta_h$ de `9,09e-13`.
- **EVIDÊNCIAS:** [síntese da etapa 3](../../../experiments/operadores/resultado-validacao-etapa-3.md) e registros de operadores escalares e escalonados na mesma pasta.
- **METODOLOGIA:** 3.2–3.4 e 3.6–3.8; resultados em 4.1.
- **DECISÕES:** domínio periódico sem pontos extremos duplicados e normas RMS e máxima.
- **PENDÊNCIAS:** essas ordens não demonstram convergência do solver acoplado; conferir as fontes ao redigir.
- **PRÓXIMO PASSO:** etapa 4 — equação do calor, já registrada separadamente.
