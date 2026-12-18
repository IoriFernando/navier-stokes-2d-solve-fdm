# Navier–Stokes 2D por diferenças finitas

O solver resolve as equações de Navier–Stokes incompressíveis em duas dimensões
por diferenças finitas e projeção da velocidade. A implementação de referência
em Python/NumPy orientou a implementação em Fortran. O vórtice de Taylor–Green
fornece uma solução analítica de referência para as duas versões. Os casos de
Kelvin–Helmholtz, propagação e colisão de dipolos ilustram a evolução da
vorticidade e o transporte de um escalar passivo.



## Equações do modelo

O modelo adimensional descreve um fluido newtoniano de densidade e viscosidade
constantes em um retângulo periódico em $x$ e $y$, sem força de corpo. A
velocidade é $\mathbf{q}=(u,v)$, a pressão $p$ tem média nula e $Re$ é o número
de Reynolds.

$$
\begin{aligned}
\frac{\partial \mathbf{q}}{\partial t}
+\nabla\cdot(\mathbf{q}\otimes\mathbf{q})
&=-\nabla p+\frac{1}{Re}\Delta\mathbf{q},\\
\nabla\cdot\mathbf{q}&=0.
\end{aligned}
$$

O mesmo campo de velocidade transporta o escalar passivo $\chi$, com
difusividade adimensional $1/Pe$, em que $Pe$ é o número de Péclet.

$$
\frac{\partial\chi}{\partial t}
+\nabla\cdot(\chi\mathbf{q})
=\frac{1}{Pe}\Delta\chi.
$$

Os painéis dos casos físicos mostram $\chi$ ao lado da vorticidade
$\omega=\partial_x v-\partial_y u$.

## Implementação do solver

A malha cartesiana uniforme é escalonada, com $p$ e $\chi$ nos centros das
células, $u$ nas faces normais a $x$ e $v$ nas faces normais a $y$.
A discretização calcula a convecção com diferenças centradas de fluxos e
usa Adams–Bashforth de segunda ordem (AB2), com partida por Euler.
Para a difusão, a fatoração implícita em direções alternadas (ADI) do
esquema de Crank–Nicolson produz sistemas tridiagonais periódicos, resolvidos
pelo algoritmo de Thomas cíclico.

No passo de tamanho $\delta t$, o preditor calcula o incremento
$\delta\mathbf{q}=\mathbf{q}^{*}-\mathbf{q}^{n}$ a partir da pressão em $t_n$.
O termo $\mathbf{H}_h^n$ é a convecção discreta com sinal negativo e
$\Delta_h=\delta_{xx}+\delta_{yy}$ é a soma das diferenças centradas de
segunda derivada em $x$ e $y$. O operador $G_h$ é o gradiente discreto.

$$
\begin{aligned}
A_x A_y\,\delta\mathbf{q}
&=\delta t\left(
-G_h p^n+\tfrac32\mathbf{H}_h^n-\tfrac12\mathbf{H}_h^{n-1}
+\tfrac{1}{Re}\Delta_h\mathbf{q}^n
\right),\\
A_x&=I-\tfrac{\delta t}{2Re}\delta_{xx},\qquad
A_y=I-\tfrac{\delta t}{2Re}\delta_{yy}.
\end{aligned}
$$

Na projeção, a divergência discreta $D_h\mathbf{q}^*$ determina o potencial
$\phi$ de média nula. A compatibilidade $\Delta_h=D_hG_h$ permite eliminar a
divergência da velocidade até o erro numérico da solução de Poisson.

$$
\begin{aligned}
\Delta_h\phi &= \frac{D_h\mathbf{q}^{*}}{\delta t},\\
\mathbf{q}^{n+1} &= \mathbf{q}^{*}-\delta t\,G_h\phi,\\
p^{n+1} &= p^n+\phi-\frac{\delta t}{2Re}\Delta_h\phi.
\end{aligned}
$$

As duas implementações resolvem o Poisson periódico por transformada rápida
de Fourier bidimensional (FFT2). A formulação segue Danaila, Joly, Kaber e
Postel, *An Introduction to Scientific Computing*, capítulo 12.

## Principais resultados

| Ensaio | Resultado observado | Evidência |
| --- | --- | --- |
| Convergência espacial em Taylor–Green | Ordem próxima de 2 para velocidades, vorticidade e pressão alinhada no tempo. Em $t=1$, o erro absoluto de $u$ em $L_2$ caiu de $6{,}59\times10^{-3}$ em $16\times16$ para $2{,}58\times10^{-5}$ em $256\times256$. | [Tabelas de convergência](experiments/convergencia/resultados/tabelas_resultados.md) |
| Convergência temporal em Taylor–Green | Em $64\times64$, ordem próxima de 2 para velocidades e vorticidade e de 1 para a pressão bruta comparada em $t_{n+1}$. | [Análise de convergência](experiments/convergencia/registros/resultado-erro-convergencia.md) |
| Incompressibilidade e conservação | Nas seis configurações físicas em $64\times64$, com $Re=Pe=1000$, a divergência discreta máxima ficou abaixo de $1{,}9\times10^{-13}$ e a deriva absoluta da massa do escalar ficou abaixo de $2{,}3\times10^{-16}$. | [Python](experiments/solver/registros/resultado-consolidacao.md) · [Fortran](experiments/fortran/registros/resultado-casos-fisicos-10-14.md) |
| Equivalência Python × Fortran | Diferença relativa máxima de $1{,}58\times10^{-14}$ entre os campos dos seis casos físicos nos instantes armazenados após $t=0$. | [Validação cruzada](experiments/fortran/registros/resultado-casos-fisicos-10-14.md) |
| Desempenho em Taylor–Green | Para o mesmo tempo físico final, a razão entre as medianas do tempo do solver Python e Fortran foi $2{,}25$ em $64\times64$ e $1{,}34$ em $256\times256$, com dez repetições por configuração. | [Protocolo e medições](experiments/desempenho/registros/resultado-desempenho.md) |

Nos casos de Kelvin–Helmholtz, os modos de perturbação dos casos 1 e 2
produziram, respectivamente, dois e quatro vórtices por camada. Nos casos de
dipolos, $|\psi_0|=0{,}01$ é a intensidade publicada. O ensaio adicional com
$|\psi_0|=0{,}1$ produziu trajetórias mais próximas das figuras de referência.
O esquema centrado também produziu oscilações do escalar junto a interfaces
abruptas.
[Comparação dos casos físicos](experiments/solver/registros/resultado-consolidacao.md)

![Evolução da vorticidade e do escalar passivo em quatro instantes no primeiro caso de Kelvin–Helmholtz](experiments/solver/resultados/consolidacao_etapa09/figuras/painel_4_instantes_caso1.png)

*Kelvin–Helmholtz, caso 1, em malha $64\times64$. Vorticidade à esquerda e
escalar passivo à direita.*

Na auditoria experimental, passaram **360 testes em Python** e **14 testes
Fortran em cada perfil**, Debug e Release.
[Registro da auditoria](experiments/consolidacao/registros/resultado-auditoria-final.md)

## Organização do projeto

| Caminho | Conteúdo |
| --- | --- |
| [src/python/](src/python/) | Solver e módulos numéricos de referência em Python/NumPy |
| [src/fortran/](src/fortran/) | Solver, módulos numéricos e programas de execução em Fortran |
| [tests/](tests/) | Testes dos componentes, do solver integrado e da equivalência entre as linguagens |
| [experiments/](experiments/) | Experimentos reproduzíveis, dados, figuras e registros de validação |
| [validation-exports/](validation-exports/) | Pacotes de evidências consultados pelo NS-Sim |
| [scripts/](scripts/) | Demonstração visual da periodicidade do domínio |
| [Monografia em PDF](IoriFernando-TCC-v1.1.pdf) | Fundamentação, metodologia e resultados do TCC |

A [revisão completa do projeto](https://github.com/IoriFernando/navier-stokes-2d-solve-fdm/tree/904d20c08529ccc331af34e203bd60952ea82653)
reúne o NS-Sim, os arquivos LaTeX, as figuras de apoio e o
[guia de reprodução](https://github.com/IoriFernando/navier-stokes-2d-solve-fdm/blob/904d20c08529ccc331af34e203bd60952ea82653/docs/guia-de-reproducao.md).
