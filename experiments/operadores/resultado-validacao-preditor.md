# Validação do preditor incremental de velocidades

**Microetapa 8.8 · 2026-12-09**

**Seções da monografia** — 2.4, 3.3, 3.4, 3.6 e 3.8.

## Formulação

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12, seção 12.3, p. 254, equação (12.9), e seção 12.5, pp. 258–259, equações (12.33)–(12.36). A primeira equação combina pressão explícita, convecção AB2 e difusão por Crank–Nicolson no avanço provisório. As demais introduzem o incremento e as duas varreduras periódicas. [Capítulo 12](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12)

[DERIVAÇÃO] Escrever $\mathbf q=(u,v)$, $\delta\mathbf q=\mathbf q^*-\mathbf q^n$ e $\alpha=\delta t/(2\mathrm{Re})$. Na forma direta, o lado direito é $(I+\alpha\Delta_h)\mathbf q^n+\delta t(-G_hp^n+H_{\rm AB2})$ e a incógnita é $\mathbf q^*$, com operador $I-\alpha\Delta_h$. Substituir $\mathbf q^*=\mathbf q^n+\delta\mathbf q$ produz o sistema incremental com o mesmo operador e o lado direito

$$
b=\delta t\left[-G_hp^n+H_{\rm AB2}+\frac{\Delta_h\mathbf q^n}{\mathrm{Re}}\right].
$$

[DERIVAÇÃO] Em malha cartesiana uniforme e periódica, $\Delta_h=D_{xx}+D_{yy}$ e as duas direções comutam. A fatoração ADI troca o operador de Helmholtz por

$$
(I-\alpha D_{xx})(I-\alpha D_{yy})=I-\alpha\Delta_h+\alpha^2D_{xx}D_{yy}.
$$

Logo, com o mesmo incremento e lado direito, $R_{\rm fatorado}=R_{\rm Helmholtz}+\alpha^2D_{xx}D_{yy}\delta\mathbf q$. Para os campos e a malha fixos no experimento B, $b=O(\delta t)$ e $\delta\mathbf q=O(\delta t)$ quando $\delta t\to0$. O termo misto é então $O(\delta t^3)$ em valor absoluto e $O(\delta t^2)$ após divisão pela norma de $b$.

[DECISÃO DE IMPLEMENTAÇÃO] A malha armazena $u$ e $v$ nas faces oeste e sul e $p$ no centro. O preditor reutiliza `convective_terms`, `adams_bashforth`, `pressure_gradient`, `laplacian`, `prepare_adi` e `solve_adi`. O ADI recebe `kappa=1/Re`, seu parâmetro de difusividade. Uma preparação é compartilhada entre os dois incrementos e pode ser fornecida pelo chamador para reutilização. Na partida, fornecer ambos os históricos como `None`; nos demais avanços, fornecer os dois campos anteriores. O retorno contém $u^*,v^*$ e os termos convectivos **atuais**. O preditor usa $p^n$ como entrada e entrega as velocidades intermediárias.

## Casos e critérios definidos antes da execução

[DECISÃO DE IMPLEMENTAÇÃO] No **experimento A**, usar $64\times64$, domínio $[0,2\pi]^2$, $\mathrm{Re}=10$, pressão nula, $v_0=0$ e $u_0=\sin y$ nas faces oeste. Integrar o preditor até $t=1$ com $\delta t=1/10,1/20,1/40,1/80,1/160$. No problema exato, apenas $D_{yy}$ atua sobre $u$, de modo que o termo misto da fatoração se anula. Comparar o resultado com $e^{-t/\mathrm{Re}}u_0$ e com $e^{\lambda_h t/\mathrm{Re}}u_0$, com $\lambda_h=-4\sin^2(\Delta y/2)/\Delta y^2$. Calcular $E_2=\sqrt{\Delta x\Delta y\sum|u-u_{\rm ref}|^2}$ e exigir $\log_2(E_2(\delta t)/E_2(\delta t/2))>1{,}9$ em todos os pares temporais face à referência semidiscreta. A amplitude normalizada é $\langle u,u_0\rangle/\langle u_0,u_0\rangle$.

[DECISÃO DE IMPLEMENTAÇÃO] No **experimento B**, fixar a malha $8\times6$, o domínio $[0,2{,}3]\times[0,1{,}7]$, $\mathrm{Re}=10$ e os campos periódicos de velocidade, pressão e histórico. Usar a mesma sequência de passos do experimento A, com um avanço por configuração. Verificar cada componente com matrizes densas das diferenças direcionais. Medir as normas máximas dos dois resíduos, do termo misto e do erro da identidade. Normalizar os resíduos e o erro da identidade por $\|b\|_\infty$, positivo para ambas as componentes ensaiadas. Exigir limites normalizados de $10^{-12}$ para o sistema fatorado e para a identidade, em linha com o ensaio do ADI da Etapa 5 e com a margem para recuperar $\delta\mathbf q$ pela subtração $\mathbf q^*-\mathbf q^n$.

## Reprodução

**Ambiente** — Windows x64, Python 3.12.10, NumPy 2.3.5 e Matplotlib 3.10.7, backend `Agg`. Na execução, o Python portátil foi chamado por caminho absoluto. Com o Python disponível no `PATH`, execute na raiz:

```powershell
python -B -X utf8 -W error -m unittest discover -s tests
python -B -X utf8 -W error -m unittest discover -s tests -p test_predictor.py -v
python -B -X utf8 -W error -m experiments.operadores.valida_preditor
```

O primeiro comando foi executado antes e depois da implementação. O [experimento](valida_preditor.py) calcula as tabelas e as figuras com os mesmos dados. Os [testes](../../tests/test_predictor.py) incluem a montagem independente dos lados direitos, a comparação contra `numpy.linalg.solve` com a matriz de Kronecker do sistema fatorado e a reutilização da preparação do ADI.

## Resultados

### A — Difusão isolada

[RESULTADO EXPERIMENTAL] As ordens comparam linhas sucessivas na referência semidiscreta. A norma máxima de $v$ em $t=1$ foi zero nos cinco ensaios.

| $\delta t$ | $L_2$ semidiscreto | $L_2$ contínuo | Ordem temporal | Amplitude em $t=1$ |
| ---: | ---: | ---: | ---: | ---: |
| $1/10$ | 3,342326121e−6 | 3,194564458e−4 | — | 0,9049093209986 |
| $1/20$ | 8,355724053e−7 | 3,219631995e−4 | 2,00001575 | 0,9049098852164 |
| $1/40$ | 2,088925311e−7 | 3,225898793e−4 | 2,00000394 | 0,9049100262689 |
| $1/80$ | 5,222309673e−8 | 3,227465488e−4 | 2,00000100 | 0,9049100615319 |
| $1/160$ | 1,305577122e−8 | 3,227857161e−4 | 2,00000033 | 0,9049100703477 |

[INTERPRETAÇÃO] A referência semidiscreta isola o erro de integração temporal. A referência contínua também contabiliza o erro espacial da malha fixa, que predomina à medida que $\delta t$ diminui. A amplitude do modo decai de 1 para aproximadamente 0,90491, conforme a difusão do problema semidiscreto.

### B — Fatoração ADI

[RESULTADO EXPERIMENTAL] As colunas representam normas máximas absolutas. $M$ designa $\alpha^2D_{xx}D_{yy}\delta\mathbf q$ e $E_I$ é a norma máxima de $R_{\rm fatorado}-(R_{\rm Helmholtz}+M)$.

| $\delta t$ | Componente | $\|b\|_\infty$ | $\|R_{\rm fatorado}\|_\infty$ | $\|R_{\rm Helmholtz}\|_\infty$ | $\|M\|_\infty$ | $E_I$ |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| $1/10$ | $u$ | 2,961181105e−1 | 8,326672685e−17 | 9,225326443e−4 | 9,225326443e−4 | 4,195862408e−17 |
| $1/10$ | $v$ | 1,517834664e−1 | 9,714451465e−17 | 7,283806255e−4 | 7,283806255e−4 | 2,623769257e−17 |
| $1/20$ | $u$ | 1,480590552e−1 | 6,938893904e−17 | 1,299332780e−4 | 1,299332780e−4 | 1,079797601e−17 |
| $1/20$ | $v$ | 7,589173319e−2 | 4,510281038e−17 | 1,021033384e−4 | 1,021033384e−4 | 2,294442848e−17 |
| $1/40$ | $u$ | 7,402952761e−2 | 6,938893904e−17 | 1,731277988e−5 | 1,731277988e−5 | 1,105335645e−17 |
| $1/40$ | $v$ | 3,794586659e−2 | 3,122502257e−17 | 1,356999501e−5 | 1,356999501e−5 | 7,848607289e−18 |
| $1/80$ | $u$ | 3,701476381e−2 | 5,724587471e−17 | 2,236962696e−6 | 2,236962696e−6 | 6,321724523e−18 |
| $1/80$ | $v$ | 1,897293330e−2 | 2,602085214e−17 | 1,751044682e−6 | 1,751044682e−6 | 5,897678653e−18 |
| $1/160$ | $u$ | 1,850738190e−2 | 5,204170428e−17 | 2,843783739e−7 | 2,843783739e−7 | 3,505922308e−18 |
| $1/160$ | $v$ | 9,486466649e−3 | 4,553649124e−17 | 2,224551104e−7 | 2,224551104e−7 | 2,469868665e−18 |

[RESULTADO EXPERIMENTAL] O maior resíduo fatorado normalizado foi $4{,}800152990\times10^{-15}$. O maior erro normalizado da identidade foi $3{,}108469608\times10^{-16}$. Ambos ficaram abaixo de $10^{-12}$.

| Refinamento | Ordem observada de $\|R_{\rm Helmholtz,u}\|_\infty$ | Ordem observada de $\|R_{\rm Helmholtz,v}\|_\infty$ |
| --- | ---: | ---: |
| $1/10\to1/20$ | 2,82782899 | 2,83466251 |
| $1/20\to1/40$ | 2,90786168 | 2,91153794 |
| $1/40\to1/80$ | 2,95222429 | 2,95413239 |
| $1/80\to1/160$ | 2,97565754 | 2,97662975 |

[INTERPRETAÇÃO] O resíduo de Helmholtz acompanha o termo misto e tende à terceira ordem absoluta. Como $\|b\|_\infty$ é proporcional a $\delta t$ neste ensaio, as ordens do resíduo relativo são uma unidade menores e se aproximam de dois. O resíduo do sistema efetivamente resolvido pelo ADI permanece na escala de arredondamento.

[RESULTADO EXPERIMENTAL] A linha de base aprovou **132 testes**. Após a implementação, os **12 testes novos** e os **144 testes da suíte completa** passaram, com **0 falhas, 0 erros e 0 ignorados**. Os avisos do Python foram tratados como erros.

## Evidências gráficas

[DECISÃO DE IMPLEMENTAÇÃO] Os PNGs são gerados com 300 DPI em `figures/png/` e os PDFs vetoriais em `figures/pdf/`. Nas figuras espaciais, os valores de $u$ são desenhados nas coordenadas das faces oeste e a primeira face é repetida na borda oposta para fechar o período.

### Convergência temporal

![Erro L2 contra a solução semidiscreta e referência de segunda ordem](figures/png/preditor_convergencia.png)

[PDF vetorial da convergência](figures/pdf/preditor_convergencia.pdf)

[INTERPRETAÇÃO] A inclinação dos pontos acompanha a reta de referência $O(\delta t^2)$ em escala log-log.

### Comparação espacial

![Soluções semidiscreta e numérica e erro absoluto do campo u no tempo final](figures/png/preditor_comparacao.png)

[PDF vetorial da comparação](figures/pdf/preditor_comparacao.pdf)

[INTERPRETAÇÃO] Para $\delta t=1/10$ e $t=1$, as duas soluções são apresentadas na mesma escala. A barra própria de erro revela a diferença na ordem de $10^{-7}$ em amplitude local.

### Dissipação do modo em y

![Decaimento da amplitude e diferença entre a referência semidiscreta e o preditor](figures/png/preditor_dissipacao.png)

[PDF vetorial da dissipação](figures/pdf/preditor_dissipacao.pdf)

[INTERPRETAÇÃO] O painel esquerdo mostra o decaimento difusivo da amplitude relativa. O painel direito amplia a diferença assinada entre a amplitude semidiscreta e a numérica para $\delta t=1/10$.

### Resíduos da fatoração ADI

![Resíduos normalizados dos sistemas fatorado e de Helmholtz para u e v](figures/png/preditor_residuos_adi.png)

[PDF vetorial dos resíduos](figures/pdf/preditor_residuos_adi.pdf)

[INTERPRETAÇÃO] A linha pontilhada é o limite de aceitação do sistema fatorado. As curvas de Helmholtz mostram a diminuição do efeito do termo misto ao reduzir o passo.

## Parecer

[INTERPRETAÇÃO] A **microetapa 8.8 está aprovada**. A difusão isolada confirma a ordem temporal na malha fixa e o ensaio misto verifica o sistema fatorado e a identidade de resíduos. Essas evidências dizem respeito ao preditor, com pressão prescrita, na malha periódica. A estabilidade e a ordem temporal do avanço acoplado exigem validação própria.
