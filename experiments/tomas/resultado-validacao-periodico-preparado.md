# Validação do Thomas periódico preparado — microetapa 5.2

[DECISÃO DE IMPLEMENTAÇÃO] Preparar uma matriz cíclica de quatro incógnitas com diagonais $a=(-0{,}25,-1,-0{,}75,-0{,}5)$, $b=(4,5,4{,}5,6)$ e $c=(-0{,}5,-0{,}75,-1,-0{,}5)$. Formar dois lados direitos como $\mathbf d=A\mathbf x_{\mathrm{ex}}$, com $\mathbf x_{\mathrm{ex}}=(1,2,3,4)$ e $\mathbf x_{\mathrm{ex}}=(-1,0{,}5,2,-3)$. Reutilizar a preparação nos dois casos.

O [[docs/monografia/etapas/05-adi-helmholtz#5.2 — Preparação do Thomas periódico|registro da microetapa]] fixa o limite de $10^{-12}$ para as quatro métricas em norma euclidiana.

**Ambiente:** Python 3.12.10 portátil e NumPy 2.2.6.

**Comandos executados na raiz:**

```powershell
python -B -m unittest discover -s tests -v
python -B -m experiments.tomas.valida_thomas_periodico_preparado
python -B -m experiments.tomas.valida_thomas_periodico
python -B -m experiments.tomas.valida_thomas
```

## Resultados observados em 2026-12-07

| Caso | Erro absoluto | Erro relativo | Diferença para NumPy | Norma do resíduo |
| --- | ---: | ---: | ---: | ---: |
| 1 | `2.220446049250e-16` | `4.053961296325e-17` | `4.965068306495e-16` | `1.776356839400e-15` |
| 2 | `2.482534153247e-16` | `6.576393626990e-17` | `2.482534153247e-16` | `1.790180836525e-15` |

[RESULTADO EXPERIMENTAL] Os 35 testes passaram. A regressão periódica da etapa 2 reproduziu erro e resíduo nulos e diferença de `6.377745716588144e-16` para NumPy. No caso tridiagonal convencional, o erro foi `4.440892098500626e-16`, o resíduo foi `1.7763568394002505e-15` e a diferença para NumPy foi nula.

[INTERPRETAÇÃO] Os dois lados direitos satisfizeram os limites com a mesma preparação. As medições desta microetapa tratam da precisão da resolução. Os tempos serão medidos no experimento de comparação previsto na etapa 5.
