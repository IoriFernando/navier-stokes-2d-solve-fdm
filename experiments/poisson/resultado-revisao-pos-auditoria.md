# Revisão numérica após a auditoria do Poisson

[DECISÃO DE IMPLEMENTAÇÃO] Os fatores produzidos pelas preparações de
Thomas e os autovalores dos solvers de Poisson passam a ser de somente
leitura. Os fatores periódicos usados pelo ADI mantêm as mesmas
dimensões e a convenção de um lado direito por coluna. As entradas
declaradas reais nos operadores, no ADI e no calor rejeitam campos
complexos antes da conversão. O Thomas rejeita diagonais complexas
e continua a aceitar RHS complexos. Na substituição, trata as partes real
e imaginária como colunas reais que compartilham a mesma fatoração.
Assim, evita formar o recíproco complexo de um pivô real subnormal.

[DECISÃO DE IMPLEMENTAÇÃO] O Laplaciano aplica duas divisões sucessivas
pelo espaçamento da direção correspondente. O limite de estabilidade
do Euler explícito usa o menor espaçamento $h_{\min}$ e a razão
$h_{\min}/h_{\max}$, mantendo a expressão
$\Delta t_{\max}=\mathrm{CFL}\, h_{\min}^2/[2(1+(h_{\min}/h_{\max})^2)]$.
Essas formas evitam o quadrado isolado de um espaçamento acima da
faixa representável. A malha rejeita comprimentos complexos e
espaçamentos que arredondam para zero.

## Modos regulares em malha alongada

[DERIVAÇÃO] No solver híbrido, a rota padrão continua a usar o Thomas
periódico. Se a preparação desse método rejeitar um modo regular, o
solver pode aproveitar a identidade $M\mathbf 1=k\mathbf 1$, com
$M=D_{yy}+kI$ e $k<0$. Para um RHS $d$, sua parte constante tem
solução $(\bar d/k)\mathbf 1$. Para a parte restante, escrever a
solução de média nula como $z-\bar z\mathbf 1$, com $z_0=0$.
Se $T$ é o bloco de $M$ obtido ao retirar a primeira linha e coluna,
então
$Tz_{1:}=(d-\bar d)_{1:}+k\bar z\mathbf 1$.
Resolvendo com $T$, obtêm-se $v=T^{-1}(d-\bar d)_{1:}$ e
$w=T^{-1}(k\mathbf 1)$. As médias de $v$ e $w$ incluem a primeira
incógnita fixada em zero. Assim,
$\bar z=\bar v/(1-\bar w)$ e $z_{1:}=v+\bar z w$. A preparação guarda
a fatoração de $T$ e a resposta $w$. A normalização e a parte constante
são repostas após a resolução. O limiar do Thomas periódico continua
valendo para seus demais chamadores.

[RESULTADO EXPERIMENTAL] Na malha $4\times16$ com $\Delta x=1$ e
$\Delta y=10^{-7}$, a implementação anterior rejeitou $m=1$ no
denominador cíclico. A revisão recuperou os dois campos manufaturados
abaixo. O campo em $x$ tem fase que gera coeficientes de Fourier com
componentes real e imaginária.

| Variação em $y$ do modo em $x$ | Erro máximo do híbrido | Resíduo máximo do híbrido | Diferença máxima para FFT2 |
| --- | ---: | ---: | ---: |
| Constante | 1,11e-16 | 3,33e-16 | 0 |
| Alternada | 2,37e-30 | 2,22e-16 | 1,97e-30 |

[RESULTADO EXPERIMENTAL] A divisão complexa anterior estourava para um
pivô de $10^{-310}$ com solução representável. Os testes novos cobrem esse
sistema convencional e um lote periódico complexo com coeficientes
subnormais. Os 100 testes passaram. O experimento de Poisson passou,
com diferença máxima de $1{,}78\times10^{-15}$ entre os métodos com RHS
discreto e $1{,}24\times10^{-14}$ no refinamento. As ordens de
convergência observadas continuam entre $1{,}973$ e $2{,}012$.

[INTERPRETAÇÃO] As verificações cobrem a malha alongada e os modos
descritos. A preparação de Poisson deve corresponder aos mesmos
$N_x,N_y,\Delta x,\Delta y$ usados na construção do RHS. O módulo recebe
o array do RHS sem coordenadas próprias. A validação da correção da
velocidade pertence à etapa de projeção.

## Reprodução

Resultados obtidos com Python 3.12.14 e NumPy 2.3.5. Execute na raiz
com o Python do ambiente virtual.

```powershell
python -B -X utf8 -W error -m unittest discover -s tests
python -B -X utf8 -W error -m experiments.poisson.validation
python -B -X utf8 -W error -m experiments.tomas.valida_thomas
python -B -X utf8 -W error -m experiments.tomas.valida_thomas_periodico
python -B -X utf8 -W error -m experiments.tomas.valida_thomas_periodico_preparado
python -B -X utf8 -W error -m experiments.operadores.valida_operadores_escalares
python -B -X utf8 -W error -m experiments.operadores.valida_operadores_escalonados
python -B -X utf8 -W error -m experiments.calor.valida_calor_explicit
python -B -X utf8 -W error -m experiments.calor.valida_calor_implicit
python -B -X utf8 -W error -m experiments.calor.refina_calor
python -B -X utf8 -W error -m experiments.calor.compara_calor
```
