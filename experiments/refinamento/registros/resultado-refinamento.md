# Refinamento de malha — etapa 11 (microetapas 11.1–11.6)

Registro experimental do refinamento de malha de Taylor–Green, do Kelvin–Helmholtz
(caso 1) e da propagação do dipolo (caso 3, $\psi_0=0{,}1$), em Python e em
Fortran Release. As razões entre malhas são preliminares; a análise definitiva
das ordens de convergência pertence à etapa 12, e os benchmarks, à etapa 13.

## 11.1 — Auditoria dos experimentos existentes

[RESULTADO EXPERIMENTAL] Resultados reaproveitáveis encontrados:

| Origem | Malhas e passo | Conteúdo salvo | Uso na etapa 11 |
| --- | --- | --- | --- |
| Etapa 9, Taylor–Green A (`experiments/solver/registros/resultado-validacao-taylor-green.csv`) | $16^2$–$128^2$, $\delta t=1/160$, $1/320$, $1/640$ | erros $L_2$ finais e diagnósticos por passo; sem campos | conferência de reprodução dos erros |
| 10.13, Taylor–Green Fortran (`experiments/fortran/resultados/taylor_green/taylor_green_release.csv`) | idem | idem | conferência de reprodução dos erros |
| Etapa 9, casos 1 e 3 (`experiments/solver/resultados/`) | $64^2$, passo da política CFL | campos em 4 instantes e diagnósticos | KH: nenhum uso direto (passo diferente); dipolo e KH: efeito do passo em $64^2$ |
| 10.14, casos Fortran Release (`experiments/fortran/resultados/casos_fisicos/fortran/`) | $64^2$ | campos e diagnósticos | disponível para reaproveitamento automático quando o passo coincide |
| Investigação do dipolo (`experiments/solver/registros/investigacao-dipolo-caso3.md`) | $64^2$ e $128^2$, $\psi_0=0{,}01$ | deslocamento do centro | contexto; não reaproveitado ($\psi_0$ diferente) |

[INTERPRETAÇÃO] Nenhuma etapa anterior guardou campos de Taylor–Green nem campos
dos casos físicos fora de $64^2$. Por isso as execuções de campos foram refeitas;
os erros $L_2$ já registrados servem para conferir que a nova infraestrutura
reproduz os resultados anteriores.

## 11.2 — Protocolo

[DECISÃO DE IMPLEMENTAÇÃO] Parâmetros fixados em
`experiments/refinamento/comum/protocolo.py` antes das execuções:

- malhas $N=16,32,64,128,256$; na malha periódica escalonada, $N$ é ao mesmo
  tempo o número de células independentes, o de pontos da malha primária por
  direção (sem ponto repetido na fronteira) e a dimensão dos arrays de $u$, $v$,
  $p$, $\omega$ e $\chi$;
- domínio do Kelvin–Helmholtz $2\times1$ com $N_x=N_y=N$, preservando
  $\Delta x=2\Delta y$ das etapas 9 e 10;
- Fortran Release como configuração principal; Debug não foi usado;
- Python e Fortran com o mesmo domínio, malha, condição inicial, $Re$, $Pe$,
  $\delta t$, número de passos, instantes armazenados, contorno periódico e
  precisão dupla; o $\delta t$ é decidido em Python e passado ao Fortran pelo
  namelist, sem alterar a interface;
- Taylor–Green: $Re=10$, $t=1$; $\delta t=1/160$ até $128^2$ (protocolo A da
  etapa 9) e $\delta t=1/320$ em $256^2$, para manter o CFL advectivo
  ($\approx0{,}255$). Cada malha também foi integrada com $\delta t/2$ e
  $\delta t/4$, para a pressão alinhada $2p(\delta t/2)-p(\delta t)$ e para a
  fração temporal $<1\%$ da etapa 9;
- casos físicos: um único $\delta t$ por caso em todas as malhas, obtido pela
  política CFL da etapa 9 (`psc.run_case`) na malha mais fina admitida. O erro
  temporal fica comum às malhas, e as diferenças entre malhas medem a
  discretização espacial. Uma execução Fortran com $\delta t/2$ na malha mais
  fina mede a contribuição temporal restante.

[DECISÃO DE IMPLEMENTAÇÃO] Casos físicos selecionados:

- **caso 1 (Kelvin–Helmholtz)**: representa a família de camadas de
  cisalhamento, em domínio retangular, com crescimento de instabilidade e
  escalar analítico;
- **caso 3 com $\psi_0=0{,}1$ (dipolo)**: domínio quadrado, propagação
  coerente e posição de núcleos mensurável. $\psi_0=\pm0{,}1$ continua sendo
  hipótese experimental, não parâmetro confirmado do livro. Com
  $\psi_0=0{,}01$ e passo grande, os instantes do livro não correspondem a
  passos distintos nas malhas grossas.

Casos não refinados: o caso 2 pertence à mesma família do caso 1; o caso 4 é a
superposição de dois dipolos do caso 3. A exclusão reduz custo e redundância,
sem conclusão sobre eles.

[RESULTADO EXPERIMENTAL] Restrições encontradas durante o protocolo, sem
alteração de critérios:

1. A condição inicial do KH exige divergência projetada $<10^{-12}$ em valor
   absoluto (`kh.prepare_case` e `run_case`). Esse resíduo de arredondamento
   cresce com $1/h$:

   | $N$ | div. inicial (Python) | normalizada / $\varepsilon$ | admitida no Python |
   | --- | --- | --- | --- |
   | 16 | $1{,}07\times10^{-14}$ | 3,9 | sim |
   | 32 | $3{,}55\times10^{-14}$ | 6,4 | sim |
   | 64 | $1{,}49\times10^{-13}$ | 13,3 | sim |
   | 128 | $1{,}40\times10^{-12}$ | 62,5 | não |
   | 256 | $3{,}82\times10^{-12}$ | 85,3 | não |

   O `run_case` aceitou $128^2$ (divergência inicial $8{,}60\times10^{-13}$) e
   recusou $256^2$ (stat 3). O KH usa $16$–$128$ no Fortran e $16$–$64$ no
   Python.
2. `vortex_dipole_scalar` define a faixa inicial de $\chi$ por 21 colunas e
   recusa $N_x<21$. O dipolo usa $32$–$256$. Como a largura física da faixa é
   $21\Delta x$, $\chi(t=0)$ muda com a malha. Assim, $\chi$ do dipolo é
   comparado só entre linguagens e na conservação de massa.
3. Em $256^2$, o CFL inicial do dipolo exige 1607 passos, mais que
   $4\times400$.

[RESULTADO EXPERIMENTAL] Passos aprovados (uma tentativa em cada caso):

| Caso | Malha da decisão | Argumento | $\delta t$ | Passos | CFL máximo / alvo |
| --- | --- | --- | --- | --- | --- |
| caso1 | $128^2$ | 120 passos por intervalo | 0,00125 | 840 | 0,19483 / 0,2 |
| caso3_01 | $256^2$ | 1607 passos | 0,0012780336029869321 | 1607 | 0,39985 / 0,4 |

Instantes armazenados: KH nos passos 0, 120, 360 e 840 ($t=0$; 0,15; 0,45;
1,05). Dipolo nos passos 0, 55, 720 e 1607 ($t=0$; 0,070292; 0,92018; 2,0538).
Os mesmos passos valem em todas as malhas do caso.

## 11.3 — Infraestrutura

[DECISÃO DE IMPLEMENTAÇÃO] Arquivos em `experiments/refinamento/`:

| Arquivo | Responsabilidade |
| --- | --- |
| `comum/protocolo.py` | malhas, passos, casos, perfil e versão do código |
| `comum/execucoes.py` | gravação `<id>.npz` + `<id>.json`, retomada e recusa de sobrescrita |
| `comum/transferencia.py` | restrição entre malhas escalonadas e normas |
| `casos/taylor_green.py` | execuções Python (`tg.executar`) e Fortran (`executar_fortran` da 10.13) |
| `casos/casos_fisicos.py` | execuções Python (`psc.simulate_case`) e Fortran (`run_case` pela 10.14), decisão do passo e verificação $\delta t/2$ |
| `analise/analisa_refinamento.py` | métricas, tabelas CSV, JSON consolidado |
| `analise/visualiza_refinamento.py` | figuras |

[DECISÃO DE IMPLEMENTAÇÃO] Uma execução é dada como concluída quando o JSON
existe com os mesmos parâmetros; o JSON é gravado depois do `.npz`, por troca
atômica. Uma execução interrompida é refeita. Uma execução gravada com
parâmetros diferentes provoca erro em vez de ser sobrescrita. Nenhum núcleo
numérico Python ou Fortran foi alterado; a infraestrutura chama as funções e
programas já validados.

[DECISÃO DE IMPLEMENTAÇÃO] Transferência de razão 2, coerente com
$x_{\mathrm{prim}}=i\Delta x$ e $x_{\mathrm{sec}}=(i+\tfrac12)\Delta x$:

- $p$ e $\chi$: média dos $2\times2$ centros finos;
- $u$: média das duas faces finas $(2I,2J)$ e $(2I,2J+1)$;
- $v$: média análoga em $x$;
- $\omega$: injeção no vértice $(2I,2J)$.

A média 2×2 preserva a média de $p$ e $\chi$. Nas faces, a média preserva o
fluxo pela face grossa. As médias são de segunda ordem para valores pontuais
suaves. A restrição da malha mais fina para $N^2$ aplica a de razão 2
sucessivamente.

[DECISÃO DE IMPLEMENTAÇÃO] Normas: $L_2=\sqrt{\Delta x\Delta y}\,\|e\|_2$ (o
`_l2` da etapa 9), $L_\infty=\max|e|$ e versões relativas à mesma norma da
referência. Na pressão, remove-se a média da diferença.

[DECISÃO DE IMPLEMENTAÇÃO] Correções durante a microetapa:

- o identificador de versão perdia o primeiro caractere do primeiro caminho
  (`rc/...`); o analisador foi corrigido, e o campo foi corrigido em 40 JSONs
  já gravados nesta etapa;
- quatro execuções do KH com $\delta t=0{,}0025$ em $16^2$ e $32^2$, feitas antes
  da extensão do KH a $128^2$, foram removidas por pertencerem ao protocolo
  substituído.

## 11.4 — Taylor–Green

[RESULTADO EXPERIMENTAL] Erros contra a solução analítica em $t=1$, nas
posições nativas. Python e Fortran coincidem nos dígitos mostrados.

| $N$ | $\delta t$ | $L_2(u)$ | $L_2^{\mathrm{rel}}(u)$ | $L_\infty(u)$ | $L_2(\omega)$ | $L_2(p)$ bruta | $L_2(p)$ alinhada |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 1/160 | $6{,}5854\times10^{-3}$ | $2{,}560\times10^{-3}$ | $2{,}056\times10^{-3}$ | $1{,}9904\times10^{-2}$ | $3{,}3627\times10^{-2}$ | $3{,}4881\times10^{-2}$ |
| 32 | 1/160 | $1{,}6511\times10^{-3}$ | $6{,}419\times10^{-4}$ | $5{,}230\times10^{-4}$ | $4{,}9627\times10^{-3}$ | $7{,}4773\times10^{-3}$ | $8{,}7758\times10^{-3}$ |
| 64 | 1/160 | $4{,}1306\times10^{-4}$ | $1{,}606\times10^{-4}$ | $1{,}313\times10^{-4}$ | $1{,}2399\times10^{-3}$ | $8{,}8696\times10^{-4}$ | $2{,}1968\times10^{-3}$ |
| 128 | 1/160 | $1{,}0327\times10^{-4}$ | $4{,}015\times10^{-5}$ | $3{,}286\times10^{-5}$ | $3{,}0994\times10^{-4}$ | $7{,}6392\times10^{-4}$ | $5{,}4880\times10^{-4}$ |
| 256 | 1/320 | $2{,}5819\times10^{-5}$ | $1{,}004\times10^{-5}$ | $8{,}218\times10^{-6}$ | $7{,}7481\times10^{-5}$ | $5{,}2013\times10^{-4}$ | $1{,}3722\times10^{-4}$ |

$v$ tem os mesmos erros de $u$ nos dígitos mostrados. Razões preliminares
$\log_2(e_N/e_{2N})$:

- $u$ e $v$: 1,9958; 1,9990; 1,9999; 1,9999;
- $\omega$: 2,0038; 2,0009; 2,0001; 2,0000;
- pressão alinhada: 1,9908; 1,9981; 2,0010; 1,9998;
- pressão bruta: 2,1690; 3,0755; 0,2154; 0,5545.

[RESULTADO EXPERIMENTAL] Diagnósticos de todas as malhas, nas duas linguagens:

- divergência máxima da trajetória entre $4{,}4\times10^{-16}$ ($16^2$) e
  $5{,}7\times10^{-15}$ ($256^2$); normalizada $\le1{,}06\times10^{-16}$;
- desvio de momento $\le1{,}5\times10^{-15}$ (limites da etapa 9:
  $9{,}0\times10^{-11}$ a $1{,}8\times10^{-10}$);
- CFL máximo de 0,031 a 0,255;
- erro relativo máximo da energia de $5{,}13\times10^{-3}$ ($16^2$) a
  $2{,}01\times10^{-5}$ ($256^2$).

As frações temporais ($\|q(\delta t)-q(\delta t/2)\|/e_{\mathrm{espacial}}$)
ficaram abaixo de 1 %:

- $u$ e $v$: no máximo $1{,}22\times10^{-4}$;
- $\omega$: no máximo $8{,}1\times10^{-5}$;
- pressão alinhada: no máximo $1{,}14\times10^{-3}$.

Para a pressão bruta, a mesma razão vai de 0,019 a 0,86.

[RESULTADO EXPERIMENTAL] Reprodução dos erros já registrados, para
$N\le128$ e os três passos:

- Python: 46 de 48 valores bit a bit iguais ao CSV da etapa 9. Os outros dois
  ($N=128$) diferem em até $1{,}31\times10^{-16}$ relativo;
- Fortran: 48 de 48 iguais ao CSV da 10.13.

[RESULTADO EXPERIMENTAL] Python × Fortran, campos finais $u$, $v$, $p$ e
$\omega$ nas 15 execuções pareadas: diferença relativa máxima
$8{,}53\times10^{-14}$; nenhum campo é bit a bit igual (FFT fftpack × pocketfft,
como na 10.8).

[INTERPRETAÇÃO] Velocidades, vorticidade e pressão alinhada apresentam razões
próximas de 2 em todas as transições. A pressão bruta deixa de decrescer a
partir de $64^2$. Com $\delta t$ fixo, seu erro passa a ser dominado pela
defasagem temporal de meio passo; em $256^2$, com $\delta t$ dividido por dois,
o erro volta a cair. Por isso a pressão alinhada é a medida espacial da
pressão, e a bruta fica registrada separadamente. A diferença entre linguagens
($\le8{,}5\times10^{-14}$) fica pelo menos oito ordens de grandeza abaixo do
menor erro de discretização relativo medido ($1{,}0\times10^{-5}$, $u$ em
$256^2$).

## 11.5 — Casos físicos

### Diferenças entre malhas (Fortran Release, instante final)

[RESULTADO EXPERIMENTAL] $L_2$ relativa da diferença contra a malha mais fina
restrita, que é referência numérica e não solução exata.

| Caso | $N$ | $u$ | $v$ | $p$ | $\omega$ | $\chi$ |
| --- | --- | --- | --- | --- | --- | --- |
| caso1 (ref. $128^2$, $t=1{,}05$) | 16 | 0,168 | 0,639 | 0,472 | 0,771 | 0,391 |
| | 32 | 0,0725 | 0,305 | 0,191 | 0,431 | 0,163 |
| | 64 | 0,0174 | 0,0597 | 0,0373 | 0,118 | 0,0468 |
| caso3_01 (ref. $256^2$, $t=2{,}0538$) | 32 | 0,0879 | 0,109 | 0,138 | 0,133 | não comparado |
| | 64 | 0,0215 | 0,0266 | 0,0335 | 0,0323 | não comparado |
| | 128 | 0,00438 | 0,00540 | 0,00681 | 0,00656 | não comparado |

Razões preliminares entre malhas sucessivas ($\log_2(d_N/d_{2N})$, com
$d_N=\|q_N-Rq_{2N}\|_{L_2}$):

- caso1: de 1,02 a 1,31 na transição $16/32\to32/64$ e de 1,58 a 2,18 em
  $32/64\to64/128$;
- caso3_01: de 1,955 a 1,968 em $32/64\to64/128$ e de 1,963 a 1,974 em
  $64/128\to128/256$.

Os valores por campo, instante e linguagem estão em
`resultados/casos_diferencas_malhas.csv`.

### Diagnósticos físicos e conservação

[RESULTADO EXPERIMENTAL] Valores no instante final (Fortran Release).

**caso1 ($t=1{,}05$)**

| $N$ | Energia | Enstrofia | $\chi_{\min}$ | $\chi_{\max}$ | Div. máx. | $\lvert$Deriva de massa$\rvert$ | CFL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 0,22947 | 7,2907 | −0,0620 | 1,743 | $5{,}3\times10^{-15}$ | $4{,}4\times10^{-16}$ | 0,022 |
| 32 | 0,22699 | 6,5758 | −0,2011 | 1,568 | $3{,}2\times10^{-14}$ | $3{,}3\times10^{-16}$ | 0,051 |
| 64 | 0,22667 | 6,5331 | −0,0637 | 1,446 | $1{,}8\times10^{-13}$ | $2{,}2\times10^{-16}$ | 0,098 |
| 128 | 0,22659 | 6,5308 | $2{,}9\times10^{-7}$ | 1,455 | $8{,}6\times10^{-13}$ | $1{,}1\times10^{-16}$ | 0,195 |

**caso3_01 ($t=2{,}0538$)**

| $N$ | Energia | Enstrofia | $x$ do dipolo | $\Delta x$ | Div. máx. | $\lvert$Deriva de massa$\rvert$ | CFL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | 0,0051436 | 0,90921 | 0,5625 | 0,0313 | $3{,}6\times10^{-15}$ | $2{,}2\times10^{-16}$ | 0,049 |
| 64 | 0,0050791 | 0,91506 | 0,5469 | 0,0156 | $8{,}0\times10^{-15}$ | $1{,}1\times10^{-16}$ | 0,099 |
| 128 | 0,0050598 | 0,91606 | 0,5469 | 0,0078 | $2{,}2\times10^{-14}$ | $5{,}6\times10^{-17}$ | 0,200 |
| 256 | 0,0050546 | 0,91628 | 0,5508 | 0,0039 | $1{,}0\times10^{-13}$ | $4{,}2\times10^{-17}$ | 0,400 |

No dipolo, o centro permanece em $y=0{,}5$ em todos os instantes e malhas.
Em $t=0{,}92018$, $x=0{,}4062$ em $32^2$ e $0{,}3906$ nas demais malhas. A
posição usa os extremos de $\omega$ em vértices da malha e, portanto, tem
resolução de $\Delta x$.

Os critérios absolutos da etapa 9 valeram em todas as execuções:

- divergência $<10^{-10}$;
- deriva das médias de velocidade e da massa de $\chi$ $<10^{-10}$;
- CFL abaixo do alvo.

### Contribuição temporal

[RESULTADO EXPERIMENTAL] Diferença $\delta t$ × $\delta t/2$ na malha mais fina
(Fortran), dividida pela diferença espacial entre a malha mais fina e a
anterior, no instante final:

| Caso | $u$ | $v$ | $p$ | $\omega$ | $\chi$ |
| --- | --- | --- | --- | --- | --- |
| caso1 ($128^2$) | 0,17 % | 0,20 % | 3,2 % | 0,24 % | 0,19 % |
| caso3_01 ($256^2$) | 0,031 % | 0,037 % | 6,1 % | 0,041 % | — |

[RESULTADO EXPERIMENTAL] As execuções de $64^2$ das etapas 9 e 10.14 têm passo
maior. Na comparação com o $64^2$ desta etapa, a razão entre a diferença e a
diferença espacial $64^2$ × malha mais fina foi:

- caso1 (Python da etapa 9, $\delta t=0{,}0025$ × $0{,}00125$): $u$ 0,87 %,
  $\omega$ 1,2 %, $\chi$ 0,92 % e $p$ 6,1 %;
- caso3_01 (Python da etapa 9, $\delta t=0{,}0051345$ × $0{,}0012780$): $u$
  0,13 %, $\omega$ 0,16 % e $p$ 7,3 %.

### Python × Fortran

[RESULTADO EXPERIMENTAL] Campos em todos os instantes armazenados e
diagnósticos por passo, nas malhas comuns. O limite é $L=64NG\varepsilon$, com
o $G$ calibrado em $64^2$ na 10.1. Fora de $64^2$, $G$ é uma extrapolação,
pois não foi recalibrado.

| Caso | $N$ | Passos | Dif. relativa máx. | Cond. inicial | $L$ | step/time/dt idênticos | Equivalente |
| --- | --- | --- | --- | --- | --- | --- | --- |
| caso1 | 16 | 840 | $3{,}43\times10^{-14}$ | $1{,}1\times10^{-15}$ | $5{,}54\times10^{-10}$ (extrap.) | sim | sim |
| caso1 | 32 | 840 | $2{,}48\times10^{-14}$ | $3{,}3\times10^{-15}$ | $5{,}54\times10^{-10}$ (extrap.) | sim | sim |
| caso1 | 64 | 840 | $1{,}57\times10^{-14}$ | $8{,}7\times10^{-15}$ | $5{,}54\times10^{-10}$ | sim | sim |
| caso3_01 | 32 | 1607 | $1{,}32\times10^{-14}$ | $2{,}7\times10^{-16}$ | $3{,}89\times10^{-10}$ (extrap.) | sim | sim |
| caso3_01 | 64 | 1607 | $7{,}63\times10^{-15}$ | $6{,}3\times10^{-16}$ | $3{,}89\times10^{-10}$ | sim | sim |
| caso3_01 | 128 | 1607 | $8{,}11\times10^{-15}$ | $1{,}5\times10^{-15}$ | $3{,}89\times10^{-10}$ (extrap.) | sim | sim |
| caso3_01 | 256 | 1607 | $1{,}04\times10^{-14}$ | $4{,}7\times10^{-15}$ | $3{,}89\times10^{-10}$ (extrap.) | sim | sim |

KH em $128^2$: não aplicável, porque o Python recusa a condição inicial.

### Interpretação

[INTERPRETAÇÃO] Dipolo:

- as diferenças contra $256^2$ caem cerca de quatro vezes a cada refinamento;
- as razões sucessivas ficam próximas de 2, compatíveis com a discretização
  de segunda ordem em regime assintótico;
- energia e enstrofia variam menos de 0,1 % entre $128^2$ e $256^2$.

[INTERPRETAÇÃO] Kelvin–Helmholtz:

- $16^2$ e $32^2$ estão fora do regime assintótico. Em $16^2$, os núcleos de
  vorticidade não se formam (figura `caso1_omega_malhas.png`);
- em $32^2$, há oscilações e $\chi_{\min}=-0{,}20$;
- só a transição $64\to128$ se aproxima de razão 2. Uma malha acima de $128^2$
  seria necessária para confirmar o regime, mas não foi admitida pelo critério
  inicial.

[INTERPRETAÇÃO] A contribuição temporal das velocidades, da vorticidade e do
escalar é inferior a 0,25 % da diferença espacial. A da pressão bruta (3 % e
6 %) é coerente com a defasagem temporal observada em Taylor–Green. As
diferenças entre linguagens ($\le3{,}4\times10^{-14}$) ficam pelo menos onze
ordens de grandeza abaixo das diferenças entre malhas.

## Tempos preliminares

[RESULTADO EXPERIMENTAL] Tempo de parede de uma execução por configuração.
Não houve repetição nem isolamento: parte das execuções ocorreu em dois
processos simultâneos na mesma máquina de 4 núcleos. O tempo Fortran inclui
processo, inicialização e E/S binária; o Python inclui diagnósticos por passo.
Memória não medida. Estes números não são benchmarks.

| Configuração | Python (s) | Fortran (s) |
| --- | --- | --- |
| TG $256^2$, 320 passos | 11,5 | 8,3 |
| TG $256^2$, 1280 passos | 38,9 | 35,9 |
| caso1 $64^2$, 840 passos | 4,6 | 1,2 |
| caso1 $128^2$, 840 passos | não executado | 5,8 |
| caso3_01 $128^2$, 1607 passos | 23,1 | 12,8 |
| caso3_01 $256^2$, 1607 passos | 58,0 | 52,2 |

Os demais tempos estão em `resultados/execucoes_refinamento.csv`.

## 11.6 — Saídas e reprodução

[RESULTADO EXPERIMENTAL] Em `experiments/refinamento/resultados/`:

- `refinamento.json`: protocolo, versão, decisões de passo, bloqueio do KH,
  frações, reprodução e equivalência;
- `execucoes_refinamento.csv`: uma linha por execução (48), com os campos
  pedidos e `não aplicável`/`não medido` explícitos;
- `taylor_green_erros.csv`, `taylor_green_python_fortran.csv`,
  `casos_diferencas_malhas.csv` e `casos_python_fortran.csv`;
- `execucoes/`: 47 pares `.npz`/`.json` (45 MB), com campos e séries para as
  etapas 12 e 13;
- `figuras/`: 10 PNGs (erro × $h$, divergência, conservação × resolução,
  séries, campos por malha com escala comum por instante e núcleos do dipolo).

Comando: `.venv\Scripts\python.exe -B -X utf8 -m experiments.refinamento.analise.analisa_refinamento`.
O comando retoma as execuções gravadas e refaz só as ausentes. Testes:
`tests/test_refinamento.py`, 14 aprovados.

Versão do código: commit `b0270f9`, com alterações não commitadas da etapa 10
em `src/fortran/` (`CMakeLists.txt`, `app/run_case.f90` e
`initial_conditions.f90`), registradas em cada JSON.

## Limitações

[LIMITAÇÃO] Limites deste experimento:

- a malha mais fina é a referência dos casos físicos; não é solução exata;
- as razões são preliminares, e a ordem definitiva fica para a etapa 12;
- o KH não passou de $128^2$ sem alterar o critério absoluto de divergência
  inicial;
- $\chi$ do dipolo depende da malha por definição;
- $\psi_0=0{,}1$ é hipótese;
- o limite $L$ fora de $64^2$ usa $G$ não recalibrado;
- os tempos são preliminares, e a memória não foi medida;
- a posição dos núcleos tem resolução de $\Delta x$.
