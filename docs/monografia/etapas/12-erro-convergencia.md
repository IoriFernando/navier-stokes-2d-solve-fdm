# Etapa 12 — Erro e convergência

[FONTE] LeVeque, *Finite Difference Methods for Ordinary and Partial
Differential Equations* (2007, cap. 1, seções 1.1–1.3), relaciona o erro das
diferenças finitas à expansão de Taylor e define a ordem pelo expoente do
termo dominante. Roache (1998, *AIAA Journal* 36(5), 696–702) separa a
verificação do código, feita contra solução conhecida, da verificação do
cálculo, feita por refinamento sistemático quando não há solução exata. A
[seção 2.8](../capitulos/2-fundamentação/2.8-erro-e-convergencia-numerica.md)
resume essa base.

[DERIVAÇÃO] Se $E_h=Ch^r+o(h^r)$, então, para duas malhas com razão
$h_1/h_2$:

$$
r_{\mathrm{loc}}=\frac{\ln(E_{h_1}/E_{h_2})}{\ln(h_1/h_2)} .
$$

A ordem global é a inclinação de $\ln E$ contra $\ln h$. Ela só indica regime
assintótico se as ordens locais forem estáveis e o ajuste for bom ($R^2$
próximo de 1).

Sem solução exata, usam-se três malhas e diferenças sucessivas:

$$
r_{\mathrm{ap}}=\log_2\frac{\|q_h-Rq_{h/2}\|}{\|q_{h/2}-Rq_{h/4}\|},
$$

em que $R$ é a transferência para a malha grossa. O mesmo vale no tempo, com
$\delta t$ no lugar de $h$ e a malha fixa.

[DERIVAÇÃO] Ordens esperadas no tempo:

- velocidades: segunda ordem (AB2 na convecção e Crank–Nicolson na difusão);
- pressão do método de projeção: associada a $t^{n+1/2}$, com defasagem
  $O(\delta t)$ contra $p(t^n)$;
- pressão alinhada $2p(\delta t/2)-p(\delta t)$: remove o termo de primeira
  ordem dessa defasagem.

## Microetapas

| Microetapa | Conteúdo | Evidência |
| --- | --- | --- |
| 12.1 — Auditoria | 224/224 verificações; dados insuficientes listados; 6 execuções novas de Taylor–Green em $64^2$ (20, 40, 80 passos) | [Registro, 12.1](../../../experiments/convergencia/registros/resultado-erro-convergencia-etapa12.md); `resultados/auditoria.csv` |
| 12.2 — Métricas | $L_1$, $L_2$, $L_\infty$ absolutos e relativos; quatro tipos de comparação separados | `experiments/convergencia/comum/metricas.py`; `resultados/tg_erros.csv` |
| 12.3 — Espacial | Taylor–Green, três séries de $\delta t$, ordens locais e regressões por campo e norma | `tg_ordens_espaciais.csv`; `tg_regressoes_espaciais.csv` |
| 12.4 — Temporal | referência das etapas 9/10.13, autoconvergência em $64^2$ e três níveis por malha | `tg_ordens_temporais.csv`; `tg_temporal_tres_niveis.csv` |
| 12.5 — Casos físicos | ordens aparentes, escalares, resolução do KH, contribuição temporal | `casos_ordens_aparentes.csv`; `kelvin_helmholtz_resolucao.csv` |
| 12.6 — Python × Fortran | diferenças de campos, erros, ordens e diagnósticos contra a escala de discretização | `python_fortran_erros_ordens.csv` |
| 12.7 — Consolidação | JSON, 15 CSVs, tabelas e 7 figuras; metodologia e resultados | `resultados/`; esta nota |

## Decisões

[DECISÃO DE IMPLEMENTAÇÃO] Decisões da etapa:

- reutilizar as 47 execuções da etapa 11. A única execução nova são as 6 de
  Taylor–Green em $64^2$ com 20, 40 e 80 passos, necessárias para a ordem
  temporal da pressão alinhada;
- $L_1=\Delta x\Delta y\sum|e|$ é acrescentada. $L_2$ e $L_\infty$ mantêm as
  definições da etapa 9;
- regressão com no mínimo três pontos válidos. Erros nulos ou não finitos não
  geram ordem;
- três séries de Taylor–Green ($\delta t$ do protocolo, $1/320$ e $1/640$)
  separam o efeito da troca de $\delta t$ em $256^2$;
- nenhum ponto desfavorável foi excluído; a pressão bruta é registrada, mas não
  é usada como medida espacial;
- ordem escalar de três malhas apenas quando a convergência é monotônica;
- sem extrapolação de Richardson ou GCI, porque o regime assintótico não está
  verificado no KH e os dados do dipolo são insuficientes ou quantizados;
- nenhum critério, tolerância, condição inicial ou núcleo numérico alterado.

## Resultados principais

[RESULTADO EXPERIMENTAL] Taylor–Green, espacial:

- $u$, $v$, $\omega$ e pressão alinhada com ordens locais de 1,9908 a 2,0039
  em $L_2$;
- regressão 16–256 entre 1,998 e 2,001 em $L_2$, com $R^2\ge0{,}99999$;
- transição $128\to256$ com $\delta t$ constante: 2,0001 ($1/320$) e 2,0000
  ($1/640$) para $u$;
- pressão bruta sem ordem espacial (regressão 64–256: 0,385, $R^2=0{,}939$).

[RESULTADO EXPERIMENTAL] Taylor–Green, temporal ($64^2$):

- velocidades e $\omega$: 2,0000 por autoconvergência e 2,000–2,004 contra a
  referência da etapa 9;
- pressão bruta: 0,988–0,999;
- pressão alinhada: 2,041, 2,021 e 2,010 (inclinação 2,024);
- três níveis de $16^2$ a $256^2$: velocidades 2,00000 e pressão bruta
  0,9986–0,9993.

[RESULTADO EXPERIMENTAL] Dipolo ($\psi_0=0{,}1$, hipótese): ordens aparentes
1,955–1,975 em $L_2$ e regressões 32–256 de 1,959 a 1,971.

[RESULTADO EXPERIMENTAL] Kelvin–Helmholtz:

- ordens aparentes de 0,92 a 1,31 em 16–32–64 (Python = Fortran);
- 1,58 a 2,18 em 32–64–128 (só Fortran);
- $\delta/\Delta y$ de 0,4 a 3,2;
- $\chi$ negativo até −0,20 em $16^2$–$64^2$, que desaparece em $128^2$.

[RESULTADO EXPERIMENTAL] Python × Fortran:

- campos de Taylor–Green $\le8{,}5\times10^{-14}$ relativo;
- normas de erro $\le3{,}3\times10^{-11}$ relativo;
- ordens $\le1{,}2\times10^{-7}$;
- casos físicos $\le2{,}2\times10^{-13}$ nas normas das diferenças;
- nenhum campo bit a bit igual.

[INTERPRETAÇÃO] Velocidades, vorticidade e pressão alinhada do Taylor–Green
estão no regime assintótico de segunda ordem no espaço e no tempo, nas malhas
e passos ensaiados. A pressão bruta tem primeira ordem temporal pela
defasagem de meio passo, e esse erro domina seu erro espacial. O dipolo tem
ordem aparente estável próxima de 2. O KH não tem regime assintótico
estabelecido: nas malhas grossas, a camada de cisalhamento não é resolvida. A
diferença entre linguagens é desprezível frente ao erro de discretização.

## Limitações

[LIMITAÇÃO] Limites desta etapa:

- ordens contra solução analítica só para Taylor–Green ($Re=10$, $t=1$, um
  modo);
- KH sem malha acima de $128^2$ e Python só até $64^2$;
- $\chi$ do dipolo excluído e $\psi_0=0{,}1$ como hipótese;
- posições dos núcleos com resolução de $\Delta x$;
- referência temporal da etapa 9 só em $L_2$;
- $64NG\varepsilon$ não recalibrado fora de $64^2$;
- sem Richardson nem GCI.

## Checkpoint da etapa 12

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA (12.1–12.7). O KH permanece sem regime assintótico
  demonstrado.
- **IMPLEMENTADO:** `experiments/convergencia/` (métricas, análise, tabelas e
  figuras); `tests/test_convergencia.py`.
- **VALIDADO:**
  - 13/13 testes novos;
  - 224/224 verificações de auditoria;
  - ordens recalculadas dos erros nos testes;
  - equivalência Python × Fortran de erros e ordens.
- **EVIDÊNCIAS:**
  `experiments/convergencia/registros/resultado-erro-convergencia-etapa12.md`;
  `experiments/convergencia/resultados/` (JSON, 15 CSVs, tabelas, 6 execuções
  e 7 figuras).
- **METODOLOGIA:** 2.8, 3.6, 3.7 e 3.8; resultados em 4.2, 4.4, 4.5 e 4.7.
- **DECISÕES:** $L_1$ integral; três séries de $\delta t$; regressão com no
  mínimo três pontos; ordem aparente só com convergência monotônica; sem
  Richardson nem GCI.
- **PENDÊNCIAS:**
  - KH acima de $128^2$ depende de decisão sobre o critério de divergência
    inicial;
  - recalibração de $G$ fora de $64^2$, se for necessária uma tolerância
    rigorosa.
- **PRÓXIMO PASSO:** Etapa 13 — Desempenho (não iniciada).
