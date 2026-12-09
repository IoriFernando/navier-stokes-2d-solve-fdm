# Validação dos termos convectivos conservativos

**Microetapa 8.4 · 2026-12-09**

**Seções da monografia** — 2.4, 3.3, 3.6 e 3.8.

## Formulação e hipóteses

[FONTE] Danaila, Joly, Kaber e Postel, *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.5, passo A, p. 258, equações (12.31) e (12.32). No exemplar local, o desenvolvimento de $\partial_y(v^2)$ imprime $u(i,j-1)$ na média do lado sul. A componente correta nessa média é $v(i,j-1)$, pois ambos os termos representam o fluxo de $v^2$. [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] Para $\mathbf q=(u,v)$, o termo conservativo é $-\nabla\cdot(\mathbf q\otimes\mathbf q)$. Na malha cartesiana uniforme e periódica do projeto, $u_{i,j}$ ocupa a face oeste, $v_{i,j}$ a face sul e $p_{i,j}$ o centro. As médias de velocidades adjacentes dão os fluxos normais no centro e o fluxo misto no vértice sudoeste.

$$
F_{xx,i,j}=\left(\tfrac{u_{i,j}+u_{i+1,j}}{2}\right)^2,\qquad
F_{yy,i,j}=\left(\tfrac{v_{i,j}+v_{i,j+1}}{2}\right)^2,\qquad
F_{xy,i,j}=\tfrac{u_{i,j}+u_{i,j-1}}{2}\,\tfrac{v_{i,j}+v_{i-1,j}}{2}.
$$

$$
\begin{aligned}
H_{u,i,j}&=-\frac{F_{xx,i,j}-F_{xx,i-1,j}}{\Delta x}
            -\frac{F_{xy,i,j+1}-F_{xy,i,j}}{\Delta y},\\
H_{v,i,j}&=-\frac{F_{xy,i+1,j}-F_{xy,i,j}}{\Delta x}
            -\frac{F_{yy,i,j}-F_{yy,i,j-1}}{\Delta y}.
\end{aligned}
$$

As médias no ponto médio e as diferenças centradas entre fluxos têm erro de truncamento $O(\Delta x^2+\Delta y^2)$ para campos suaves. Cada fluxo de uma diferença periódica aparece com sinais opostos na soma global da mesma componente. Logo, $\Delta x\Delta y\sum_{i,j}H_{u,i,j}$ e $\Delta x\Delta y\sum_{i,j}H_{v,i,j}$ são nulos em aritmética exata para quaisquer velocidades periódicas, inclusive para campos com divergência não nula.

[DECISÃO DE IMPLEMENTAÇÃO] `convective_terms(u, v, grid)` usa a forma `(Nx, Ny)`, eixo 0 para $x$, eixo 1 para $y$ e vizinhos com `np.roll`. Cria $F_{xy}$ uma vez e o usa nas duas componentes. A validação de campo real, finito e `float64` reutiliza a dos operadores escalonados.

## Configuração e critérios

[DECISÃO DE IMPLEMENTAÇÃO] Para medir a convergência, amostrar $u=\sin x\cos y$ na face oeste e $v=-\cos x\sin y$ na face sul, em $[0,2\pi]^2$. O campo contínuo é solenoidal, de modo que a forma conservativa equivale a $-(\mathbf q\cdot\nabla)\mathbf q$. As referências são $H_u=-\sin x\cos x$ na face oeste e $H_v=-\sin y\cos y$ na face sul. Usar $16\times32$, $32\times64$, $64\times128$ e $128\times256$. Calcular $E_2=\sqrt{\Delta x\Delta y\sum_{i,j}e_{i,j}^2}$ e $p=\log_2(E_{2,h}/E_{2,h/2})$. Exigir erros finitos, positivos e ordem $p>1{,}9$ para ambas as componentes em todos os pares sucessivos.

[DECISÃO DE IMPLEMENTAÇÃO] Para a conservação, gerar amostras independentes com distribuição uniforme em $[-1,1]$ e semente `2026`, nos domínios de dimensões $(2{,}3,1{,}7)$ e $(1{,}7,3{,}2)$, em malhas $13\times9$ e $8\times15$. Usar $R_u=\Delta x\Delta y\lvert\sum H_u\rvert$ e $R_v=\Delta x\Delta y\lvert\sum H_v\rvert$, com soma por `math.fsum`. Os limites são $32\epsilon_{64} L_x L_y S_u$ e $32\epsilon_{64} L_x L_y S_v$, onde $U=\|u\|_\infty$, $V=\|v\|_\infty$, $S_u=U^2/\Delta x+UV/\Delta y$ e $S_v=UV/\Delta x+V^2/\Delta y$. Cada escala majora os fluxos divididos pelos espaçamentos. O fator 32 acompanha a margem de arredondamento usada nos testes de divergência periódica.

## Reprodução

**Ambiente** — Windows x64, Python 3.12.10 e NumPy 2.3.5. A revisão de referência foi `964e3c6`. Na execução foi usado o Python portátil por caminho absoluto. Com o Python disponível no `PATH`, execute na raiz:

```powershell
python -B -X utf8 -W error -m experiments.operadores.valida_conveccao
python -B -X utf8 -W error -m unittest discover -s tests -p test_convection.py -v
python -B -X utf8 -W error -m unittest discover -s tests
```

O [experimento](valida_conveccao.py) gera as tabelas abaixo. Os [testes](../../tests/test_convection.py) reaproveitam as medições de convergência e conservação e comparam o operador com um estêncil escalar independente, com índices por módulo. O caso de borda força o uso simultâneo dos vizinhos oeste e sul através do contorno periódico.

## Resultados

[RESULTADO EXPERIMENTAL] Os erros abaixo usam a norma $L_2$ discreta integral. A ordem de cada linha compara a malha com a linha anterior.

| Malha | $E_2(H_u)$ | $E_2(H_v)$ | Ordem de $H_u$ | Ordem de $H_v$ |
| --- | ---: | ---: | ---: | ---: |
| $16\times32$ | 1,480689300e−1 | 6,263493946e−2 | — | — |
| $32\times64$ | 3,779968093e−2 | 1,589235550e−2 | 1,96982298 | 1,97863468 |
| $64\times128$ | 9,499505485e−3 | 3,987860065e−3 | 1,99244974 | 1,99464628 |
| $128\times256$ | 2,377986200e−3 | 9,978908871e−4 | 1,99811207 | 1,99866081 |

[RESULTADO EXPERIMENTAL] Os resíduos globais ponderados pela área da célula foram:

| Malha | $R_u$ | $R_v$ | Limite de $R_u$ | Limite de $R_v$ |
| --- | ---: | ---: | ---: | ---: |
| $13\times9$ | 4,266767376e−17 | 6,121883627e−17 | 2,979756319e−13 | 2,899190783e−13 |
| $8\times15$ | 8,084273991e−17 | 8,556118776e−17 | 3,609168013e−13 | 3,582165122e−13 |

[RESULTADO EXPERIMENTAL] Os **9 testes novos** passaram. A suíte completa aprovou **122 testes**, incluindo os 113 anteriores, com **0 falhas, 0 erros e 0 ignorados**. Os avisos do Python foram tratados como erros.

[INTERPRETAÇÃO] A menor ordem observada foi 1,96982298, acima do critério de 1,9. Os resíduos dos fluxos estão dentro dos limites de arredondamento para ambas as componentes. Os resultados aprovam a microetapa 8.4 para o operador espacial isolado em malha uniforme e periódica. A estabilidade temporal e as propriedades do avanço completo pertencem a validações próprias.

## Evidências gráficas

[DECISÃO DE IMPLEMENTAÇÃO] A execução do [experimento](valida_conveccao.py) gera as três figuras automaticamente com o [módulo gráfico](visualiza_conveccao.py). As tabelas e as figuras usam as mesmas medições. Os arquivos PNG de 300 DPI ficam em `figures/png/` e os PDFs vetoriais em `figures/pdf/`, ambos relativos a este registro. A geração usou Matplotlib 3.10.7, backend `Agg`, no ambiente descrito acima.

### Convergência espacial

![Erros L2 de Hu e Hv nas quatro malhas e reta de referência de segunda ordem](figures/png/conveccao_convergencia.png)

[PDF vetorial da convergência espacial](figures/pdf/conveccao_convergencia.pdf)

[INTERPRETAÇÃO] Os pontos representam os erros $L_2$ integrais nas quatro malhas em função de $h=\max(\Delta x,\Delta y)$. A reta tracejada tem inclinação 2 em escala log-log e foi deslocada verticalmente para facilitar a leitura. As curvas de ambas as componentes se aproximam dessa inclinação à medida que a malha é refinada.

### Comparação espacial dos termos convectivos

![Soluções analítica e numérica e erro absoluto de Hu e Hv na malha 128 por 256](figures/png/conveccao_comparacao.png)

[PDF vetorial da comparação espacial](figures/pdf/conveccao_comparacao.pdf)

[INTERPRETAÇÃO] Cada linha compara, da esquerda para a direita, o termo analítico, o numérico e o erro absoluto. $H_u$ é desenhado nas coordenadas das faces oeste e $H_v$ nas coordenadas das faces sul. A primeira face periódica é repetida na borda oposta somente para fechar o desenho. Os painéis analítico e numérico de cada linha compartilham uma escala simétrica. Os dois mapas de erro compartilham uma escala própria, que revela a distribuição do erro sem alterar os valores por face.

### Conservação global

![Resíduos globais de Hu e Hv e seus limites de arredondamento em escala logarítmica](figures/png/conveccao_conservacao.png)

[PDF vetorial da conservação global](figures/pdf/conveccao_conservacao.pdf)

[INTERPRETAÇÃO] Os círculos representam os resíduos globais ponderados pela área da célula e os traços horizontais indicam os limites correspondentes. Em ambas as malhas, todos os resíduos ficam mais de três ordens de grandeza abaixo dos respectivos limites. O eixo vertical é logarítmico.

[RESULTADO EXPERIMENTAL] A reexecução reproduziu os erros, ordens e resíduos das tabelas acima. Os 9 testes específicos e os 122 testes da suíte de regressão passaram novamente, com avisos tratados como erros.
