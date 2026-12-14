# Microetapa 9.10 — Consolidação da etapa 9

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12: equações 12.1–12.6 (pp. 252–253), Algoritmo 12.1 e equações 12.9–12.20 (pp. 253–255), equações 12.31–12.55 (pp. 258–263), 12.58–12.61 (pp. 264–265), 12.62–12.66 (pp. 266–267), Exercício 12.6 (p. 276) e Figuras 12.5–12.8 (pp. 280–283).

## 1. Auditoria matemática e computacional

| Elemento | Livro | Implementação Python | Situação |
|---|---|---|---|
| Equações adimensionais, $Re$ | 12.1–12.6 | $\nu=1/Re$ no ADI e na pressão | Conforme |
| Malha escalonada periódica | 12.21–12.30; $n_x=65$ pontos com duplicata periódica | $N=64$ células sem duplicata | Equivalente |
| Convecção $H$ | 12.31–12.32, fluxos centrados | `convection.py` | Conforme |
| AB2 + Crank–Nicolson | 12.9, 12.33; partida não especificada | `predictor.py`; Euler no 1º passo | Conforme; partida declarada |
| ADI | 12.34–12.43 | `adi.py`, $\beta=\Delta t/(2Re\,\Delta x^2)$ conferido por modo de Fourier | Conforme |
| Poisson | 12.44–12.52: FFT em $x$ e sistema em $y$ | FFT2 com os autovalores do mesmo Laplaciano discreto | Adaptação equivalente |
| Projeção e pressão | 12.53–12.55 | `projection.py` | Conforme |
| CFL | 12.58, máximo pontual | Soma dos máximos de $|u|/\Delta x$ e $|v|/\Delta y$ | Adaptação mais restritiva |
| Vorticidade | 12.59–12.60, nos vértices | `operators.vorticity` | Conforme |
| Condições iniciais | 12.62–12.66 | KH e dipolos; projeção inicial | Conforme; projeção é adaptação |
| Escalar passivo | 12.61, nos centros; "mesmo esquema" do momento, ao fim do passo | AB2/CN/ADI; $H_\chi^n=D_h(\chi^n\mathbf u^n)$ com velocidades projetadas | Conforme; pareamento temporal declarado |
| Acoplamento | Escalar não afeta o escoamento | $\chi$ não entra em `advance_step` | Conforme |

[RESULTADO EXPERIMENTAL] Nenhuma inconsistência entre equações e código foi encontrada. Os snapshots hidrodinâmicos com e sem escalar são idênticos elemento a elemento (registro de [comparação dos casos](comparacao-casos-completos.md)), o que confirma o acoplamento unidirecional.

## 2. Critérios numéricos das seis configurações

Malha $64\times64$, $Re=Pe=1000$ em todas. Domínio $2\times1$ nos casos 1–2 e $1\times1$ nos casos 3–4. Limites: divergência, deriva das médias de velocidade e deriva de massa do escalar $<10^{-10}$; CFL $\leq$ referência.

| Configuração | CFL ref./obs. | $\Delta t$ | Passos | $t_f$ | Div. máx. | Deriva médias | Deriva massa | $E_0\to E_f$ | $Z_0\to Z_f$ | $\chi$ mín./máx. | Numérica |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| 1 KH | 0,2 / 0,196361 | 0,0025 | 420 | 1,05 | $1{,}49\times10^{-13}$ | $2{,}3\times10^{-18}$ | $2{,}2\times10^{-16}$ | 0,245231 → 0,226673 | 14,6244 → 6,53347 | −0,063869 / 1,499797 | Aprovada |
| 2 KH | 0,1 / 0,089060 | 0,00147059 | 595 | 0,875 | $1{,}71\times10^{-13}$ | $2{,}3\times10^{-18}$ | $1{,}1\times10^{-16}$ | 0,241243 → 0,225052 | 14,6244 → 6,93854 | −0,000421 / 1,498926 | Aprovada |
| 3A, $\pm0{,}01$ | 0,4 / 0,399089 | 0,051345 | 40 | 2,0538 | $9{,}99\times10^{-16}$ | $7{,}4\times10^{-20}$ | $5{,}6\times10^{-17}$ | 1,30505e-4 → 4,8942e-5 | 0,0369426 → 0,00998124 | 0 / 1 | Aprovada |
| 3B, $\pm0{,}1$ | 0,4 / 0,399089 | 0,0051345 | 400 | 2,0538 | $7{,}11\times10^{-15}$ | $3{,}0\times10^{-18}$ | $5{,}6\times10^{-17}$ | 0,0130505 → 0,00507908 | 3,69426 → 0,915047 | −0,244017 / 1,150764 | Aprovada |
| 4A, $\pm0{,}01$ | 0,4 / 0,399727 | 0,051345 | 40 | 2,0538 | $1{,}11\times10^{-15}$ | $1{,}7\times10^{-19}$ | 0 | 2,62083e-4 → 1,0010e-4 | 0,072945 → 0,0199805 | 0 / 1 | Aprovada |
| 4B, $\pm0{,}1$ | 0,4 / 0,399727 | 0,0051345 | 400 | 2,0538 | $8{,}88\times10^{-15}$ | $4{,}1\times10^{-18}$ | $5{,}6\times10^{-17}$ | 0,0262083 → 0,00979471 | 7,2945 → 2,05015 | −0,243777 / 1,150788 | Aprovada |

[RESULTADO EXPERIMENTAL] Todos os campos salvos são finitos. Os tempos efetivos diferem dos solicitados em no máximo $\Delta t/2$. A massa de $\chi$ em cada snapshot coincide com o CSV até $10^{-12}$, e a vorticidade recalculada a partir de $u,v$ coincide com a salva até $10^{-12}$. Fora da faixa inicial, o escalar ultrapassou o mínimo em 0,063869 (caso 1), 0,000421 (caso 2), 0,244017 (3B) e 0,243777 (4B), e o máximo em 0,002204, 0,008533, 0,150764 e 0,150788. Em 3A e 4A, ficou em $[0,1]$. Nenhum *clipping* foi aplicado.

[INTERPRETAÇÃO] As oscilações de 3B e 4B (cerca de 24% abaixo de 0 e 15% acima de 1) vêm da faixa inicial descontínua transportada por um esquema centrado, que não preserva monotonicidade. Elas não afetam a hidrodinâmica.

## 3. Convergência

Ordem observada $p=\log(E_h/E_{h/2})/\log 2$, calculada somente entre resoluções ou passos divididos por dois ([convergencia.csv](../resultados/consolidacao_etapa09/convergencia.csv)).

| Ensaio | Resoluções | Erros | Ordens |
|---|---|---|---|
| Taylor–Green espacial, $u$ | $N=16,32,64,128$ | $6{,}59\times10^{-3}$, $1{,}65\times10^{-3}$, $4{,}13\times10^{-4}$, $1{,}03\times10^{-4}$ | 1,9958; 1,9990; 1,9999 |
| Taylor–Green espacial, $p$ | idem | $3{,}49\times10^{-2}$, $8{,}78\times10^{-3}$, $2{,}20\times10^{-3}$, $5{,}49\times10^{-4}$ | 1,9908; 1,9981; 2,0011 |
| Taylor–Green espacial, $\omega$ | idem | $1{,}99\times10^{-2}$, $4{,}96\times10^{-3}$, $1{,}24\times10^{-3}$, $3{,}10\times10^{-4}$ | 2,0039; 2,0010; 2,0001 |
| Taylor–Green temporal, $u$ | $\Delta t=1/20\ldots1/320$ | $1{,}07\times10^{-6}$ … $4{,}16\times10^{-9}$ | 2,0001; 2,0003; 2,0011; 2,0042 |
| Taylor–Green temporal, $p$ bruta | idem | $1{,}04\times10^{-2}$ … $6{,}56\times10^{-4}$ | 0,9923; 0,9963; 0,9982; 0,9991 |
| Escalar espacial, $\chi$ | $N_x=24,48,96$ | $1{,}65\times10^{-4}$, $4{,}15\times10^{-5}$, $1{,}04\times10^{-5}$ | 1,9913; 1,9979 |
| Escalar temporal, $\chi$ | $\Delta t=0{,}004\ldots0{,}0005$ | $1{,}10\times10^{-7}$ … $1{,}30\times10^{-9}$ | 2,0172; 2,0705; 2,3220 |

[INTERPRETAÇÃO] A segunda ordem espacial vale para todas as variáveis, e a segunda ordem temporal, para a velocidade e o escalar. A pressão bruta tem ordem 1 em relação a $t_{n+1}$ porque aproxima o valor no meio do passo ([etapa 8](resultado-validacao-taylor-green.md)). O último valor do escalar temporal (2,32) está contaminado pela referência com $\Delta t=0{,}00025$, só duas vezes menor. O Taylor–Green não estabelece a ordem temporal das velocidades em escoamentos com convecção projetada não nula.

## 4. Comparação com as Figuras 12.5–12.8

As quatro figuras estão no arranjo do livro, com 3 instantes, vorticidade e escalar: [12.5](../resultados/consolidacao_etapa09/figuras/figura_12_5.png), [12.6](../resultados/consolidacao_etapa09/figuras/figura_12_6.png), [12.7](../resultados/consolidacao_etapa09/figuras/figura_12_7.png) e [12.8](../resultados/consolidacao_etapa09/figuras/figura_12_8.png). As posições do livro foram medidas pelo centroide dos pixels saturados das páginas 282–283 renderizadas a 200 dpi. As da simulação são os extremos discretos de vorticidade, com $\Delta x=1/64$.

| Caso | Grandeza | Livro | Simulação | Avaliação |
|---|---|---|---|---|
| 1 | Vórtices por camada, $\lambda_x/L_x=0{,}5$ | 2 | 2, 2, 2 nos três instantes | Concorda |
| 2 | Vórtices por camada, $\lambda_x/L_x=0{,}25$ | 4 | 4, 4, 4 | Concorda |
| 3A | $x$ do dipolo em $t\approx0{,}07/0{,}92/2{,}05$ | 0,276 / 0,400 / 0,561 | 0,250 / 0,266 / 0,281 | Não reproduz |
| 3B | idem | 0,276 / 0,400 / 0,561 | 0,266 / 0,391 / 0,547 | Concorda (≤ 1 célula) |
| 4A | Colisão até $t=2{,}0538$ | ocorre | não ocorre (núcleos em $x=0{,}28/0{,}72$) | Não reproduz |
| 4B | Núcleos em $t\approx1{,}35$, $(x;y)$ | $0{,}39/0{,}62$; $0{,}34/0{,}69$ | $0{,}39/0{,}61$; $0{,}36/0{,}64$ | Concorda (≤ 3 células) |
| 4B | Núcleos em $t=2{,}0538$, $(x;y)$ | $0{,}40/0{,}62$; $0{,}25/0{,}78$ | $0{,}41/0{,}59$; $0{,}28/0{,}72$ | Concorda (≤ 4 células); separação vertical 17% menor |

[RESULTADO EXPERIMENTAL] Em 4B, os pares trocam de parceiro e passam a se propagar em $y$. No escalar, 3B forma o cogumelo da Figura 12.7, e 4B, os dois cogumelos opostos da Figura 12.8.

[INTERPRETAÇÃO] Com $\psi_0=\pm0{,}1$, as posições dos núcleos dos casos 3 e 4, medidas em pixels nas Figuras 12.7–12.8, ficam a 1–4 células das simuladas; a concordância quantitativa é parcial, restrita a essas posições, sem comparação campo a campo. Com o parâmetro publicado $\pm0{,}01$, não reproduzem. Isso sustenta a hipótese da [investigação do dipolo](investigacao-aprofundada-dipolo-caso3.md), mas não prova que os autores usaram $\pm0{,}1$. Nos casos 1–2, a vorticidade concorda em número e forma das estruturas. O escalar, porém, mostra no jato a modulação $\pm50\%$ em $x$ herdada de $u$ original ($\chi_0=u_1(1+u_2)$), enquanto o livro mostra o jato uniforme. O $u$ projetado teria só $\pm10\%$ de modulação ($0{,}899$ a $1{,}101$ em $y=0{,}5$), o que é compatível com a figura impressa. Essa explicação não foi confirmada e o escalar não foi alterado.

## 5. Evidências e organização

[DECISÃO DE IMPLEMENTAÇÃO] A pedido do autor, os resultados foram reunidos em uma pasta por caso ([README](../resultados/README.md)). Cada pasta tem os dados e uma subpasta `figuras/` com a figura no arranjo do livro, as séries temporais dos diagnósticos e os três GIFs de cada configuração. A [pasta de figuras da consolidação](../resultados/consolidacao_etapa09/figuras/) reúne quatro figuras de comparação e seis painéis de quatro instantes, incluindo $t=0$. Os painéis foram extraídos sem alteração do arquivo `resultados/resultados_anteriores_etapa09.zip`, que guardava os 201 arquivos anteriores com SHA-256 conferido. Esse arquivo foi apagado em 09/12/2026 por decisão do autor; o consolidador o trata como opcional e usa os painéis já extraídos. `passive_scalar_common.py` grava os casos na estrutura atual. Os relatórios `.md` e as tabelas `.csv` do solver estão em `registros/`. O [inventário](../resultados/consolidacao_etapa09/inventario_evidencias.csv) lista os arquivos atuais com hash.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.analise.consolida_etapa09 <p283-200dpi.png>
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

[RESULTADO EXPERIMENTAL] Regressão: 248/248 testes aprovados (os 245 anteriores e três novos em `tests/test_consolida_etapa09.py`). Nenhuma simulação foi repetida: as figuras e as tabelas vêm dos `campos*.npz` e `diagnosticos*.csv` existentes.

## 6. Limitações

- Não há campos digitais nem código MATLAB oficial: a comparação com o livro usa medições de pixels e é parcial.
- A intensidade $\pm0{,}1$ é hipótese; o parâmetro publicado não reproduz as Figuras 12.7–12.8.
- O escalar dos casos 1–2 difere visualmente do livro dentro do jato (seção 4).
- O esquema centrado gera oscilações de $\chi$ em 3B e 4B.
- Não há estudo de convergência de malha dos casos físicos; todos usam $64^2$.
- Os scripts das etapas anteriores (`simula_kelvin_helmholtz_caso1/2.py`, `simula_vortex_dipole_caso3.py`, `valida_vortex_dipole.py`) ainda gravam nas pastas antigas, caso sejam reexecutados.

**CHECKPOINT 9.10 — validação numérica concluída; reprodução física parcialmente validada.** 248/248 testes aprovados; seis configurações aprovadas nos critérios numéricos; segunda ordem espacial e temporal (velocidade e escalar) confirmada; Figuras 12.5–12.8 reproduzidas qualitativamente. Com $\psi_0=\pm0{,}1$ (hipótese), as posições dos núcleos nas Figuras 12.7–12.8 concordam dentro de 1–4 células. As limitações acima estão documentadas. A etapa 10 (Fortran) não foi iniciada.
