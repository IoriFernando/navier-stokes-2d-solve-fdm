# Complemento visual da etapa 4 — Figura 12.4

[FONTE] Danaila et al., *An Introduction to Scientific Computing: Twelve Computational Projects Solved with MATLAB* (2007), capítulo 12, seção 12.8.2, Fig. 12.4, p. 274. A figura do livro foi conferida no PDF local em `docs/referencias/`.

[DECISÃO DE IMPLEMENTAÇÃO] O histórico de $\varepsilon_n$ vem do mesmo laço usado na validação da microetapa 4.5. Após revisão visual solicitada pelo usuário, `scripts/plot_heat_validation.py` gera dois PNGs separados. O gráfico espacial usa os campos amostrados em $(x^c,y^m)$, com arrays de forma $(N_x,N_y)$ transpostos para o Matplotlib; duplica somente valores das bordas periódicas para exibir todo o domínio. O degradê divergente de 21 faixas representa o valor analítico de $u$, com branco perto de zero, azul para valores negativos e vermelho para positivos. Os dois campos usam nove níveis de contorno idênticos, de $-0{,}8$ a $0{,}8$: linhas contínuas coloridas para a solução analítica e tracejadas escuras para a numérica. O gráfico de $\varepsilon_n$ usa `semilogy` e uma linha de tolerância $10^{-6}$.

[RESULTADO EXPERIMENTAL] Em 2026-11-19, os comandos abaixo foram executados na raiz do repositório. Para a figura, foi usado Python 3.12.8, NumPy 2.4.4 e Matplotlib 3.10.8, instalados no interpretador `py -3.12`. A suíte e a validação anterior foram executadas no ambiente virtual Python 3.10.11 com NumPy 2.2.6.

```powershell
py -3.12 -B -m scripts.plot_heat_validation
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
.\.venv\Scripts\python.exe -B -m experiments.calor.valida_calor_explicit
```

[RESULTADO EXPERIMENTAL] A execução da figura informou $N_x=20$, $N_y=50$, $\Delta x=0{,}05$, $\Delta y=0{,}04$, $c_{\mathrm{fl}}=1$, $\delta t=4{,}878048780488\times10^{-4}$, 404 iterações e $\varepsilon_{403}=9{,}903155100330\times10^{-7}$. O primeiro valor do histórico foi $1{,}702161999912\times10^{-2}$; o histórico contém 404 valores finitos e decrescentes. O erro frente à solução estacionária analítica foi $E_{L_2}=4{,}815996790829\times10^{-3}$ pela soma ponderada por $\Delta x\Delta y$, $L_2$ normalizado $=3{,}405423988968\times10^{-3}$ e $E_\infty=6{,}797408325241\times10^{-3}$.

[RESULTADO EXPERIMENTAL] A suíte passou com `Ran 31 tests` e `OK`. O experimento anterior preservou os mesmos valores numéricos da parada e dos erros. Os PNGs finais são [[figures/figure_12_4_heat_contours.png|isocontornos]] (2400×2400 pixels, página quadrada) e [[figures/figure_12_4_heat_convergence.png|convergência]] (2400×1500 pixels). Ambos foram salvos a 300 dpi, com metadado PNG de aproximadamente 299,9994 dpi em cada direção devido ao arredondamento do formato. Os arquivos foram abertos e conferidos visualmente. No gráfico espacial, o campo foi centralizado e a barra de cores foi colocada abaixo dele; a proporção física $L_x:L_y=1:2$ permanece preservada dentro da página quadrada.

[INTERPRETAÇÃO] As duas figuras apresentam os mesmos tipos de informação da Fig. 12.4 em arquivos independentes: contornos próximos no gráfico espacial e queda aproximadamente linear de $\varepsilon_n$ no eixo semilogarítmico até a tolerância perto de 400 iterações no gráfico temporal. A parada observada foi na iteração 404. O degradê, os estilos, as cores, a legenda e a proporção física dos eixos diferem da apresentação do livro para facilitar a leitura. O pequeno desvio entre contornos é coerente com o erro de discretização espacial e com a parada antes do equilíbrio exato; o erro $L_2$ ponderado difere do $L_2$ normalizado anterior pelo fator $\sqrt{2}$, pois a área do domínio é 2.

## Atualização visual em 2026-11-23

[DECISÃO DE IMPLEMENTAÇÃO] Os nomes atuais são `figures/heat_contours.png` e `figures/heat_convergence.png`. O script mantém os níveis de contorno idênticos nas duas soluções, o domínio na proporção física 1:2 e a curva de $\varepsilon_n$ em escala semilogarítmica. Os arquivos com prefixo `figure_12_4_` citados acima pertencem ao registro histórico de 2026-11-19.

[RESULTADO EXPERIMENTAL] Com Python 3.12.8, NumPy 2.4.4 e Matplotlib 3.10.8, foram executados na raiz do repositório:

```powershell
py -3.12 -B -m scripts.plot_heat_validation
py -3.12 -B -m unittest discover -s tests -q
```

[RESULTADO EXPERIMENTAL] A geração terminou com $N_x=20$, $N_y=50$, $\delta t=4{,}878048780488\times10^{-4}$, 404 iterações e $\varepsilon_{403}=9{,}903155100330\times10^{-7}$. Os erros estacionários foram $E_{L_2}=4{,}815996790829\times10^{-3}$, $L_2$ normalizado $=3{,}405423988968\times10^{-3}$ e $E_\infty=6{,}797408325241\times10^{-3}$. A suíte terminou com 31 testes e `OK`. Os PNGs atuais foram abertos e inspecionados; as dimensões são 1950×2400 e 2400×1500 pixels, respectivamente, com metadado de aproximadamente 300 dpi.
