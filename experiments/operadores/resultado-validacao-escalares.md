# Validação dos operadores escalares periódicos — microetapa 3.2

[DECISÃO DE IMPLEMENTAÇÃO] O caso analítico usa $f(x,y)=\sin(2\pi x)\sin(2\pi y)$ no domínio unitário, amostrado separadamente nas posições de $p$, $u$ e $v$. As referências são $\partial_x f=2\pi\cos(2\pi x)\sin(2\pi y)$, $\partial_y f=2\pi\sin(2\pi x)\cos(2\pi y)$ e $\Delta f=-8\pi^2 f$. A norma RMS é $\sqrt{\sum e_{i,j}^2/(N_xN_y)}$; a norma máxima é $\max|e_{i,j}|$. A ordem compara as malhas $32\times32$ e $64\times64$.

**Ambiente:** Python 3.10.11; NumPy 2.2.6.  
**Comandos na raiz do repositório:**

```powershell
.\.venv\Scripts\python.exe -B -m experiments.operadores.valida_operadores_escalares
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_operators.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

[RESULTADO EXPERIMENTAL] Em 2026-11-17, o script produziu os seguintes valores:

```text
variavel operador norma E16 E32 E64 ordem_32_64
p derivative_x RMS 8.012519467e-02 2.014750133e-02 5.044163044e-03 1.997914
p derivative_x Linf 1.541512221e-01 3.990787407e-02 1.006403706e-02 1.987464
p derivative_y RMS 8.012519467e-02 2.014750133e-02 5.044163044e-03 1.997914
p derivative_y Linf 1.541512221e-01 3.990787407e-02 1.006403706e-02 1.987464
p laplacian RMS 5.047382501e-01 1.266718702e-01 3.169850299e-02 1.998610
p laplacian Linf 9.710555887e-01 2.509097759e-01 6.324436903e-02 1.988160
u derivative_x RMS 8.012519467e-02 2.014750133e-02 5.044163044e-03 1.997914
u derivative_x Linf 1.571712230e-01 4.010097121e-02 1.007617426e-02 1.992689
u derivative_y RMS 8.012519467e-02 2.014750133e-02 5.044163044e-03 1.997914
u derivative_y Linf 1.571712230e-01 4.010097121e-02 1.007617426e-02 1.992689
u laplacian RMS 5.047382501e-01 1.266718702e-01 3.169850299e-02 1.998610
u laplacian Linf 9.900796924e-01 2.521238210e-01 6.332064152e-02 1.993385
v derivative_x RMS 8.012519467e-02 2.014750133e-02 5.044163044e-03 1.997914
v derivative_x Linf 1.571712230e-01 4.010097121e-02 1.007617426e-02 1.992689
v derivative_y RMS 8.012519467e-02 2.014750133e-02 5.044163044e-03 1.997914
v derivative_y Linf 1.571712230e-01 4.010097121e-02 1.007617426e-02 1.992689
v laplacian RMS 5.047382501e-01 1.266718702e-01 3.169850299e-02 1.998610
v laplacian Linf 9.900796924e-01 2.521238210e-01 6.332064152e-02 1.993385
```

[RESULTADO EXPERIMENTAL] Os quatro testes específicos dos operadores e os 21 testes da suíte completa terminaram com `OK`. Os testes específicos também verificam campo constante, vizinhos periódicos em um caso $4\times3$, orientação dos eixos e formas incompatíveis.

[INTERPRETAÇÃO] Todos os erros foram finitos e diminuíram nas três malhas; a menor ordem observada entre $32\times32$ e $64\times64$ foi $1{,}987464$, acima do critério $1{,}8$. Isso valida os operadores escalares nos casos executados, sem estabelecer estabilidade ou convergência de um solver completo.
