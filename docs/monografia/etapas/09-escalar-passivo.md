# Etapa 9 — Escalar passivo: formulação anterior à implementação

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12, equação 12.61 (p. 265), Exercício 12.6 (p. 276), seção 12.9 (pp. 278–279) e Figuras 12.5–12.8 (pp. 280–283). O escalar $\chi$ ocupa centros de células e obedece a $\partial_t\chi+\partial_x(\chi u)+\partial_y(\chi v)=Pe^{-1}\Delta\chi$. O livro orienta calcular o escalar ao fim de cada passo com o campo de velocidades solenoidal, sem realimentação do escoamento.

[DERIVAÇÃO] Na malha escalonada, $u_{i+1/2,j}$ e $v_{i,j+1/2}$ são velocidades nas faces, enquanto $\chi_{i,j}$ é central. A média aritmética dos dois valores vizinhos fornece o escalar na face. A divergência dos fluxos opostos é conservativa: sua soma em todo o domínio periódico se anula telescopicamente. O Laplaciano central periódico é de segunda ordem espacial. Para $H^n=D_h(\chi^n\mathbf u^n)$, o avanço incremental usa $A_xA_y\delta\chi=\Delta t[-(3H^n-H^{n-1})/2+Pe^{-1}L_h\chi^n]$, com $A_d=I-\Delta t L_d/(2Pe)$ e $\chi^{n+1}=\chi^n+\delta\chi$. A primeira iteração usa $H^0$; a fatoração ADI introduz erro local de ordem $\Delta t^3$ no incremento. A velocidade $\mathbf u^{n+1}$, já projetada, forma $H^{n+1}$ para o passo seguinte. Assim, cada fluxo usa escalar e velocidade no mesmo instante e o cálculo acontece após o avanço hidrodinâmico.

[DECISÃO DE IMPLEMENTAÇÃO] $Pe=1000$. Nos casos 1 e 2, amostrar a expressão analítica inicial de $u$ nos centros $(x_{i+1/2},y_{j+1/2})$, independentemente da amostragem nas faces e da projeção. Nos casos 3 e 4, usar 21 colunas centrais, índices Python 21 a 41 para $N_x=64$, conforme a interpretação explícita do exercício adotada para esta etapa. O parâmetro alternativo $\psi_0=0{,}1$ continua hipótese experimental, não valor publicado.

[DECISÃO DE IMPLEMENTAÇÃO] Antes dos experimentos físicos, exigir campos finitos, conservação da massa com erro absoluto menor que $10^{-12}$ em ensaios de validação, erro de solução analítica decrescente ao refinar espaço e tempo, e independência bit a bit dos campos hidrodinâmicos quando o escalar é habilitado sob o mesmo passo. Monitorar média, variância, extremos e valores fora da faixa inicial; não aplicar clipping. O esquema centrado com AB2 e ADI não garante monotonicidade nem positividade.

[LIMITAÇÃO] A conservação decorre da forma de fluxo e da periodicidade, sujeito ao arredondamento. A comparação com figuras impressas é qualitativa; não substitui erros contra campos digitais de referência. A identificação dos quatro núcleos na colisão é ambígua quando eles se aproximam ou se deformam.

## Encerramento experimental

[RESULTADO EXPERIMENTAL] A [validação isolada](../../../experiments/solver/registros/resultado-validacao-passive-scalar.md) verificou conservação da massa até $1{,}11\times10^{-16}$, razão de erro espacial L2 próxima de $0{,}25$ ao dobrar a malha e queda do erro temporal. A regressão final aprovou 245 testes. Os [seis casos completos](../../../experiments/solver/registros/comparacao-casos-completos.md) produziram quatro snapshots por configuração e três GIFs por configuração. Em todos os casos, o CFL ficou abaixo do limite prescrito, a divergência máxima ficou abaixo de $1{,}71\times10^{-13}$ e a deriva de massa do escalar ficou abaixo de $2{,}23\times10^{-16}$.

| Caso | Configuração | Dados e figuras | Critério numérico | Comparação física |
|---|---|---|---|---|
| 1 | Kelvin–Helmholtz | [caso 1](../../../experiments/solver/resultados/caso1_kelvin_helmholtz/) | Aprovado | Qualitativa |
| 2 | Kelvin–Helmholtz | [caso 2](../../../experiments/solver/resultados/caso2_kelvin_helmholtz/) | Aprovado | Qualitativa |
| 3A | Dipolo, $\psi_0=\pm0{,}01$ | [caso 3A](../../../experiments/solver/resultados/caso3_dipolo/) | Aprovado | Deslocamento pequeno |
| 3B | Dipolo, $\psi_0=\pm0{,}1$ | [caso 3B](../../../experiments/solver/resultados/caso3_dipolo/) | Aprovado | Morfologia semelhante à Figura 12.7 |
| 4A | Colisão, $\psi_0=\pm0{,}01$ | [caso 4A](../../../experiments/solver/resultados/caso4_colisao/) | Aprovado | Sem colisão até $t=2{,}0538$ |
| 4B | Colisão, $\psi_0=\pm0{,}1$ | [caso 4B](../../../experiments/solver/resultados/caso4_colisao/) | Aprovado | Reorganização qualitativa dos núcleos |

[INTERPRETAÇÃO] O deslocamento e a morfologia da configuração alternativa sustentam fortemente a hipótese $\psi_0=\pm0{,}1$, mas não estabelecem que esse tenha sido o parâmetro usado pelos autores. A comparação com o livro permanece qualitativa; não há base para afirmar reprodução quantitativa integral.

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA.
- **IMPLEMENTADO:** escalar passivo conservativo, seis configurações físicas e rastreamento de quatro núcleos no caso 4.
- **VALIDADO:** solução analítica, refinamentos, conservação, independência hidrodinâmica e regressão 245/245.
- **EVIDÊNCIAS:** seis pastas de resultados, 24 snapshots, 18 GIFs, CSVs e relatórios vinculados acima.
- **METODOLOGIA:** seções 3.4 e 3.6; fundamentação complementar na seção 2.4.
- **DECISÕES:** $Pe=1000$, condições iniciais do livro, $\psi_0=\pm0{,}1$ apenas como hipótese alternativa e ausência de clipping.
- **PENDÊNCIAS:** comparação quantitativa com campos digitais do livro, que não foram fornecidos.
- **PRÓXIMO PASSO:** microetapa 9.10, ainda não iniciada.
