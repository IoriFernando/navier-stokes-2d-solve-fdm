# Microetapa 9.10 — auditoria e consolidação da etapa 9

## Base matemática e critérios definidos antes da consolidação

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB* (2006), cap. 12: continuidade e momento nas equações 12.1–12.4 (pp. 252–253), preditor e projeção no Algoritmo 12.1 e na equação 12.9 (pp. 253–254), malha periódica (pp. 255–257), convecção e ADI nas equações 12.31–12.36 (pp. 258–260), Poisson e correção da pressão nas equações 12.44–12.55 (pp. 261–263), CFL e vorticidade nas equações 12.58–12.60 (pp. 264–265), escalar passivo na equação 12.61 (p. 265), condições iniciais nas equações 12.62–12.66 (pp. 266–267), Exercício 12.6 (p. 276) e Figuras 12.5–12.8 (pp. 280–283).

[DERIVAÇÃO] Para uma velocidade solenoidal, a soma dos fluxos discretos periódicos de $\chi$ se anula telescopicamente. A projeção usa $D_hG_h=L_h$, resolve $L_h\phi=D_h\mathbf u^*/\Delta t$ e corrige $\mathbf u^{n+1}=\mathbf u^*-\Delta t G_h\phi$. O modo constante do Poisson é fixado em zero. O escalar usa $H_\chi^n=D_h(\chi^n\mathbf u^n)$; depois da atualização de Navier–Stokes, o passo AB2/ADI produz $\chi^{n+1}$ e forma $H_\chi^{n+1}$ com a nova velocidade. A primeira iteração usa Euler para o termo convectivo.

[DECISÃO DE IMPLEMENTAÇÃO] O livro resolve o Poisson por FFT em $x$ e sistema unidimensional em $y$; a referência Python usa FFT2 com os autovalores do mesmo Laplaciano discreto. O CFL implementado soma máximos separados de $|u|/\Delta x$ e $|v|/\Delta y$, limite conservador para o máximo pontual da equação 12.58. O código projeta a velocidade inicial e fixa a média da pressão. A condição inicial de $\chi$ nos casos Kelvin–Helmholtz é amostrada nos centros; nos dipolos, a faixa tem 21 colunas Python 21–41 para $N_x=64$. Essas são decisões do projeto, não detalhes atribuídos ao livro.

[DECISÃO DE IMPLEMENTAÇÃO] A aprovação desta microetapa exige: os 245 testes anteriores aprovados; seis configurações com JSON, CSV e NPZ de quatro snapshots válidos; uma figura por caso no arranjo das Figuras 12.5–12.8; tempos finais e efetivos consistentes; campos finitos; divergência $<10^{-10}$; deriva das médias de velocidade $<10^{-10}$; deriva da massa de $\chi<10^{-10}$; CFL dentro da referência; e ordens de convergência calculadas apenas para refinamentos por fator dois. A comparação física com as Figuras 12.5–12.8 é avaliada separadamente.

[INTERPRETAÇÃO] O parâmetro $\psi_0=\pm0{,}01$ consta do exercício; $\pm0{,}1$ é hipótese experimental. Sem campos digitais ou código MATLAB oficial, a semelhança visual não prova reprodução quantitativa integral. A ausência de colisão no caso 4A dentro do intervalo é um resultado físico do ensaio, não motivo para alterar parâmetros.

## Resultado da auditoria

[RESULTADO EXPERIMENTAL] O comando `\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v` aprovou 248 testes em 46,433 s (245 anteriores e três novos testes do consolidador). O consolidador leu seis configurações sem repetir simulações. A maior divergência foi $1{,}7053\times10^{-13}$, a maior deriva das médias de velocidade $4{,}135\times10^{-18}$ e a maior deriva de massa do escalar $2{,}2205\times10^{-16}$; todos os CFLs ficaram sob os limites de referência. As ordens espaciais do escalar foram 1,9913 e 1,9979; as temporais, 2,0172, 2,0705 e 2,3220, esta última influenciada pela referência numérica de passo finito. A pressão de Taylor–Green apresentou ordem temporal próxima de um na métrica registrada. Nenhum erro comprovado foi identificado no núcleo.

[RESULTADO EXPERIMENTAL] A reorganização atual tem quatro pastas de casos, contendo seis conjuntos JSON/CSV/NPZ e 24 estados nos tempos solicitados. As quatro figuras geradas do livro mostram os três instantes posteriores ao inicial, em colunas de vorticidade e escalar. O arquivo `resultados_anteriores_etapa09.zip` preservava os seis painéis de quatro instantes e 18 GIFs. O teste CRC do arquivo, a abertura dos seis painéis, dos 18 GIFs (41 ou 80 quadros) e dos 24 PNGs de vorticidade tiveram sucesso na 9.10. Depois, o arquivo foi apagado por decisão do autor (09/12/2026), por ser redundante. O inventário da organização atual contém tamanho e SHA-256; os detalhes estão no [registro de consolidação](../../../experiments/solver/registros/resultado-consolidacao-etapa09.md).

[INTERPRETAÇÃO] As duas ondas do caso 1 e as quatro do caso 2 são compatíveis com as Figuras 12.5–12.6. No caso 3, a intensidade impressa desloca o dipolo muito menos que a Figura 12.7; a intensidade alternativa reproduz aproximadamente o deslocamento, sem provar equivalência de campos. No caso 4A não há colisão até $t=2{,}0538$; no 4B, os núcleos passam de pares verticais de sinais opostos para pares horizontais de sinais opostos, compatível com troca de parceiros e propagação perpendicular. O escalar pode ultrapassar a faixa inicial por causa do esquema centrado; esses extremos foram mantidos. Nos casos 1–2, a modulação do escalar dentro do jato difere da figura impressa; a causa proposta é a amostragem da condição inicial antes da projeção, ainda não confirmada.

## Resultados da consolidação

[RESULTADO EXPERIMENTAL] O [registro de consolidação](../../../experiments/solver/registros/resultado-consolidacao-etapa09.md) conferiu os dados salvos sem repetir simulações. As seis configurações foram aprovadas: divergência máxima $1{,}71\times10^{-13}$, deriva máxima das médias de velocidade $4{,}1\times10^{-18}$, deriva máxima de massa do escalar $2{,}2\times10^{-16}$ e CFL dentro da referência. As ordens observadas foram próximas de 2 no espaço (Taylor–Green: $u,p,\omega$; escalar) e no tempo (velocidade e escalar). A pressão bruta tem ordem próxima de 1 no tempo, por aproximar o meio do passo.

[RESULTADO EXPERIMENTAL] Comparação com o livro: os casos 1 e 2 formam 2 e 4 vórtices por camada, como as Figuras 12.5–12.6. Com $\psi_0=\pm0{,}1$, o dipolo (3B) fica a até uma célula das posições medidas na Figura 12.7, e os quatro núcleos de 4B, a até quatro células das da Figura 12.8, com troca de parceiros e propagação vertical. Com $\pm0{,}1$ também se formam os cogumelos do escalar. Com o parâmetro publicado $\pm0{,}01$, o dipolo avança só $0{,}031$ e a colisão (4A) não ocorre até $t=2{,}0538$.

[INTERPRETAÇÃO] A validação numérica está completa. A reprodução física está parcialmente validada: nos casos 3–4, com a intensidade alternativa (hipótese), as posições dos núcleos medidas em pixels nas Figuras 12.7–12.8 ficam a 1–4 células das simuladas, sem comparação campo a campo. Nos casos 1–2 a concordância é qualitativa: o número de vórtices coincide, e o escalar difere dentro do jato; a hipótese proposta é a modulação de $\pm50\%$ herdada do $u$ não projetado.

[DECISÃO DE IMPLEMENTAÇÃO] Os resultados foram reorganizados em uma pasta por caso, com uma figura no arranjo do livro em `experiments/solver/resultados/<caso>/figuras/`. A pasta `consolidacao_etapa09/figuras/` reúne as quatro figuras comparativas e os seis painéis preservados de quatro instantes. O material anterior ficou arquivado em `resultados_anteriores_etapa09.zip` até 09/12/2026, quando foi apagado; o consolidador passou a tratá-lo como opcional.

## Encerramento

**🟢 CHECKPOINT**
- **STATUS:** validação numérica concluída; reprodução física parcialmente validada.
- **IMPLEMENTADO:** consolidação e inventário de resultados existentes, sem alterar o solver.
- **VALIDADO:** 248/248 testes (245 anteriores e 3 do consolidador), seis séries numéricas, convergência espacial e temporal e integridade das evidências arquivadas.
- **EVIDÊNCIAS:** em `experiments/solver/resultados/consolidacao_etapa09/`: `resumo_validacao.json`, `comparacao_casos.csv`, `convergencia.csv`, `inventario_evidencias.csv`, `validacao_escalar_passivo.json` e dez figuras (quatro comparações e seis painéis de quatro instantes); 18 GIFs nas pastas dos casos; arquivo anterior preservado.
- **METODOLOGIA:** 2.4, 3.1, 3.3, 3.4 e 3.6.
- **DECISÕES:** $\psi_0=\pm0{,}01$ permanece parâmetro publicado; $\pm0{,}1$ é hipótese experimental; não aplicar clipping.
- **PENDÊNCIAS:** comparação campo a campo com dados digitais e código MATLAB oficial, indisponíveis; confirmação da causa da modulação do escalar nos casos 1–2; malha única $64^2$ nos casos físicos.
- **PRÓXIMO PASSO:** etapa 10 — migração modular para Fortran; não iniciada.
