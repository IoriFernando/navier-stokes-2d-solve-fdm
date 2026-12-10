# Microetapa 9.8 — Propagação do dipolo de vórtices, caso 3

## Referência e método

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB*, capítulo 12: equação 12.58 (p. 264), equações 12.59–12.60 (p. 265), equações 12.65–12.66 (p. 267), Exercício 12.6 (p. 276), seção 12.9 (p. 279) e coluna de vorticidade da Figura 12.7 (p. 282). A figura marca $t=0{,}070822$, $0{,}92068$ e $2{,}0538$.

[DECISÃO DE IMPLEMENTAÇÃO] O domínio é $[0,1)^2$, com $64\times64$ células, $Re=1000$ e CFL de referência $0{,}4$. As condições iniciais originais e projetadas são as validadas na microetapa 9.7. A pressão inicia em zero. O solver existente avança com partida convectiva por Euler e histórico AB2, ADI e Poisson FFT2. O passo é constante por tentativa. O CFL é medido em todos os estados; uma violação exigiria reiniciar toda a trajetória com passo menor. Cada snapshot usa o passo calculado mais próximo do instante impresso. Os campos e os quadros do GIF não são interpolados no tempo.

[DECISÃO DE IMPLEMENTAÇÃO] Os núcleos são os extremos discreto positivo e negativo da vorticidade nos vértices. O centro considera a menor separação periódica e é desenrolado entre passos. A incerteza espacial é pelo menos da ordem de uma célula; deformações dos núcleos podem alterar a posição do extremo independentemente do transporte do centro físico.

## Critérios fixados antes da execução

| Critério | Limite |
|---|---:|
| Divergência inicial | $<10^{-12}$ |
| Divergência temporal | $<10^{-10}$ |
| Deriva de cada média de velocidade | $<10^{-10}$ |
| CFL em todos os passos | $\leq0{,}4(1+10^{-12})$ |
| Erro nos tempos inicial e final | $<10^{-12}$ |
| Erro nos tempos intermediários | $\leq\Delta t/2+10^{-12}$ |

Também se exigiram campos finitos, evolução acima do ruído, extremos de sinais opostos, deslocamento positivo maior que $\Delta x$ e evidências de movimento no GIF. A compatibilidade com a Figura 12.7 foi avaliada separadamente.

## Execução e resultados

[RESULTADO EXPERIMENTAL] A regressão anterior à implementação aprovou 216/216 testes. Os sete testes novos passaram, e a regressão final aprovou 223/223 testes. A execução de referência produziu:

| Métrica | Resultado medido |
|---|---:|
| Malha, $\Delta x=\Delta y$ | $64\times64$, 0,015625 |
| Reynolds, CFL de referência | 1000, 0,4 |
| CFL máximo observado | 0,3990886710151108 |
| $\Delta t_{CFL}$ inicial | 0,05146224759465137 |
| $\Delta t$ definitivo | 0,051344999999999995 |
| Tentativas, passos | 1, 40 |
| Tempo final efetivo | 2,0537999999999994 |
| Divergência inicial | $8{,}1878948066\times10^{-16}$ |
| Divergência máxima global | $9{,}9920072216\times10^{-16}$ |
| Divergência final | $4{,}4408920985\times10^{-16}$ |
| Energia cinética média inicial / final | 0,0001305050222111539 / 0,000048941969631786055 |
| Enstrofia média inicial / final | 0,03694264247067795 / 0,009981243497856932 |
| Média horizontal inicial / final | $1{,}9468829097402584\times10^{-7}$ / $1{,}9468829097400583\times10^{-7}$ |
| Média vertical inicial / final | $-2{,}7174267406345004\times10^{-10}$ / $-2{,}7174267405924517\times10^{-10}$ |
| Deriva máxima de média horizontal / vertical | $6{,}4851\times10^{-20}$ / $7{,}4069\times10^{-20}$ |
| $\max|u_f-u_0|$ / $\max|v_f-v_0|$ | 0,043702813650337936 / 0,021122254960702243 |
| $\max|\omega_f-\omega_0|$ | 1,012704728004902 |
| $x$ inicial / final do centro discreto | 0,25 / 0,28125 |
| Deslocamento horizontal | 0,03125 = $2\Delta x$ |
| Velocidade média estimada | 0,015215697731035158 |
| Quadros do GIF | 41 estados distintos, de $t=0$ a $t=2{,}0538$ |
| Tempo medido de integração e diagnósticos | 0,2417679 s; exclui exportação e figuras |

| Tempo solicitado | Tempo efetivo | Divergência | $\omega_{\min}$ | $\omega_{\max}$ | $x$ do centro |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | $8{,}1879\times10^{-16}$ | -1,6827676867 | 1,6827676867 | 0,25 |
| 0,070822 | 0,051345 | $9{,}9920\times10^{-16}$ | -1,6421059263 | 1,6421059264 | 0,25 |
| 0,92068 | 0,92421 | $5{,}8981\times10^{-16}$ | -1,1307513936 | 1,1307513905 | 0,265625 |
| 2,0538 | 2,0538 | $4{,}4409\times10^{-16}$ | -0,7448865011 | 0,7448864890 | 0,28125 |

[RESULTADO EXPERIMENTAL] O primeiro tempo intermediário difere do solicitado em 0,019477, inferior a $\Delta t/2=0,0256725$. O segundo difere em 0,00353. As médias, divergência e CFL ficaram dentro dos limites fixados. Todos os campos foram finitos. Como há 40 avanços, 41 é o máximo de quadros distintos sem interpolar ou alterar o passo. O GIF foi aberto como GIF válido com 41 quadros e duração de 80 ms por quadro (aproximadamente 12,5 quadros/s após o arredondamento do formato).

## Comparação física com a Figura 12.7

[INTERPRETAÇÃO] Os mapas mostram dois núcleos de sinais opostos, com vorticidade de menor intensidade no tempo final, e pequeno avanço horizontal para a direita. O centro discreto passou de $x=0{,}25$ a $x=0{,}28125$. Na coluna esquerda da Figura 12.7, os núcleos avançam visualmente até a metade direita do domínio no último painel. A geometria e o deslocamento obtidos aqui são, portanto, visivelmente diferentes. O experimento **atende aos critérios numéricos**, mas **não reproduz plenamente a propagação ilustrada pelo livro**.

[LIMITAÇÃO] A figura impressa não fornece os campos numéricos para comparação de erro, e não se pode atribuir causalmente a discrepância a um componente sem ensaios adicionais. Diferenças possíveis incluem o estado inicial projetado, a pressão inicial nula, o passo temporal, a definição de CFL e detalhes não especificados da execução original. A própria seção 12.7 do livro observa que a construção inicial do dipolo não é rigorosamente compatível com Navier–Stokes. A ausência do escalar passivo limita a comparação à coluna esquerda. Não se verificou convergência de malha ou de passo nesta etapa.

[RESULTADO EXPERIMENTAL] Uma checagem exploratória, sem exportar novas figuras, repetiu o caso com 80 passos em $64^2$ ($\Delta t=0{,}0256725$, deslocamento 0,03125, CFL máximo 0,1995443) e com 81 passos em $128^2$ ($\Delta t=0{,}02535556$, deslocamento 0,03125, CFL máximo 0,3960364). As razões energia final/inicial foram 0,37503 e 0,37399; as razões enstrofia final/inicial, 0,27019 e 0,26656. A diferença visual com a Figura 12.7 não desapareceu nessas duas checagens. Elas não substituem um estudo sistemático de convergência nem identificam sua causa.

## Arquivos e comandos

Este registro preserva as métricas históricas do ensaio com $\psi_0=\pm0{,}01$, valor impresso no Exercício 12.6. A pedido do autor, a antiga pasta `resultados/vortex_dipole_caso3/` e suas figuras foram removidas após a investigação da discrepância com a Figura 12.7. A [comparação atual](investigacao-dipolo-caso3.md#resultados-finais-das-duas-configurações) recalcula esse caso em memória e mantém em disco somente os resultados da hipótese $\psi_0=\pm0{,}1$.

Os testes abaixo foram executados durante a microetapa original. A linha de simulação mostra a forma atual de reproduzir o caso publicado fora da pasta de resultados do projeto:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -p 'test_vortex_dipole_caso3.py' -v
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.simulacao.simula_vortex_dipole_caso3 --psi0 0.01 --output "$env:TEMP\caso3_publicado"
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

A checagem exploratória adicional chamou `simulate_case(nx=64, ny=64, n_steps=80)` e `simulate_case(nx=128, ny=128)` com o mesmo Python da `.venv`; não alterou os artefatos da execução de referência.

**CHECKPOINT 9.8:** integração, dados e visualização concluídos; validação numérica aprovada; concordância física com a Figura 12.7 parcial. A próxima microetapa planejada é a 9.9, após revisão deste resultado.
