# Validação do algoritmo de Thomas

**Data:** 2026-11-10  
**Microetapa:** [[docs/monografia/etapas/01-algoritmo-de-thomas|1 — algoritmo de Thomas]]

**Seções da monografia:** [[docs/monografia/capitulos/03-metodologia#3.4 Implementação de referência em Python|3.4]], [[docs/monografia/capitulos/03-metodologia#3.6 Casos de validação|3.6]] e [[docs/monografia/capitulos/04-resultados#4.1 Validação dos algoritmos básicos|4.1]]

**Revisão do código:** árvore de trabalho local, com alterações ainda não registradas em commit.  
**Ambiente:** Windows, Python 3.10.11 e NumPy 2.2.6 no ambiente `.venv`.

## Configuração e critério definido antes da execução

Sistema tridiagonal com diagonal principal `[4, 4, 4, 4]`, subdiagonal e superdiagonal `[-1, -1, -1]`, solução conhecida `[1, 2, 3, 4]` e lado direito `[2, 4, 6, 13]`. O script compara a solução com `numpy.linalg.solve` e calcula as normas euclidianas do erro, do resíduo e da diferença para NumPy. Cada valor deve ser menor ou igual a `1e-12`.

**Comando executado a partir da raiz do repositório:**

```powershell
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas
```

## Saídas

[RESULTADO EXPERIMENTAL] Solução conhecida: `[1. 2. 3. 4.]`  
[RESULTADO EXPERIMENTAL] Solução de Thomas: `[1. 2. 3. 4.]`  
[RESULTADO EXPERIMENTAL] Solução do NumPy: `[1. 2. 3. 4.]`  
[RESULTADO EXPERIMENTAL] Norma do erro: `4.440892098500626e-16`  
[RESULTADO EXPERIMENTAL] Norma do resíduo: `1.7763568394002505e-15`  
[RESULTADO EXPERIMENTAL] Diferença Thomas × NumPy: `0.0`

## Leitura dos resultados

[INTERPRETAÇÃO] O caso de quatro incógnitas atendeu à tolerância das três métricas. A tolerância absoluta de `1e-12` foi aplicada a este pequeno sistema com coeficientes e solução de ordem unitária; sua adequação para outros sistemas deve ser avaliada conforme a escala e o condicionamento de cada problema.

## Casos especiais

**Comando executado a partir da raiz do repositório:**

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

[RESULTADO EXPERIMENTAL] Os cinco testes em `tests/test_thomas.py` passaram: uma equação com solução `[3.0]`; rejeição de dimensões incompatíveis com `ValueError`; e rejeição de pivôs nulos nas posições inicial, intermediária e final com `ZeroDivisionError`. A execução terminou com `Ran 5 tests` e `OK`.

[INTERPRETAÇÃO] Os testes verificam as entradas e as falhas numéricas explicitamente tratadas pela rotina. As exceções esperadas foram observadas; elas não são falhas da execução.

**Critério de aceite deste caso:** atendido.  
**Checkpoint da microetapa:** concluído para a implementação Python de Thomas não periódico.
