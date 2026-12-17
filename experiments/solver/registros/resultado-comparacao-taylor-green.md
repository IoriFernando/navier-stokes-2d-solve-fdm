# Comparação do solver Fortran com Ferrari e Dumbser em Taylor–Green

[FONTE] Ferrari e Dumbser, *A Semi-implicit Finite Volume Scheme for
Incompressible Two-Phase Flows* (2024), seção 4.2, equações (80) e (81) e
Tabela 1. A coluna da literatura no [CSV](../../fortran/resultados/taylor_green/comparacao_literatura.csv)
reproduz os quatro erros $L_2$ da velocidade horizontal $u$ publicados
nessa tabela. [Artigo e Tabela 1](https://link.springer.com/content/pdf/10.1007/s42967-024-00367-0.pdf#page=21).

## Configuração

[DECISÃO DE IMPLEMENTAÇÃO] A comparação adotou o domínio periódico
$[0,2\pi]^2$, a viscosidade cinemática $\nu=0{,}1$ ($Re=10$ no solver do
projeto) e o instante final $t_f=0{,}1$. Os campos iniciais foram amostrados
da solução analítica nas posições da malha escalonada. O avanço foi feito
em Fortran Release. As malhas $50^2$, $100^2$, $200^2$ e $400^2$ usaram,
respectivamente, 10, 20, 40 e 80 passos de tempo, seguidos de uma segunda
execução por malha com o dobro de passos. O artigo usa passos determinados
pelo critério CFL do método de volumes finitos.

[DERIVAÇÃO] O erro do projeto é a norma $L_2$ discreta integral da
diferença entre as velocidades numérica e analítica, nas faces de $u$,
em $t_f$. A ordem local entre malhas sucessivas com razão de
refinamento dois é $\log_2(E_{2,\mathrm{grossa}}/E_{2,\mathrm{fina}})$.
A sensibilidade temporal foi medida pela variação relativa do erro ao
usar metade do passo na mesma malha.

## Resultados

[RESULTADO EXPERIMENTAL] Foram concluídas oito execuções. As ordens da
tabela são calculadas a partir dos erros de cada série antes do
arredondamento para exibição.

| Malha | $L_2(u)$ do projeto | $L_2(u)$ com $\delta t/2$ | $L_2(u)$ publicado | Ordem do projeto | Ordem da literatura |
| ---: | ---: | ---: | ---: | ---: | ---: |
| $50^2$ | $8{,}09995\times10^{-5}$ | $8{,}10033\times10^{-5}$ | $8{,}8420\times10^{-3}$ | — | — |
| $100^2$ | $2{,}02577\times10^{-5}$ | $2{,}02586\times10^{-5}$ | $2{,}4232\times10^{-3}$ | 1,999445 | 1,867459 |
| $200^2$ | $5{,}06490\times10^{-6}$ | $5{,}06514\times10^{-6}$ | $6{,}5442\times10^{-4}$ | 1,999861 | 1,888625 |
| $400^2$ | $1{,}26626\times10^{-6}$ | $1{,}26632\times10^{-6}$ | $1{,}7394\times10^{-4}$ | 1,999965 | 1,911627 |

[RESULTADO EXPERIMENTAL] A maior variação relativa do erro ao dividir o
passo por dois foi $4{,}75\times10^{-5}$ (aproximadamente $0{,}00475\,\%$).
A maior divergência corrigida normalizada nas oito execuções foi
$8{,}45\times10^{-17}$, abaixo do limite de $10^{-12}$ adotado pela rotina
de validação. Os diagnósticos de momento e média de pressão também
atenderam aos critérios dessa rotina.

![Erros L2 de u por espaçamento de malha para o solver Fortran e Ferrari e Dumbser](../../fortran/resultados/taylor_green/figuras/comparacao_convergencia_taylor_green.png)

[PDF vetorial](../../fortran/resultados/taylor_green/figuras/comparacao_convergencia_taylor_green.pdf).

[INTERPRETAÇÃO] Os dois métodos exibem redução do erro compatível com
convergência próxima de segunda ordem para $u$. A pequena sensibilidade
ao passo no Fortran indica predominância da contribuição espacial nas
malhas testadas. Os erros medidos no projeto foram menores em todas as
malhas desse ensaio. A comparação reúne erros frente à mesma solução
analítica sob os protocolos de integração de cada método. A conclusão
se refere à componente horizontal da velocidade do vórtice de
Taylor–Green nas condições indicadas.

## Reprodução e conferência

Executar a partir da raiz do repositório com Python, NumPy e Matplotlib
disponíveis, conforme o [guia de reprodução](../../../docs/guia-de-reproducao.md).

```powershell
cmake --build build/release --target run_component test_taylor_green
ctest --test-dir build/release -R '^test_taylor_green$' --output-on-failure
python -B -X utf8 -W error -m unittest discover -s tests -p '*taylor_green.py' -v
python -B -X utf8 -W error -m experiments.fortran.validacao.compara_taylor_green_literatura
python -B -X utf8 -W error -m experiments.fortran.validacao.visualiza_comparacao_taylor_green
```

[RESULTADO EXPERIMENTAL] A execução usou Windows, GNU Fortran 13.2.0 com
`-std=f2008 -O3`, Python 3.12.14 e NumPy 2.3.5. A figura usou Matplotlib
3.11.2. Foi usado o Python portátil da sessão com os pacotes de
visualização disponíveis na pasta `site-packages` do projeto. O commit de
base era `79e3af4`, com os scripts deste ensaio na árvore de trabalho. O
SHA-256 de `build/release/run_component.exe` foi
`5c6a9f0fe2c75e9acab957d54ddfd72b5b6fb9affee04e3e38f8a5758d8534e3`.

[RESULTADO EXPERIMENTAL] O teste nativo em Release passou. Os 23 testes
Python e Fortran Release passaram, com a classe Fortran Debug ignorada
por ausência do executável correspondente. A reexecução das oito
simulações reproduziu o CSV byte a byte, com SHA-256
`92cc3205b103e21fc5eaf2a2c58d6e6afe49a2ba08df5f2f34c296a3a97715bc`.
Os erros publicados, os passos de tempo e as ordens foram conferidos no
CSV. A figura foi conferida por renderização do PDF vetorial e abertura
do PNG de $2220\times1350$ pixels a 300 dpi.

## Correspondência com a monografia

O domínio, as malhas, os passos, a referência e a norma correspondem à
seção 3.8. A tabela e a figura de convergência sustentam a comparação com
o resultado publicado na seção 4.3.1. O
[plano do ensaio](plano-comparacao-taylor-green.md) localiza as inserções.
