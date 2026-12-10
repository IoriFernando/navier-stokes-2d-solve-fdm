# Microetapa 9.8 — Investigação aprofundada da propagação do dipolo (caso 3)

## Problema

[RESULTADO EXPERIMENTAL] A [investigação anterior](investigacao-dipolo-caso3.md) confirmou fórmulas, fatores, AB2, ADI e projeção, mas o centro do dipolo avançou apenas $0{,}0291$ até $t=2{,}0538$, contra um avanço visual de cerca de $0{,}3$ na Figura 12.7. A causa ficou indeterminada.

## Conferência direta do capítulo

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12. Página renderizada 276 (Exercício 12.6, caso 3): $\psi_0=\pm0{,}01$, $x_v=L_x/4$, $y_v=L_y/2\pm0{,}05$, $l_v=0{,}4\sqrt2\min\{x_v,y_v,L_x-x_v,L_y-y_v\}$, $n_x=n_y=65$, cfl $=0{,}4$, $Re=1000$. Página 267: equações 12.65–12.66, com $u=\partial_y\psi=-2(y-y_v)\psi/l_v^2$ e $v=-\partial_x\psi=2(x-x_v)\psi/l_v^2$. Página 264: equação 12.58, $\Delta t=\text{cfl}/\max(|u|/\Delta x+|v|/\Delta y)$, calculado no campo inicial. Página 282: Figura 12.7, instantes $0{,}070822$, $0{,}92068$ e $2{,}0538$.

[RESULTADO EXPERIMENTAL] A leitura da página renderizada (o texto extraído perdia o símbolo $\sqrt{\ }$) confirma que `vortex_length`, `vortex_velocity` e `vortex_dipole` implementam exatamente os parâmetros e as equações impressos. Nenhuma divergência de interpretação foi encontrada.

## Evidência 1 — Instantes impressos e passo temporal

[DERIVAÇÃO] No ponto médio $(0{,}25;0{,}5)$, $v=0$ por simetria e $u=4a\psi_0l_v^{-2}e^{-a^2/l_v^2}$. Para $\psi_0=0{,}01$, $u=0{,}0882497$ e a equação 12.58 com o máximo pontual dá $\Delta t=0{,}4\,\Delta x/u=0{,}0708218$, com $\Delta x=1/64$.

[RESULTADO EXPERIMENTAL] Os instantes da figura equivalem a $1{,}000003$, $12{,}99996$ e $28{,}99955$ passos desse $\Delta t$. Para $\psi_0=0{,}1$, $\Delta t=0{,}00708218$ e os mesmos instantes equivalem a $10$, $130$ e $290$ passos. Os desvios cabem no arredondamento dos rótulos com cinco algarismos. Logo, os rótulos são compatíveis com as duas intensidades e, sozinhos, não as distinguem.

## Evidência 2 — Limite cinemático

[DERIVAÇÃO] Sem forçamento, a vorticidade é transportada pelo campo de velocidade e difundida por $\nu=10^{-3}$. Em $Re=1000$, a translação de um núcleo coerente não pode superar, de forma sustentada, a maior velocidade do escoamento.

[RESULTADO EXPERIMENTAL] Com $\psi_0=0{,}01$, $\max|u|$ é $0{,}0874$ no início e diminui ao longo da trajetória (até $0{,}0456$). Medido na figura, o centro do dipolo avança $0{,}2858$ entre $t=0{,}070822$ e $t=2{,}0538$, ou seja, $0{,}144$ em média. Isso é $1{,}65$ vez a velocidade máxima inicial do caso publicado.

[INTERPRETAÇÃO] A Figura 12.7 não pode ter sido obtida a partir do campo definido por $\psi_0=0{,}01$ nos instantes rotulados. A discrepância não pode ser explicada por um erro do solver Python que apenas reduza a velocidade de propagação.

## Evidência 3 — Medição da figura e simulação diagnóstica

[DECISÃO DE IMPLEMENTAÇÃO] A página 282 foi renderizada a 200 dpi (`pdftoppm -r 200 -f 32 -l 32`). Nos painéis de vorticidade, o domínio $[0,1]$ foi identificado pelos pixels coloridos, e o centro de cada núcleo, pelo centroide dos pixels saturados (vermelho ou azul). A hipótese $\psi_0=0{,}1$ foi simulada com o mesmo solver, a mesma malha, $Re=1000$, a mesma projeção inicial e o mesmo rastreador subcelular. Trata-se de ensaio diagnóstico: o caso 3 e seus resultados não foram alterados.

| Instante | Figura 12.7 (pixels) | Python, $\psi_0=0{,}01$, $64^2$ | Python, $\psi_0=0{,}1$, $64^2$ | Python, $\psi_0=0{,}1$, $128^2$ |
|---:|---:|---:|---:|---:|
| 0,070822 | 0,2756 | 0,2512 | 0,2664 | 0,2660 |
| 0,92068 | 0,4003 | 0,2660 | 0,3924 | 0,3918 |
| 2,0538 | 0,5614 | 0,2791 | 0,5522 | 0,5503 |
| Avanço do 1º ao 3º quadro | 0,2858 | 0,0279 | 0,2858 | 0,2843 |

[RESULTADO EXPERIMENTAL] Os tempos efetivos dos quadros Python são 0,051345, 0,92421 e 2,0538 para $\psi_0=0{,}01$, e 0,071883, 0,919–0,922 e 2,0538 para $\psi_0=0{,}1$ (passo constante). As execuções com $\psi_0=0{,}1$ tiveram CFL máximo de 0,398 ($64^2$/400 passos), 0,199 ($64^2$/800) e 0,401 ($128^2$/800), além de divergência máxima de até $1{,}8\times10^{-14}$. O deslocamento final variou menos de $0{,}002$ entre essas três execuções.

[INTERPRETAÇÃO] Com $\psi_0=0{,}1$, o solver reproduz o avanço da figura entre o primeiro e o último quadro até a quarta casa decimal. Há um deslocamento constante de cerca de $0{,}01$ nas posições absolutas, compatível com a diferença entre o centroide de pixels saturados e o extremo subcelular. Também são compatíveis as posições verticais dos núcleos (figura: $y\approx0{,}60$ e $0{,}42$; malha: extremos em $0{,}578$ e $0{,}422$). Com o parâmetro publicado, o avanço é dez vezes menor.

## Evidência 4 — Código MATLAB

[FONTE] A página da Springer indica o endereço antigo `www.ann.jussieu.fr/AI2SC` e o arquivo `extras.springer.com`; como registrado na investigação anterior, nenhum pacote oficial foi obtido. Uma busca nova não encontrou `NSE_init_vortex.m` nem `NSE_QNS.m` em fonte primária.

[FONTE] Uma pergunta de terceiro no MATLAB Answers ([189827](https://www.mathworks.com/matlabcentral/answers/189827-i-would-like-to-know-what-is-the-error-in-my-code), 2015) reproduz um `NSE_QNS.m` atribuído ao livro. Para o caso 3, ele contém `nitermax=300`, `nprint=10` e cfl $=0{,}4$, além de chamadas a `NSE_init_vortex` com intensidade $\pm1$ como argumento. O corpo de `NSE_init_vortex` não aparece.

[INTERPRETAÇÃO] Se `nprint=10` corresponde ao programa usado na figura, os quadros saem a cada 10 iterações. Os instantes impressos só são múltiplos de $10\Delta t$ se $\Delta t=0{,}0070822$, isto é, se a velocidade inicial for dez vezes a do caso publicado. Além disso, $290\le$ `nitermax` $=300$. Essa cópia tem procedência não verificada e serve apenas como indício convergente, não como fonte primária. O valor efetivo de $\psi_0$ dentro de `NSE_init_vortex` continua desconhecido.

## Hipóteses descartadas

| Hipótese | Evidência | Situação |
|---|---|---|
| Erro nas equações 12.65–12.66 ou no fator $l_v$ | Página 267/276 renderizada; investigação anterior | Descartada |
| Convecção, viscosidade, AB2, ADI, projeção, tempo | Auditoria anterior; deslocamento estável com $\Delta t/2$ e $128^2$ | Descartada |
| Quantização do rastreador | Ajuste subcelular; medição de pixels | Descartada |
| Convenção CFL (soma dos máximos no Python, máximo pontual no livro) | Muda $\Delta t$ (0,0513 contra 0,0708), mas $\Delta t/2$ não altera o avanço | Descartada como causa |
| Projeção inicial | Altera $\max|u|$ em $<0{,}2\%$ e não altera a vorticidade ($6{,}7\times10^{-16}$) | Descartada |
| Figura gerada com intensidade efetiva dez vezes maior ($\psi_0=0{,}1$) | Limite cinemático, medição da figura, simulação, indício `nprint=10` | **Sustentada** |

[DECISÃO DE IMPLEMENTAÇÃO] A referência pseudoespectral prevista na seção 3.5 do plano não foi implementada: ela era condicionada à falta de explicação, e a evidência acima explica a discrepância sem exigir nova referência numérica.

## Conclusão

[INTERPRETAÇÃO] A implementação Python é consistente com os parâmetros e as equações impressos. A Figura 12.7 é incompatível com $\psi_0=0{,}01$ nos instantes rotulados, por exigir translação 1,65 vez maior que a velocidade máxima do campo; seu deslocamento horizontal é reproduzido quantitativamente com $\psi_0=0{,}1$. A causa mais provável é uma inconsistência do livro entre o parâmetro impresso no Exercício 12.6 e o programa que gerou a figura. Não foi encontrado erro no solver. O caso 3 permanece com $\psi_0=0{,}01$, conforme o enunciado.

## Reprodutibilidade

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.analise.investiga_intensidade_dipolo_caso3 <p282-200dpi.png>
```

[RESULTADO EXPERIMENTAL] O script [`investiga_intensidade_dipolo_caso3.py`](../analise/investiga_intensidade_dipolo_caso3.py) gerou [`intensidade.json`](../resultados/caso3_dipolo/investigacao_intensidade.json) e [`trajetorias_intensidade.csv`](../resultados/caso3_dipolo/investigacao_trajetorias_intensidade.csv). A imagem da página é gerada a partir do PDF de `docs/referencias/` e não é versionada. A regressão aprovou 229/229 testes: os 225 anteriores e quatro novos em `tests/test_investiga_intensidade_dipolo_caso3.py`. O solver, o caso 3 e os resultados anteriores não foram modificados.

[LIMITAÇÃO] O código MATLAB oficial não foi auditado. A posição absoluta medida na figura depende do critério de saturação de cor. Não se pode afirmar se a diferença no programa original está em $\psi_0$, na normalização de `NSE_init_vortex` ou em outro fator multiplicativo equivalente.
