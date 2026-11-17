# Validação dos operadores escalonados — microetapa 3.3

[DECISÃO DE IMPLEMENTAÇÃO] O caso usa $f(x,y)=\sin(2\pi x)\sin(2\pi y)$ no domínio unitário. Os campos $p$, $u$ e $v$ são amostras separadas de $f$ nas posições escalonadas. O gradiente é comparado com $\partial_x f$ nas faces de $u$ e $\partial_y f$ nas faces de $v$; a divergência, com $\partial_x f+\partial_y f$ nos centros; a vorticidade, com $\partial_x f-\partial_y f$ nos vértices. RMS significa $\sqrt{\sum e_{i,j}^2/(N_xN_y)}$, e Linf é o maior erro absoluto. A ordem compara as malhas $32\times32$ e $64\times64$.

**Ambiente:** Python 3.10.11; NumPy 2.2.6.  
**Comandos na raiz do repositório:**

```powershell
.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalonados
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_operators.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

[RESULTADO EXPERIMENTAL] Em 2026-11-17, o script produziu:

```text
operador norma E16 E32 E64 ordem_32_64
gradient_x RMS 2.014750133e-02 5.044163044e-03 1.261496635e-03 1.999479
gradient_x Linf 3.952074549e-02 1.003974804e-02 2.519954214e-03 1.994254
gradient_y RMS 2.014750133e-02 5.044163044e-03 1.261496635e-03 1.999479
gradient_y Linf 3.952074549e-02 1.003974804e-02 2.519954214e-03 1.994254
divergence RMS 2.849286963e-02 7.133523787e-03 1.784025650e-03 1.999479
divergence Linf 4.029500266e-02 1.008832609e-02 2.522993270e-03 1.999479
vorticity RMS 2.849286963e-02 7.133523787e-03 1.784025650e-03 1.999479
vorticity Linf 4.029500266e-02 1.008832609e-02 2.522993270e-03 1.999479
identidade_max E16 E32 E64
5.684341886e-14 1.136868377e-13 9.094947018e-13
```

[RESULTADO EXPERIMENTAL] Os nove testes específicos de `test_operators.py` e os 26 testes da suíte completa terminaram com `OK`. Os testes específicos incluem campos constantes, bordas e cantos periódicos, formas inválidas, convergência analítica e a identidade $\operatorname{div}_h(G_xp,G_yp)=\Delta_h p$ também em uma malha retangular $4\times3$.

[INTERPRETAÇÃO] Todos os erros RMS e máximos foram finitos e decrescentes; a menor ordem observada foi $1{,}994254$, acima do critério $1{,}8$. O maior desvio da identidade discreta no caso unitário foi $9{,}094947018\times10^{-13}$, abaixo do limite $10^{-10}$. Os resultados validam estes operadores nos casos executados, sem estabelecer convergência ou estabilidade do solver completo.
