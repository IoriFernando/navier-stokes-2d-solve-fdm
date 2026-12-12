# R7 — elementos pré-textuais

Rascunho de resumo, *abstract*, palavras-chave e listas. A versão LaTeX está em `latex/PreTextuais/Resumo.tex`, `Abstract.tex` e `Listas.tex`. O texto sintetiza apenas o que os Capítulos 3–5 sustentam; os números vêm das seções 4.5, 4.7 e 5.1.

## Resumo

Este trabalho desenvolve e analisa uma implementação das equações de Navier–Stokes incompressíveis bidimensionais pelo método das diferenças finitas, com uma referência em Python e uma tradução modular em Fortran. O domínio é retangular e periódico, discretizado por malha cartesiana escalonada. Cada passo de tempo segue um método de projeção: os termos convectivos são extrapolados por Adams–Bashforth, a difusão é tratada por Crank–Nicolson e resolvida por fatoração ADI com o algoritmo de Thomas periódico, e a correção de pressão resolve uma equação de Poisson por transformada rápida de Fourier. Os componentes foram validados isoladamente antes da integração, por solução conhecida, resíduo e comparação entre implementações. O *solver* foi verificado com o vórtice de Taylor–Green e aplicado à instabilidade de Kelvin–Helmholtz, a dipolos vorticais e ao transporte de um escalar passivo. Em Taylor–Green, as ordens espacial e temporal observadas ficaram próximas de dois para velocidades e vorticidade; a pressão bruta apresentou ordem temporal próxima de um. Nos dipolos, o refinamento indicou ordem aparente próxima de dois; em Kelvin–Helmholtz, não se demonstrou regime assintótico, e a comparação com as figuras publicadas foi qualitativa. A implementação em Fortran reproduziu os campos da referência em Python dentro das tolerâncias adotadas, sem identidade bit a bit, e apresentou menores tempos medianos e picos de memória na máquina ensaiada; em Taylor–Green, o *speedup* caiu de 29,4 na malha $16^2$ para 1,34 na malha $256^2$. O limite geral de estabilidade não foi determinado. A contribuição é uma cadeia de implementação rastreável, que separa erro frente à solução analítica, autoconvergência, equivalência entre códigos e semelhança visual com resultados publicados.

**Palavras-chave:** Navier–Stokes; diferenças finitas; método de projeção; Fortran; verificação numérica.

## Abstract

This work develops and analyzes an implementation of the two-dimensional incompressible Navier–Stokes equations by the finite difference method, with a reference implementation in Python and a modular translation into Fortran. The domain is rectangular and periodic, discretized on a staggered Cartesian grid. Each time step follows a projection method: the convective terms are extrapolated by Adams–Bashforth, diffusion is treated by Crank–Nicolson and solved by ADI factorization with the periodic Thomas algorithm, and the pressure correction solves a Poisson equation by fast Fourier transform. The components were validated separately before integration, through known solutions, residuals and comparison between implementations. The solver was verified with the Taylor–Green vortex and applied to the Kelvin–Helmholtz instability, vortex dipoles and passive scalar transport. For Taylor–Green, the observed spatial and temporal orders were close to two for velocities and vorticity; the raw pressure showed temporal order close to one. For the dipoles, refinement indicated an apparent order close to two; for Kelvin–Helmholtz, no asymptotic regime was demonstrated, and the comparison with published figures was qualitative. The Fortran implementation reproduced the fields of the Python reference within the adopted tolerances, without bitwise identity, and showed lower median times and memory peaks on the tested machine; for Taylor–Green, the speedup dropped from 29.4 on the $16^2$ grid to 1.34 on the $256^2$ grid. The general stability limit was not determined. The contribution is a traceable implementation chain that separates error against the analytical solution, self-convergence, equivalence between codes and visual similarity with published results.

**Keywords:** Navier–Stokes; finite differences; projection method; Fortran; numerical verification.

## Lista de abreviaturas e siglas

Somente siglas usadas no texto LaTeX, com a expansão dada nele.

| Sigla | Significado |
| --- | --- |
| AB2 | Adams–Bashforth de segunda ordem |
| ADI | *Alternating Direction Implicit* (direções alternadas implícitas) |
| CFD | *Computational Fluid Dynamics* (dinâmica dos fluidos computacional) |
| CFL | Courant–Friedrichs–Lewy |
| CPU | *Central Processing Unit* |
| DNS | *Direct Numerical Simulation* (simulação numérica direta) |
| FFT | *Fast Fourier Transform* (transformada rápida de Fourier) |
| FFT2 | Transformada rápida de Fourier bidimensional |
| GCI | *Grid Convergence Index* |
| KH | Kelvin–Helmholtz |
| MAC | *Marker-and-Cell* |
| MDF | Método das diferenças finitas |
| MEF | Método dos elementos finitos |
| MVF | Método dos volumes finitos |
| RANS | *Reynolds-Averaged Navier–Stokes* (equações médias de Reynolds) |
| RMS | *Root Mean Square* (valor quadrático médio) |
| TDMA | *TriDiagonal Matrix Algorithm* |

## Lista de símbolos

Notação de `fluxo-de-escrita.md` e das seções 2.2–2.6 e 3.3, agrupada por tipo. A NBR 14724 pede a ordem de apresentação no texto; reordenar após conferir o PDF compilado.

| Símbolo | Significado |
| --- | --- |
| $u, v$ | Componentes da velocidade nas direções $x$ e $y$ |
| $\mathbf{q}$ | Vetor velocidade $(u, v)$ |
| $p$ | Pressão |
| $\phi$ | Correção de pressão do método de projeção |
| $\omega$ | Vorticidade |
| $\chi$ | Escalar passivo |
| $\psi_0$ | Intensidade do dipolo vortical |
| $Re$ | Número de Reynolds |
| $Pe$ | Número de Péclet |
| $L_x, L_y$ | Dimensões do domínio |
| $N_x, N_y$ | Quantidade de pontos independentes |
| $\Delta x, \Delta y$ | Espaçamentos espaciais |
| $\delta t$ | Passo temporal |
| $\alpha$ | Coeficiente $\delta t/(2Re)$ do ADI |
| $\mathbf{H}$ | Termos convectivos explícitos |
| $\Delta_h$ | Laplaciano discreto |
| $G_h$ | Gradiente discreto |
| $D_{xx,h}, D_{yy,h}$ | Operadores discretos horizontal e vertical |
| $I, I_N$ | Operador identidade e matriz identidade |

Cada símbolo da tabela foi localizado no texto LaTeX dos capítulos.
