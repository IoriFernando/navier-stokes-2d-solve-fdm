# Plano de comparação externa para Taylor–Green

## Objetivo e base do ensaio

Comparar a convergência da velocidade horizontal do solver Fortran com a
obtida por Ferrari e Dumbser no vórtice bidimensional de Taylor–Green.
O ensaio complementa o refinamento em $t_f=1$ do projeto com uma série em
$t_f=0{,}1$, correspondente à configuração publicada.

[FONTE] Ferrari e Dumbser, *A Semi-implicit Finite Volume Scheme for
Incompressible Two-Phase Flows* (2024), seção 4.2, equações (80) e (81) e
Tabela 1. A tabela fornece os erros numéricos em norma $L_2$ da componente
$u$ frente à solução analítica. [Artigo e tabela](https://doi.org/10.1007/s42967-024-00367-0).

[FONTE] Fambri e Dumbser apresentam a solução analítica periódica na
seção 3.4.2. Roache fundamenta a verificação pela solução exata e pelo
refinamento sistemático de malha. [Fambri e Dumbser (2016)](https://arxiv.org/pdf/1602.05806#page=22) ·
[Roache (1998)](https://doi.org/10.2514/2.457).

O projeto já possui a [validação de Taylor–Green](resultado-validacao-taylor-green.md)
e a [rotina para executar a mesma configuração em Fortran](../../fortran/validacao/valida_taylor_green.py).
O [registro da execução reproduzível](resultado-comparacao-taylor-green.md)
reúne o CSV, a figura de convergência e as verificações dos resultados.

## 1. Fixar a configuração e a origem dos dados

[DECISÃO DE IMPLEMENTAÇÃO] Usar o solver Fortran em perfil Release, com
domínio duplamente periódico $[0,2\pi]^2$, viscosidade $\nu=0{,}1$,
equivalente a $Re=10$ na formulação do projeto, e $t_f=0{,}1$. Inicializar
$u$, $v$ e $p$ com a solução analítica em $t=0$, amostrada nas faces e nos
centros correspondentes da malha escalonada.

| Células por direção | Passos da série principal | $\delta t$ do projeto | Passos para a conferência temporal | $L_2(u)$ publicado |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 10 | 0,01 | 20 | $8{,}8420\times10^{-3}$ |
| 100 | 20 | 0,005 | 40 | $2{,}4232\times10^{-3}$ |
| 200 | 40 | 0,0025 | 80 | $6{,}5442\times10^{-4}$ |
| 400 | 80 | 0,00125 | 160 | $1{,}7394\times10^{-4}$ |

A série de conferência usa metade do passo de cada malha e termina no
mesmo instante. O artigo determina o passo pelo critério CFL do seu método.
Conferir os quatro valores publicados diretamente na Tabela 1 antes de
gravar o CSV.

## 2. Implementar e executar a comparação

1. Conferir o executável Release e o ambiente conforme o
   [guia de reprodução](../../../docs/guia-de-reproducao.md). Registrar a
   versão do código, o perfil de compilação e as versões de Python e NumPy.
2. Criar `experiments/fortran/validacao/compara_taylor_green_literatura.py`.
   O script chama `executar_fortran` para os dois passos de cada malha, extrai
   `caso["final"]["erro"]["u"]` e calcula as ordens com
   [`ordem_local`](../../convergencia/comum/metricas.py). A rotina existente
   integra o solver e verifica os diagnósticos de divergência, momento e
   média da pressão.
3. Gravar `experiments/fortran/resultados/taylor_green/comparacao_literatura.csv`
   após completar as oito execuções. Incluir uma linha por malha com $h$,
   $Re$, $t_f$, os dois passos, os respectivos erros, a variação relativa ao
   reduzir o passo, o erro publicado e as ordens locais das duas séries
   principais. A malha inicial tem a ordem local em branco.

Após a implementação, o comando será executado na raiz do repositório.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.fortran.validacao.compara_taylor_green_literatura
```

## 3. Conferir a evidência experimental

[DERIVAÇÃO] O erro do projeto é a norma $L_2$ integral discreta da
diferença entre a velocidade calculada e a solução analítica no mesmo
instante e nas mesmas faces. Para malhas quadradas, $h=2\pi/N$. Como $h$
cai pela metade a cada refinamento, a ordem local é
$r=\log_2(E_{2,\mathrm{grossa}}/E_{2,\mathrm{fina}})$. Calcular essa ordem
separadamente para o projeto e para os erros publicados, usando os valores
completos do CSV antes do arredondamento para a tabela do TCC.

- Conferir quatro malhas com os dois passos previstos, o mesmo $t_f$ e erros
  positivos e finitos. Conferir os diagnósticos de incompressibilidade do
  solver com os critérios que já constam na rotina usada.
- Quantificar, por malha, a mudança do erro ao reduzir $\delta t$. Se ela
  afetar a interpretação da taxa espacial, investigar o passo antes de
  concluir sobre a convergência. Registrar o efeito observado.
- Reexecutar pelo mesmo comando e conferir os valores do CSV no mesmo
  ambiente. Registrar em `experiments/solver/registros/resultado-comparacao-taylor-green.md`
  a configuração, o comando, a origem dos valores externos e o que foi
  observado. O registro é concluído quando os números são rastreáveis e as
  diferenças entre as séries estão explicadas no alcance do ensaio.

## 4. Gerar a figura de convergência

[DECISÃO DE IMPLEMENTAÇÃO] Criar `experiments/fortran/validacao/visualiza_comparacao_taylor_green.py`
para gerar a figura diretamente do CSV da comparação com Matplotlib.
Usar como referência o [gráfico de convergência existente](../validacao/visualiza_taylor_green.py).

- Plotar o erro $L_2(u)$ em função de $h=2\pi/N$ em escala logarítmica nos
  dois eixos. Usar marcadores distintos para **Fortran do projeto** e
  **Ferrari e Dumbser (2024)** e uma linha tracejada de inclinação 2 para
  orientar a leitura do refinamento.
- Conferir os quatro pontos de cada série com o CSV. A legenda ou a fonte
  da figura deve identificar a Tabela 1 do artigo como origem dos valores
  publicados e informar $Re=10$ e $t_f=0{,}1$.
- Exportar `comparacao_convergencia_taylor_green.pdf` e
  `comparacao_convergencia_taylor_green.png` em
  `experiments/fortran/resultados/taylor_green/figuras/`. O PDF vetorial será
  usado no LaTeX e o PNG no registro do experimento.

## 5. Incorporar a comparação à monografia

- **Metodologia 3.8.1.** Após o protocolo existente de Taylor–Green,
  descrever a série em $t_f=0{,}1$, as malhas e a conferência com metade do
  passo. A definição da norma fica na seção 3.8.2.
  [Arquivo da metodologia](../../../monografia-latex/Textuais/03-metodologia/3.8-refinamento-metricas-e-desempenho.tex).
- **Resultados 4.3.1.** Após os resultados de Taylor–Green, apresentar uma
  tabela com a malha, o erro $L_2(u)$ e a ordem local de cada método. Usar
  a figura para discutir as inclinações das duas séries. Atribuir os valores
  externos à Tabela 1 do artigo e registrar a diferença entre os protocolos
  de tempo. As conclusões dizem respeito à velocidade horizontal do vórtice
  periódico nas malhas ensaiadas.
  [Arquivo dos resultados](../../../monografia-latex/Textuais/04-resultados/4.3-precisao-convergencia-e-estabilidade.tex).
- **Referências.** Cadastrar Ferrari e Dumbser (2024) com a chave
  `ferrari2024` e o DOI `10.1007/s42967-024-00367-0`.
  [Bibliografia](../../../monografia-latex/referencias.bib).
