# Etapa 2 — Thomas periódico

## Situação

[DECISÃO DE IMPLEMENTAÇÃO] A rotina de referência está em `src/python/thomas.py`, no método `Thomas.cyclic_thomas(a, b, c, d)`. O experimento reproduzível está em `experiments/tomas/valida_thomas_periodico.py` e os testes separados em `tests/test_cyclic_thomas.py`. A implementação Fortran não foi iniciada.

**Checkpoint:** concluído para a referência Python nos sistemas e condições testados. O caso de quatro incógnitas atendeu ao critério de erro absoluto, erro relativo, diferença para NumPy e resíduo; seis testes específicos passaram, além dos cinco testes anteriores do Thomas convencional.

## Ligações para a monografia

- Fundamentação 2.6: [[docs/monografia/capitulos/cap2/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas#Algoritmo de Thomas para sistemas tridiagonais periódicos|matriz cíclica, correção de posto um e limitações]].
- Metodologia 3.4: [[docs/monografia/capitulos/cap3/3.4-implementacao-de-referencia-em-python|interface e implementação Python]].
- Metodologia 3.6: [[docs/monografia/capitulos/cap3/3.6-casos-de-validacao|caso, métricas e critério]].
- Resultados 4.1: [[docs/monografia/capitulos/cap4/4.1-validacao-dos-algoritmos-basicos|valores observados]].
- Evidência: [[experiments/tomas/resultado-validacao-periodico|registro experimental da etapa 2]].

## Fundamentação e decisão

[FONTE] Press et al., *Numerical Recipes: The Art of Scientific Computing*, 3ª edição, seção 2.7.2, pp. 79–80, apresentam sistemas tridiagonais cíclicos e a correção baseada em Sherman–Morrison. O exemplar está em `docs/referencias/`.

[DERIVAÇÃO] Neste projeto, $A=T+\mathbf v\mathbf w^{\mathsf T}$, com $\mathbf v=(a_1,0,\ldots,0,c_n)^{\mathsf T}$ e $\mathbf w=(1,0,\ldots,0,1)^{\mathsf T}$. Resolver $T\boldsymbol\phi^{(1)}=\mathbf d$ e $T\boldsymbol\phi^{(2)}=\mathbf v$ permite calcular $\phi^*=(\phi_1^{(1)}+\phi_n^{(1)})/(1+\phi_1^{(2)}+\phi_n^{(2)})$ e reconstruir $\boldsymbol\phi=\boldsymbol\phi^{(1)}-\phi^*\boldsymbol\phi^{(2)}$, desde que as duas resoluções por Thomas sejam válidas e o denominador não seja nulo.

[DECISÃO DE IMPLEMENTAÇÃO] Os quatro vetores de entrada têm $n\geq3$ elementos; `a[0]` e `c[-1]` representam os cantos. A diagonal de $T$ é modificada somente nas extremidades. A rotina existente de Thomas é reutilizada com as diagonais internas de $n-1$ elementos. O limiar de $10^{-12}$ para pivôs vem da rotina convencional; o mesmo limiar foi aplicado ao denominador da correção. Isso restringe a decomposição implementada e não prova que uma matriz cíclica rejeitada seja insolúvel.

## Critério de aceite e procedimento

No caso de quatro incógnitas, $a=c=[-1,-1,-1,-1]$, $b=[4,4,4,4]$, $x_{\mathrm{ref}}=[1,2,3,4]$ e $d=Ax_{\mathrm{ref}}=[-2,4,6,12]$. Antes da execução, foram definidos quatro limites de `1e-12`: $\|x-x_{\mathrm{ref}}\|_2$, $\|x-x_{\mathrm{ref}}\|_2/\|x_{\mathrm{ref}}\|_2$, $\|Ax-d\|_2$ e $\|x-x_{\mathrm{NumPy}}\|_2$; todos devem ser finitos. O sistema tem coeficientes e solução de ordem unitária, contexto no qual a tolerância absoluta foi adotada.

Na raiz do repositório, em PowerShell:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas_periodico
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

## Evidências e interpretação

[RESULTADO EXPERIMENTAL] Com Python 3.10.11 e NumPy 2.2.6, o erro absoluto, o erro relativo e o resíduo foram `0.0`; a diferença para NumPy foi `6.377745716588144e-16`. Os seis testes do Thomas periódico e os cinco testes anteriores passaram (`Ran 11 tests`, `OK`). Entradas, comandos e saídas estão em [[experiments/tomas/resultado-validacao-periodico|resultado-validacao-periodico.md]].

[INTERPRETAÇÃO] O caso conhecido e os casos especiais executados atenderam aos critérios. Esses dados não estabelecem precisão para outras escalas ou condicionamentos, taxa de convergência ou desempenho. Se a matriz auxiliar tiver pivô inadequado, esta decomposição pode falhar mesmo quando a matriz cíclica original for invertível.

## Checkpoint

**Status:** concluída para a implementação Python nos casos testados.  
**Implementado:** sistema cíclico por duas resoluções de Thomas e correção de posto um.  
**Validado:** solução conhecida, NumPy, quatro métricas numéricas e seis testes específicos.  
**Evidências:** script e registro experimental da etapa 2; 11 testes aprovados no total.  
**Metodologia:** seções 3.4 e 3.6; resultados na seção 4.1.  
**Decisões:** decomposição com diagonal modificada nas extremidades e limiar de `1e-12`.  
**Pendências:** emprego em ADI, comparação com Fortran e estudos de erro/desempenho pertencem a etapas posteriores.  
**Próxima microetapa:** fundamentação teórica de malha e operadores (etapa 3.0).

## Reverificação e ligação com a etapa seguinte

[RESULTADO EXPERIMENTAL] Em 2026-11-17, a partir da raiz do repositório, foram repetidos `.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas_periodico` e `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v`. As quatro métricas do caso conhecido foram novamente `0.0`, `0.0`, `0.0` e `6.377745716588144e-16`; os 11 testes terminaram com `OK`. O registro original de 2026-11-16 permanece em [[experiments/tomas/resultado-validacao-periodico|resultado-validacao-periodico.md]].

[INTERPRETAÇÃO] O checkpoint da referência Python permanece concluído nos casos testados. O plano e os critérios de aceite da próxima etapa estão em [[docs/monografia/etapas/03-malha-e-operadores|etapa 3 — malha e operadores]].

## Checkpoint retrospectivo para a redação (R1)

Síntese dos registros originais, sem nova execução. A indicação anterior de que Fortran ainda não havia começado refere-se ao momento da etapa 2.

**🟢 CHECKPOINT — RETROSPECTIVO**
- **STATUS:** CONCLUÍDA para os sistemas cíclicos testados em Python.
- **IMPLEMENTADO:** duas resoluções de Thomas e correção de posto um.
- **VALIDADO:** quatro métricas abaixo de `1e-12` no caso conhecido e seis testes específicos; 11 testes na suíte daquele momento.
- **EVIDÊNCIAS:** [registro periódico](../../../experiments/tomas/resultado-validacao-periodico.md), incluindo diferença para NumPy de `6,38e-16`.
- **METODOLOGIA:** 3.4 e 3.6; fundamentação em 2.6 e resultados em 4.1.
- **DECISÕES:** decomposição auxiliar com limiar `1e-12`; rejeição dessa decomposição não prova singularidade da matriz original.
- **PENDÊNCIAS:** não extrapolar precisão ou custo para sistemas mal condicionados; revisar citações na redação.
- **PRÓXIMO PASSO:** etapa 3 — malha e operadores, já registrada separadamente.
