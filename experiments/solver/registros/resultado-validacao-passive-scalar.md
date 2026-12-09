# Validação do escalar passivo periódico

## Fonte, formulação e critério

[FONTE] Danaila et al., *An Introduction to Scientific Computing*, cap. 12, equação 12.61 e texto adjacente (p. 265): o escalar ocupa centros de células, satisfaz advecção e difusão com $Pe^{-1}$ e não realimenta o escoamento. A discretização particular de fluxos e a organização do histórico são decisões desta implementação, descritas na [nota teórica](../../../docs/monografia/etapas/09-escalar-passivo.md).

[DERIVAÇÃO] A divergência dos fluxos nas faces é telescópica no domínio periódico. A soma de $H_\chi$ é zero até arredondamento; o incremento ADI preserva o modo constante. A solução analítica usada é $\chi=C+A\exp[-(k_x^2+k_y^2)t/Pe]\sin[k_x(x-Ut)+k_y(y-Vt)]$, com $C=0{,}4$, $A=0{,}2$, $L_x=2$, $L_y=1$, $U=0{,}3$, $V=-0{,}2$ e $Pe=1000$.

[DECISÃO DE IMPLEMENTAÇÃO] Antes dos ensaios físicos, fixaram-se campos finitos, erro absoluto de massa menor que $10^{-12}$ no teste isolado, queda do erro L2 espacial ao dobrar a malha e queda do erro temporal quando $\Delta t$ é reduzido. A comparação temporal usa uma solução numérica no mesmo espaço com $\Delta t=0{,}00025$, pois o erro espacial domina a diferença para a solução contínua em $64\times48$.

## Resultados

| Malha | $\Delta t$ | Erro L2 contra solução analítica | Erro máximo | Deriva máxima de massa |
|---:|---:|---:|---:|---:|
| $24\times18$ | 0,0005 | $1{,}65010\times10^{-4}$ | $2{,}33342\times10^{-4}$ | $1{,}11\times10^{-16}$ |
| $48\times36$ | 0,0005 | $4{,}15012\times10^{-5}$ | $5{,}86890\times10^{-5}$ | 0 |
| $96\times72$ | 0,0005 | $1{,}03907\times10^{-5}$ | $1{,}46947\times10^{-5}$ | 0 |

[RESULTADO EXPERIMENTAL] As razões L2 entre refinamentos espaciais foram aproximadamente $0{,}2515$ e $0{,}2504$, compatíveis com segunda ordem no caso analítico. Na malha $64\times48$, os erros L2 contra o passo fino foram $1{,}1044\times10^{-7}$, $2{,}7283\times10^{-8}$, $6{,}4956\times10^{-9}$ e $1{,}2991\times10^{-9}$ para $\Delta t=0{,}004$, $0{,}002$, $0{,}001$ e $0{,}0005$. A difusão pura teve erro L2 $7{,}24\times10^{-7}$ em $t=0{,}08$. Todos os ensaios conservaram massa até $1{,}11\times10^{-16}$.

[RESULTADO EXPERIMENTAL] Os testes verificaram escalar constante, fluxo conservativo, difusão, advecção e difusão analíticas, refinamentos, malha retangular, histórico, finitude e entradas inválidas. A regressão geral aprovou **245/245 testes** após a integração dos seis casos. [Dados JSON](../resultados/consolidacao_etapa09/validacao_escalar_passivo.json) e gráfico de convergência (*arquivado*: `validacao_passive_scalar/figuras/convergencia.png`).

## Reprodutibilidade e limite

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.validacao.valida_passive_scalar
.\.venv\Scripts\python.exe -B -X utf8 -W error -m unittest discover -s tests -v
```

[INTERPRETAÇÃO] A conservação e os erros observados validam esta implementação nos testes periódicos descritos. O esquema centrado com AB2 e ADI não preserva automaticamente limites locais de $\chi$; oscilações dos casos físicos são registradas sem clipping.

> Nota da microetapa 9.10: os resultados foram reorganizados em uma pasta por caso ([README](../resultados/README.md)). Os itens marcados como *arquivado* ficavam em `experiments/solver/resultados/resultados_anteriores_etapa09.zip`, apagado por decisão do autor em 09/12/2026 por ser redundante. Os dados numéricos, os painéis e os GIFs equivalentes permanecem nas pastas atuais; os PNGs antigos não foram mantidos.
