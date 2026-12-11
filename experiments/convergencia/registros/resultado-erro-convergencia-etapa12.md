# Erro e convergência — etapa 12 (microetapas 12.1–12.7)

Registro técnico da análise de erro e convergência. Os dados vêm da etapa 11
(`experiments/refinamento/resultados/`) e dos CSVs de Taylor–Green das
etapas 9 e 10.13. As tabelas completas estão em
`experiments/convergencia/resultados/tabelas_resultados.md` e nos CSVs da mesma
pasta, todos gerados por
`.venv\Scripts\python.exe -B -X utf8 -m experiments.convergencia.analise.analisa_convergencia`.

## 12.1 — Auditoria

[RESULTADO EXPERIMENTAL] 224 de 224 verificações automáticas foram aprovadas
(`resultados/auditoria.csv`):

- formas dos arrays, $N_x=N_y=N$ e $\Delta x=L_x/N$, $\Delta y=L_y/N$;
- $\delta t\cdot n=t_{\mathrm{final}}$;
- diagnósticos com $n+1$ linhas;
- erros $L_2$ de Taylor–Green recalculados dos campos guardados, bit a bit
  iguais aos gravados em cada execução;
- $L_2(u)$ desta etapa igual ao CSV da etapa 11, dentro de $10^{-14}$ relativo;
- critérios absolutos da etapa 9 nos casos físicos;
- mesmo $\delta t$ em todas as malhas e linguagens de cada caso.

[DECISÃO DE IMPLEMENTAÇÃO] Convenções conferidas:

- $N$ células independentes por direção $=N$ pontos primários sem duplicação
  periódica $=$ dimensão $N$ dos arrays;
- $x_{\mathrm{prim}}=i\Delta x$ e $x_{\mathrm{sec}}=(i+\tfrac12)\Delta x$,
  com $i=0,\dots,N-1$;
- posições: $u$ em $(x_{\mathrm{prim}},y_{\mathrm{sec}})$, $v$ em
  $(x_{\mathrm{sec}},y_{\mathrm{prim}})$, $p$ e $\chi$ nos centros e $\omega$
  nos vértices;
- a transferência entre malhas é a da etapa 11 (média $2\times2$, média de duas
  faces e injeção), testada em `tests/test_refinamento.py` e de novo em
  `tests/test_convergencia.py`.

[RESULTADO EXPERIMENTAL] Dados insuficientes ou incompatíveis:

1. A ordem temporal da pressão alinhada não podia ser medida: a etapa 9 só
   guardou erros em CSV. **Única execução nova:** Taylor–Green $64^2$ com 20,
   40 e 80 passos, em Python e Fortran Release (6 execuções em
   `resultados/execucoes/`, menos de 1 s cada). Os passos 160, 320 e 640 vêm da
   etapa 11.
2. Kelvin–Helmholtz em Python acima de $64^2$: condição inicial recusada pelo
   critério de divergência inicial, que não foi alterado.
3. Kelvin–Helmholtz acima de $128^2$: recusado também pelo `run_case`. A ordem
   aparente $32$–$64$–$128$ é a última disponível.
4. $\chi$ do dipolo: condição inicial dependente da malha, excluída da
   convergência espacial.
5. Série de Taylor–Green com $\delta t=1/640$: sem $\delta t/2$ abaixo de
   $256^2$, portanto sem pressão alinhada.
6. Referência temporal da etapa 9 (5120/10240 passos): só a norma $L_2$ em CSV;
   não há campos para $L_1$ e $L_\infty$.

## 12.2 — Métricas de erro

[DECISÃO DE IMPLEMENTAÇÃO] Normas sobre a área de célula $\Delta x\Delta y$:

- $L_1=\Delta x\Delta y\sum|e|$;
- $L_2=\sqrt{\Delta x\Delta y}\,\|e\|_2$ (o `_l2` da etapa 9, conferido em
  teste);
- $L_\infty=\max|e|$;
- versões relativas, divididas pela mesma norma da referência.

Na pressão, a média da diferença é removida. Quatro tipos de comparação ficam
separados nos arquivos:

| Comparação | Referência | Arquivo |
| --- | --- | --- |
| erro contra solução analítica | Taylor–Green contínuo em $t=1$, nas posições nativas | `tg_erros.csv` |
| diferença contra referência numérica | malha mais fina restrita (casos físicos); não é exata | `casos_diferencas.csv`, tipo `contra_mais_fina` |
| diferença entre malhas sucessivas | $q_N-Rq_{2N}$ | `casos_diferencas.csv`, tipo `sucessiva`; `tg_temporal_autoconvergencia.csv` (no tempo) |
| diferença entre linguagens | Python | `python_fortran_erros_ordens.csv`; etapa 11 |

[RESULTADO EXPERIMENTAL] Em Taylor–Green, os erros relativos de $u$, $v$ e
$\omega$ coincidem nas três normas em cada malha. Por exemplo, $u$ em $64^2$
tem $1{,}606\times10^{-4}$ em $L_1$, $L_2$ e $L_\infty$.

[INTERPRETAÇÃO] O modo de Taylor–Green é autofunção dos operadores discretos
periódicos (seção 3.8, verificação de simetria da etapa 9). O erro de $u$ é
então um múltiplo do próprio campo, e todas as normas relativas coincidem.
Essa é uma propriedade do caso, não do método em geral.

Divergência, deriva de massa e contribuição temporal foram reaproveitadas da
etapa 11 (`refinamento.json`) e estão na seção 12.5 e em
`convergencia.json`.

## 12.3 — Convergência espacial (Taylor–Green)

[DECISÃO DE IMPLEMENTAÇÃO] Ordem local
$p=\ln(E_{h_1}/E_{h_2})/\ln(h_1/h_2)$, que é igual a $\log_2(E_h/E_{h/2})$ na
razão 2. A ordem global é a inclinação da regressão por mínimos quadrados de
$\ln E$ contra $\ln h$, com $R^2$. A regressão exige ao menos três pontos
válidos (positivos e finitos); com dois, a reta é exata e não mede o ajuste.
Foram analisadas três séries, para separar o efeito do passo:

- **protocolo**: $\delta t=1/160$ até $128^2$ e $1/320$ em $256^2$;
- **$\delta t=1/320$**: o mesmo $\delta t$ em todas as malhas, com as execuções
  $\delta t/2$ da etapa 11;
- **$\delta t=1/640$**: o mesmo $\delta t$ em todas as malhas, com as execuções
  $\delta t/4$ da etapa 11.

[RESULTADO EXPERIMENTAL] Ordens em $L_2$ (Python; o Fortran difere em menos
de $1{,}3\times10^{-7}$):

| Série | Campo | 16→32 | 32→64 | 64→128 | 128→256 | Inclinação 16–256 ($R^2$) | Inclinação 64–256 ($R^2$) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| protocolo | $u$, $v$ | 1,9958 | 1,9990 | 1,9999 | 1,9999 | 1,999 (≈1) | 2,000 (≈1) |
| protocolo | $\omega$ | 2,0039 | 2,0009 | 2,0001 | 2,0001 | 2,001 (≈1) | 2,000 (≈1) |
| protocolo | $p$ alinhada | 1,9908 | 1,9981 | 2,0011 | 1,9999 | 1,998 (≈1) | 2,000 (≈1) |
| protocolo | $p$ bruta | 2,169 | 3,076 | 0,2155 | 0,5546 | 1,532 (0,874) | 0,385 (0,939) |
| $\delta t=1/320$ | $u$, $v$ | 1,9958 | 1,9990 | 2,0000 | 2,0001 | 1,999 | 2,000 |
| $\delta t=1/320$ | $p$ bruta | 2,076 | 2,398 | 3,842 | −2,274 | 1,832 (0,789) | 0,784 (0,165) |
| $\delta t=1/640$ | $u$, $v$ | 1,9958 | 1,9990 | 2,0000 | 2,0000 | 1,999 | 2,000 |
| $\delta t=1/640$ | $p$ bruta | 2,032 | 2,176 | 3,081 | 0,2066 | 2,025 (0,959) | 1,644 (0,797) |

$R^2\ge0{,}99999$ nas regressões de $u$, $v$, $\omega$ e pressão alinhada.
Faixas das ordens locais nas outras normas (série do protocolo):

- $u$ e $v$: 1,9887–1,9998 em $L_1$ e 1,9748–1,9996 em $L_\infty$;
- $\omega$: 1,9758–1,9996 em $L_1$ e 2,0001–2,0039 em $L_\infty$;
- pressão alinhada: 1,9606–1,9994 em $L_1$ e 1,9046–1,9985 em $L_\infty$.

As regressões 16–256 dessas grandezas ficam entre 1,9725 e 2,0011.

[INTERPRETAÇÃO] Para $u$, $v$, $\omega$ e pressão alinhada, há evidência de
regime assintótico de segunda ordem:

- as ordens locais aproximam-se de 2 monotonicamente com o refinamento;
- as inclinações das três faixas (16, 32 e 64 a 256) diferem menos de 0,03;
- $R^2\approx1$.

A troca de $\delta t$ em $256^2$ não afeta essa conclusão: nas séries de
$\delta t$ constante, a transição $128\to256$ dá 2,0001 ($1/320$) e 2,0000
($1/640$) em $L_2$ para $u$, igual à série do protocolo. Isso é coerente com
frações temporais $\le1{,}22\times10^{-4}$ (etapa 11).

[INTERPRETAÇÃO] A pressão bruta não tem ordem espacial definida nessas malhas:

- com $\delta t$ fixo, seu erro satura no erro temporal de primeira ordem da
  defasagem (12.4);
- com $\delta t=1/320$, a ordem negativa em $128\to256$ indica erro maior na
  malha mais fina. Isso é compatível com componentes espacial e temporal de
  sinais opostos que se cancelam parcialmente em $128^2$. Os dados não isolam
  esse mecanismo;
- nenhum ponto foi excluído. A pressão bruta é registrada, mas não usada como
  medida espacial.

## 12.4 — Convergência temporal (Taylor–Green, $64^2$, $t=1$)

[DERIVAÇÃO] Ordens esperadas:

- velocidade: o avanço usa Adams–Bashforth de 2.ª ordem na convecção e
  Crank–Nicolson na difusão (etapas 7–8), ambos de segunda ordem em $\delta t$;
- pressão: a correção $p^{n+1}=p^n+\phi-\tfrac{\delta t}{2Re}L_h\phi$ produz
  uma pressão associada a $t^{n+1/2}$. Comparada com a solução em $t^n$, tem
  uma defasagem $O(\delta t)$. A combinação $2p(\delta t/2)-p(\delta t)$ cancela
  o termo de primeira ordem dessa defasagem.

[DECISÃO DE IMPLEMENTAÇÃO] Três estimativas, todas na mesma malha e no mesmo
$t=1$:

1. **Erro contra referência numérica** (etapas 9 e 10.13): $n=20$ a 320 passos
   contra $n=5120$, conferido com 10240. Disponível só em $L_2$, sem pressão
   alinhada.
2. **Autoconvergência** em $64^2$: $d_k=\|q(\delta t_k)-q(\delta t_k/2)\|$ para
   $n=20$ a 640. Com a mesma malha, o erro espacial se cancela em primeira
   aproximação. Pressão alinhada com $n=20$ a 320.
3. **Três níveis por malha** (etapa 11):
   $\log_2(\|q(\delta t)-q(\delta t/2)\|/\|q(\delta t/2)-q(\delta t/4)\|)$ em
   cada $N$.

[RESULTADO EXPERIMENTAL] Ordens temporais (Python e Fortran iguais nos dígitos
mostrados):

| Método | Campo | Ordens locais ($L_2$) | Inclinação ($R^2$) |
| --- | --- | --- | --- |
| referência (etapa 9/10.13) | $u$, $v$ | 2,0001; 2,0003; 2,0011; 2,0042 | 2,001 (≈1) |
| referência (etapa 9/10.13) | $p$ bruta | 0,9923; 0,9963; 0,9982; 0,9991 | 0,9966 (≈1) |
| autoconvergência | $u$, $v$, $\omega$ | 2,0000 (todas as transições, nas três normas) | 2,000 (≈1) |
| autoconvergência | $p$ bruta | 0,9883; 0,9944; 0,9972; 0,9986 | 0,9949 (≈1) |
| autoconvergência | $p$ alinhada | 2,041; 2,021; 2,010 | 2,024 (≈1) |

Três níveis, de $16^2$ a $256^2$: $u$, $v$ e $\omega$ com ordem
$2{,}00000$; pressão bruta entre 0,99862 e 0,99932.

[INTERPRETAÇÃO] Velocidades e vorticidade apresentam segunda ordem temporal
nas três estimativas e em todas as malhas. A pressão bruta tem ordem próxima
de 1, como prevê a defasagem. A pressão alinhada tem ordem que decresce para 2
(2,041 → 2,010). Isso é compatível com segunda ordem após a remoção do termo de
primeira ordem, mas com termos de ordem superior ainda visíveis em $n=20$ a
80. Não se afirma segunda ordem para a pressão bruta.

[INTERPRETAÇÃO] Influência do erro espacial: a estimativa 1 compara contra uma
referência na mesma malha, e a 2 contra a mesma malha com metade do passo.
Assim, o erro espacial de $64^2$ não entra nessas diferenças em primeira
aproximação. Os valores coincidem com os da estimativa 3 em todas as malhas,
o que indica independência da malha no intervalo ensaiado.

## 12.5 — Casos físicos

[DECISÃO DE IMPLEMENTAÇÃO] Método:

- ordem aparente pela razão das diferenças sucessivas em três malhas,
  $p=\log_2(\|q_N-Rq_{2N}\|/\|q_{2N}-Rq_{4N}\|)$, no instante final;
- para grandezas escalares, $p=\log_2|f_N-f_{2N}|/|f_{2N}-f_{4N}|$ só quando
  $R=(f_{2N}-f_{4N})/(f_N-f_{2N})\in(0,1)$ (convergência monotônica). Com
  $R<0$, a sequência é classificada como oscilatória; com $R\ge1$, divergente;
  com diferença nula, sem ordem;
- regressão de $\|q_N-Rq_{2N}\|$ contra $h$ com ao menos três pares.

Essas são ordens aparentes, sem solução analítica.

[DECISÃO DE IMPLEMENTAÇÃO] Extrapolação de Richardson e GCI não foram
aplicadas. Ambas supõem que as três malhas estão no regime assintótico de uma
única ordem e que a grandeza converge monotonicamente. No KH, a ordem aparente
varia de 0,92–1,31 para 1,58–2,18 entre as duas trincas, e o regime não está
estabelecido. No dipolo, as ordens são estáveis, mas há só duas trincas, e o
centro do dipolo é quantizado em $\Delta x$. Uma estimativa de erro com fator
de segurança não teria base verificada nesses dados.

### Dipolo ($\psi_0=0{,}1$, hipótese experimental; $32^2$–$256^2$; $\chi$ excluído)

[RESULTADO EXPERIMENTAL] Ordens aparentes em $L_2$ (Python = Fortran):

| Campo | 32–64–128 | 64–128–256 | Regressão 32–256 ($R^2$) |
| --- | --- | --- | --- |
| $u$ | 1,955 | 1,963 | 1,959 (0,999998) |
| $v$ | 1,963 | 1,972 | 1,968 (0,999998) |
| $p$ | 1,969 | 1,969 | 1,969 (0,999999) |
| $\omega$ | 1,968 | 1,975 | 1,971 (0,999999) |

Em $L_1$ e $L_\infty$, as ordens aparentes ficam entre 1,884 e 2,023.

[RESULTADO EXPERIMENTAL] Grandezas no instante final:

- energia: monotônica, com ordem aparente 1,739 (32–64–128) e 1,892
  (64–128–256);
- enstrofia: monotônica, com 2,553 e 2,213;
- $x$ do dipolo: 0,5625; 0,546875; 0,546875; 0,550781. É quantizado nos
  vértices: $\Delta x=0{,}031$ a $0{,}0039$. As diferenças são nulas ou de uma
  célula, e a ordem não é definida.

[INTERPRETAÇÃO] Velocidades, pressão e vorticidade do dipolo convergem com
ordem aparente próxima de 2 e estável entre as duas trincas. Isso é coerente
com o Taylor–Green, sem equivaler a uma ordem medida contra solução exata. A
posição do núcleo, medida por extremo em vértices, não tem resolução para
estimar ordem. A diferença entre $64^2$/$128^2$ e $256^2$ é de uma célula de
$256^2$.

### Kelvin–Helmholtz (caso 1; Fortran $16^2$–$128^2$, Python $16^2$–$64^2$)

[RESULTADO EXPERIMENTAL] Ordens aparentes em $L_2$:

| Campo | 16–32–64 (Python = Fortran) | 32–64–128 (só Fortran) |
| --- | --- | --- |
| $u$ | 1,286 | 1,855 |
| $v$ | 1,030 | 2,182 |
| $p$ | 1,153 | 2,119 |
| $\omega$ | 0,924 | 1,710 |
| $\chi$ | 1,307 | 1,577 |

Em $L_\infty$, 16–32–64 fica entre 0,39 e 1,35 e 32–64–128 entre 0,69 e 1,91.
A regressão 16–128 (Fortran) dá inclinações de 1,32 a 1,64 com
$R^2=0{,}959$–$0{,}997$. Python não tem trinca suficiente para regressão.

[RESULTADO EXPERIMENTAL] Resolução e escalar (`kelvin_helmholtz_resolucao.csv`):

| $N$ | $\Delta y$ | $\delta/\Delta y$ | $U_0\Delta y\,Re$ | max $\lvert\omega\rvert$ ($t=0$) | min $\chi$ (trajetória) | max $\chi$ | Só Fortran |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 0,0625 | 0,4 | 62,5 | 20,36 | −0,166 | 1,771 | não |
| 32 | 0,03125 | 0,8 | 31,3 | 26,62 | −0,201 | 1,645 | não |
| 64 | 0,01563 | 1,6 | 15,6 | 29,06 | −0,0639 | 1,500 | não |
| 128 | 0,00781 | 3,2 | 7,8 | 29,76 | $1{,}4\times10^{-9}$ | 1,500 | sim |

Aqui $\delta=2R_j/P_j=0{,}025$ é a escala da tanh do perfil do jato. O pico de
$|\omega|$ do campo contínuo antes da projeção é
$(1+A_x)U_0P_j/(4R_j)=30$. O escalar inicial está em $[0;\,1{,}5]$.

Grandezas integrais (Fortran, 32–64–128), todas monotônicas:

- energia: ordem aparente 1,934;
- enstrofia: 4,222;
- variância de $\chi$: 1,645.

[DERIVAÇÃO] Na equação estacionária 1D $a\,q'=\kappa q''$ discretizada por
diferenças centrais, as soluções discretas são $q_j=A+B\,r^j$, com
$r=(2+Pe_h)/(2-Pe_h)$ e $Pe_h=a\Delta/\kappa$. Para $Pe_h>2$, $r<0$, e a
solução oscila entre nós vizinhos. Esse resultado-modelo, e não o esquema 2D
transiente completo, indica o papel do número de Péclet de célula. Aqui
$U_0\Delta y\,Pe=U_0\Delta y\,Re$ vale de 62,5 a 7,8, acima de 2 em todas as
malhas.

[INTERPRETAÇÃO] Nas malhas grossas, a camada de cisalhamento não é resolvida:

- $\delta/\Delta y<1$ em $16^2$ e $32^2$;
- o pico inicial de $|\omega|$ atinge só 68 % (16²) e 89 % (32²) do valor
  contínuo;
- as ordens aparentes de 16–32–64 ficam próximas de 1.

Os valores negativos de $\chi$ (até −0,20) e os excessos acima de 1,5 aparecem
nas malhas com $\delta/\Delta y\le1{,}6$ e desaparecem em $128^2$. Isso é
compatível com oscilações dispersivas da discretização central não resolvida.
O modelo de $Pe_h$ não explica sozinho o desaparecimento em $128^2$, onde
$Pe_h$ ainda é 7,8: os gradientes ficam resolvidos pela malha antes de a
condição $Pe_h<2$ valer. Não se impõe ordem ao KH. A trinca 32–64–128 sugere
aproximação do regime de segunda ordem, sem confirmação: faltaria $256^2$, não
admitido pelo critério inicial.

### Contribuição temporal (reaproveitada da etapa 11)

[RESULTADO EXPERIMENTAL] $\|q(\delta t)-q(\delta t/2)\|$ sobre a diferença
espacial da malha mais fina:

- KH ($128^2$): $u$ 0,17 %, $\omega$ 0,24 %, $\chi$ 0,19 % e $p$ 3,2 %;
- dipolo ($256^2$): $u$ 0,031 %, $\omega$ 0,041 % e $p$ 6,1 %;
- Taylor–Green: $\le1{,}22\times10^{-4}$ para velocidades e
  $\le1{,}14\times10^{-3}$ para a pressão alinhada.

Divergência e deriva de massa por resolução estão na etapa 11
(`conservacao_vs_resolucao.png`): divergência $\le8{,}6\times10^{-13}$ e deriva
de massa de $\chi\le4{,}4\times10^{-16}$.

## 12.6 — Equivalência Python × Fortran

[RESULTADO EXPERIMENTAL] Taylor–Green:

- campos: diferença relativa máxima de $8{,}5\times10^{-14}$ ($16^2$) a
  $1{,}7\times10^{-14}$ ($256^2$); nenhum dos 60 campos é bit a bit igual;
- normas de erro: diferença relativa máxima de $1{,}3\times10^{-11}$ ($L_1$),
  $1{,}5\times10^{-11}$ ($L_2$) e $3{,}3\times10^{-11}$ ($L_\infty$);
- ordens espaciais e temporais: maior diferença absoluta de $1{,}2\times10^{-7}$;
- razão entre a maior diferença de campo e o menor erro relativo de
  discretização: de $3{,}3\times10^{-11}$ ($16^2$) a $1{,}7\times10^{-9}$
  ($256^2$).

[RESULTADO EXPERIMENTAL] Casos físicos:

- diferença relativa máxima de $3{,}4\times10^{-14}$ nos campos (etapa 11);
- diferença relativa de até $2{,}2\times10^{-13}$ entre as normas das diferenças
  entre malhas;
- ordens aparentes iguais nos dígitos mostrados;
- $L=64NG\varepsilon$ é estimativa não recalibrada fora de $64^2$, porque $G$
  foi calibrado em $64^2$. Em $64^2$, as diferenças ficam abaixo de $L$ com o
  $G$ calibrado.

[INTERPRETAÇÃO] Nenhum campo é bit a bit igual nos casos que usam FFT,
fftpack no Fortran e pocketfft no NumPy (10.8). A equivalência é dentro de
tolerância, não igualdade bit a bit. A diferença relativa nas normas de erro
($\sim10^{-11}$) é maior que nos campos ($\sim10^{-14}$) porque o erro é uma
diferença pequena entre campos grandes, o que amplifica a diferença relativa.
Ainda assim, ela fica 6 ordens de grandeza abaixo do menor erro relativo
medido.

## 12.7 — Saídas

[RESULTADO EXPERIMENTAL] Em `experiments/convergencia/resultados/`:

- `convergencia.json`;
- 15 CSVs: auditoria, erros, ordens, regressões, autoconvergência, três
  níveis, diferenças e ordens dos casos, escalares, KH e Python × Fortran;
- `tabelas_resultados.md`;
- `execucoes/` (6 execuções novas);
- `figuras/`: `tg_convergencia_espacial.png` ($L_2$ e $L_\infty$ contra $h$,
  guias de ordem 1 e 2), `tg_ordens_locais.png`,
  `tg_convergencia_temporal.png`, `casos_diferencas_sucessivas.png`,
  `contribuicao_temporal.png`, `python_fortran_escala.png` e
  `kh_minimo_escalar.png`.

Testes: `tests/test_convergencia.py`, 13 aprovados.

## Limitações

[LIMITAÇÃO] Limites desta análise:

- as ordens espaciais com solução analítica valem para Taylor–Green,
  $Re=10$, $t=1$ e um modo, de $16^2$ a $256^2$;
- os casos físicos têm só ordens aparentes, sem solução exata;
- o KH não tem regime assintótico estabelecido nem malha acima de $128^2$;
- o $\chi$ do dipolo foi excluído;
- $\psi_0=0{,}1$ é hipótese;
- os núcleos têm resolução de $\Delta x$;
- a referência temporal da etapa 9 só existe em $L_2$;
- a ordem da pressão alinhada foi medida até $n=320$, com termos de ordem
  superior visíveis;
- o limite $64NG\varepsilon$ não foi recalibrado fora de $64^2$;
- não foram feitas extrapolação de Richardson nem GCI.
