# Validação do algoritmo de Thomas periódico

**Data:** 2026-11-16  
**Microetapa:** [[docs/monografia/etapas/02-thomas-periodico|2 — Thomas periódico]]  
**Seções da monografia:** [[docs/monografia/capitulos/03-metodologia#3.4 Implementação de referência em Python|3.4]], [[docs/monografia/capitulos/03-metodologia#3.6 Casos de validação|3.6]] e [[docs/monografia/capitulos/04-resultados#4.1 Validação dos algoritmos básicos|4.1]]  
**Revisão do código:** árvore de trabalho local, ainda não registrada em commit.  
**Ambiente:** Windows, Python 3.10.11 e NumPy 2.2.6 no ambiente `.venv`.

## Configuração e critério definido antes da execução

Sistema cíclico de quatro incógnitas com $a=c=[-1,-1,-1,-1]$, $b=[4,4,4,4]$, cantos $A_{1,4}=a_1=-1$ e $A_{4,1}=c_4=-1$. A solução conhecida é $x_{\mathrm{ref}}=[1,2,3,4]$ e o lado direito é $d=Ax_{\mathrm{ref}}=[-2,4,6,12]$. A matriz densa de referência é montada no script, com os dois cantos atribuídos explicitamente.

As quatro métricas devem ser finitas e não exceder `1e-12`: erro absoluto $\|x-x_{\mathrm{ref}}\|_2$, erro relativo $\|x-x_{\mathrm{ref}}\|_2/\|x_{\mathrm{ref}}\|_2$, resíduo $\|Ax-d\|_2$ e diferença $\|x-x_{\mathrm{NumPy}}\|_2$, com $x_{\mathrm{NumPy}}$ obtido por `numpy.linalg.solve`. A tolerância absoluta foi escolhida para este pequeno sistema, cujos coeficientes e solução são de ordem unitária.

**Comandos executados a partir da raiz do repositório, em PowerShell:**

```powershell
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas_periodico
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

## Saídas

O arquivo `experiments/tomas/valida_thomas_periodico.py` contém as entradas e reproduz os cálculos. Não foi produzida figura.

[RESULTADO EXPERIMENTAL] Solução conhecida: `[1. 2. 3. 4.]`  
[RESULTADO EXPERIMENTAL] Solução do Thomas periódico: `[1. 2. 3. 4.]`  
[RESULTADO EXPERIMENTAL] Solução do NumPy: `[1. 2. 3. 4.]`  
[RESULTADO EXPERIMENTAL] Norma do erro absoluto: `0.0`  
[RESULTADO EXPERIMENTAL] Erro relativo: `0.0`  
[RESULTADO EXPERIMENTAL] Norma do resíduo: `0.0`  
[RESULTADO EXPERIMENTAL] Diferença para NumPy: `6.377745716588144e-16`.

[RESULTADO EXPERIMENTAL] Os seis testes em `tests/test_cyclic_thomas.py` passaram: solução conhecida com comparação a NumPy e resíduo, sistema de três incógnitas com cantos distintos, dimensão mínima inválida, dimensões incompatíveis, denominador de correção nulo e pivô nulo na matriz auxiliar. Os cinco testes anteriores de `tests/test_thomas.py` também passaram. A execução terminou com `Ran 11 tests` e `OK`.

## Leitura dos resultados

[INTERPRETAÇÃO] As quatro métricas do caso de quatro incógnitas atenderam à tolerância definida. Os testes adicionais exercitam a convenção dos cantos e falhas tratadas pela rotina. Esses resultados validam os casos executados, sem estabelecer precisão para toda matriz cíclica, taxa de convergência ou desempenho. A decomposição usada requer uma matriz auxiliar resolúvel pelo Thomas sem pivotamento e denominador de correção afastado de zero; outra decomposição pode ser necessária quando essas condições falham.

**Critério de aceite deste caso:** atendido.  
**Checkpoint da microetapa:** concluído para a implementação de referência em Python nos casos e condições descritos.
