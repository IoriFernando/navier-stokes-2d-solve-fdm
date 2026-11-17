# Síntese da validação da etapa 3 — malha e operadores

[DECISÃO DE IMPLEMENTAÇÃO] A etapa 3 usa o domínio periódico unitário, malhas $16\times16$, $32\times32$ e $64\times64$ e o campo suave $f(x,y)=\sin(2\pi x)\sin(2\pi y)$, amostrado nas posições próprias de cada variável. O erro é a diferença entre o operador numérico e sua expressão analítica na posição do resultado. As métricas são RMS (norma $L_2$ discreta normalizada) e $L_\infty$; a ordem observada compara as duas malhas mais finas. Não há avanço temporal neste experimento.

**Ambiente:** Python 3.10.11; NumPy 2.2.6.  
**Comandos na raiz do repositório:**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalares
.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalonados
```

[RESULTADO EXPERIMENTAL] Em 2026-11-17, os comandos acima foram repetidos. Os 26 testes terminaram com `OK`; os scripts reproduziram os valores dos registros de [[experiments/operadores/resultado-validacao-escalares|operadores escalares]] e [[experiments/operadores/resultado-validacao-escalonados|operadores escalonados]]. Os valores de erro por operador, posição e resolução permanecem nesses registros detalhados.

| Verificação | Critério definido antes do código | Observado | Situação |
| --- | --- | --- | --- |
| Malha e periodicidade | Dimensões, posições e vizinhos nas bordas e cantos corretos. | Seis testes da malha aprovados, incluindo o caso retangular $4\times3$. | Atendido. |
| Derivadas centrais e Laplaciano escalar | Erros RMS e máximos finitos e decrescentes; ordem $\geq1{,}8$. | Ordens de $1{,}987464$ a $1{,}998610$ nos casos de $p$, $u$ e $v$. | Atendido. |
| Gradiente, divergência e vorticidade | Erros RMS e máximos finitos e decrescentes; ordem $\geq1{,}8$. | Ordens de $1{,}994254$ a $1{,}999479$. | Atendido. |
| Identidade $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$ | Desvio máximo $\leq10^{-10}$ no domínio unitário. | Maior desvio: $9{,}094947018\times10^{-13}$ em $64\times64$. | Atendido. |
| Regressão da implementação Python | Todos os testes anteriores e da etapa 3 aprovados. | 26 testes com `OK`. | Atendido. |

[INTERPRETAÇÃO] O menor valor de ordem observado entre todos os operadores foi $1{,}987464$, compatível com a precisão espacial de segunda ordem prevista para o caso suave e periódico testado. A identidade discreta foi satisfeita dentro da tolerância estabelecida. Esses resultados aprovam os componentes espaciais da etapa 3 nos casos executados; não demonstram estabilidade temporal, convergência de um solver de Navier–Stokes, desempenho ou comportamento para outros campos e condições de contorno.
