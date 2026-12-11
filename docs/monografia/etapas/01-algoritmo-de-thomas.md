# Etapa 1 — algoritmo de Thomas

## Situação

[DECISÃO DE IMPLEMENTAÇÃO] A rotina Python está em `src/python/thomas.py`. O roteiro de validação está em `experiments/tomas/valida_thomas.py` e os testes dos casos especiais em `tests/test_thomas.py`. Não há implementação Fortran desta etapa.

**Checkpoint:** concluído para o Thomas não periódico em Python. O caso de quatro incógnitas passou pela comparação com solução conhecida, `numpy.linalg.solve` e resíduo; cinco testes adicionais passaram para dimensão mínima, dimensões incompatíveis e pivôs nulos. O pseudocódigo do capítulo 2 foi alinhado à recorrência matemática.

## Ligações para a monografia

- Fundamentação 2.6: [[docs/monografia/capitulos/cap2/2.6-solucao-de-helmholtz-poisson-adi-fft-e-thomas|estrutura tridiagonal, eliminação e complexidade]].
- Metodologia 3.4: [[docs/monografia/capitulos/cap3/3.4-implementacao-de-referencia-em-python|descrição da implementação Python]].
- Metodologia 3.6: [[docs/monografia/capitulos/cap3/3.6-casos-de-validacao|matriz, solução conhecida, tolerância e procedimento de validação]].
- Resultados 4.1: [[docs/monografia/capitulos/cap4/4.1-validacao-dos-algoritmos-basicos|valores observados]] identificados em registro experimental.
- Bibliografia: [[docs/referencias/zz-referencias|lista de referências]], com páginas ainda a conferir para cada afirmação.

## Validação executada

O script monta um sistema tridiagonal de quatro incógnitas a partir de uma solução conhecida, compara a solução de Thomas à do NumPy e calcula erro e resíduo. A tolerância usada no script é `1e-12`. Os testes separados verificam as condições especiais de entrada e de pivô.

Com NumPy instalado no ambiente virtual, a execução a partir da raiz do repositório, em PowerShell, é:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

## Evidência disponível e pendência

[RESULTADO EXPERIMENTAL] A execução com Python 3.10.11 e NumPy 2.2.6, no ambiente `.venv`, produziu erro `4.440892098500626e-16`, resíduo `1.7763568394002505e-15` e diferença para NumPy `0.0`. Os cinco testes adicionais terminaram com `OK`. O registro está em [[experiments/tomas/resultado-validacao|resultado-validacao.md]].

O comando `python` global continua sem NumPy instalado e produz `ModuleNotFoundError`; por isso, usar o executável da `.venv`. Para a redação definitiva da monografia, ainda é necessário conferir as páginas exatas das fontes citadas. Essa revisão bibliográfica não altera os resultados numéricos registrados.

## Afirmações permitidas neste estado

[DERIVAÇÃO] A nota de fundamentação apresenta a estrutura tridiagonal e o custo assintótico $O(n)$ do algoritmo.

[DECISÃO DE IMPLEMENTAÇÃO] A implementação Python, o script de validação e os testes de casos especiais estão separados. Os resultados comprovam os casos executados, sem generalizar a precisão para sistemas de outras escalas ou condicionamentos.

## Critérios atendidos e próximos cuidados

1. [DERIVAÇÃO] O pseudocódigo do capítulo 2 agora inicializa $b'_1=b_1$ e $d'_1=d_1$, necessários para a primeira iteração $i=2$. A nota detalhada já usava esses valores.
2. [RESULTADO EXPERIMENTAL] A solução conhecida, a comparação com NumPy e o resíduo atenderam à tolerância absoluta de `1e-12` no sistema de quatro incógnitas; os cinco testes de casos especiais passaram.
3. [DECISÃO DE IMPLEMENTAÇÃO] O checkpoint da referência Python está concluído. Ao estudar o Thomas periódico, definir critérios de validação próprios antes da implementação.
4. [FONTE] Conferir, no exemplar utilizado, as páginas de cada afirmação atribuída a Ford, LeVeque e Danaila antes da redação definitiva da monografia.

## Leitura para fundamentar a implementação

- William Ford, *Numerical Linear Algebra with Applications*, 1ª edição, seções 9.4 (algoritmo de Thomas) e 13.1 (sistemas tridiagonais). Conferir o ano da edição no exemplar: a referência local registra 2015 e a [página da editora](https://www.educate.elsevier.com/book/details/9780123944351) informa publicação em 2014.
- Randall J. LeVeque, *Finite Difference Methods for Ordinary and Partial Differential Equations*, capítulo 1, para a passagem de derivadas discretizadas a sistemas algébricos. [Capítulo na SIAM](https://epubs.siam.org/doi/10.1137/1.9780898717839.ch1).
- Danaila, Joly, Kaber e Postel, *An Introduction to Scientific Computing*, capítulo 12, pp. 251–284, para a relação dos solucionadores lineares com o projeto de Navier–Stokes. [Capítulo na Springer](https://link.springer.com/chapter/10.1007/978-0-387-49159-2_12).

As três obras já possuem exemplares ou trechos em `docs/referencias/`. Antes de citar um argumento específico na monografia, conferir a página exata no exemplar utilizado.

## Checkpoint retrospectivo para a redação (R1)

Este quadro foi recomposto dos registros existentes após o encerramento experimental; não representa uma nova execução. As frases acima sobre Fortran e etapas futuras descrevem o estado histórico da etapa 1.

**🟢 CHECKPOINT — RETROSPECTIVO**
- **STATUS:** CONCLUÍDA para os casos de referência Python registrados.
- **IMPLEMENTADO:** Thomas tridiagonal em `src/python/thomas.py`.
- **VALIDADO:** solução conhecida, comparação com NumPy, resíduo e cinco testes de casos especiais.
- **EVIDÊNCIAS:** [registro do Thomas](../../../experiments/tomas/resultado-validacao.md); erro `4,44e-16`, resíduo `1,78e-15` e diferença para NumPy nula no caso de quatro incógnitas.
- **METODOLOGIA:** 3.4 e 3.6; fundamentação em 2.6 e resultados em 4.1.
- **DECISÕES:** tolerância `1e-12` no ensaio de escala unitária; complexidade $O(n)$ como propriedade algorítmica, não medição de tempo.
- **PENDÊNCIAS:** conferir a edição e as páginas de Ford antes da citação definitiva; não generalizar o erro medido para matrizes arbitrárias.
- **PRÓXIMO PASSO:** etapa 2 — Thomas periódico, já registrada separadamente.
