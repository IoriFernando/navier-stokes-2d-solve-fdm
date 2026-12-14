# R7 — elementos pós-textuais

Rascunho dos apêndices e decisão sobre os anexos. A versão LaTeX está em `latex/PosTextuais/Apendices.tex`. Os apêndices só reorganizam material já presente nos capítulos, no [guia de reprodução](../../guia-de-reproducao.md) e na [matriz de evidências](../matriz-de-evidencias.md); não trazem resultado novo.

## Referências

A lista final é gerada de `monografia-latex/referencias.bib` e contém só as obras citadas. A conferência R7 está nas [pendências R7](pendencias-bibliograficas-r7.md).

## Apêndice A — Algoritmos

Pseudocódigos dos três procedimentos centrais, com a notação das seções 2.6 e 3.3.

### A.1 Algoritmo de Thomas

Entrada: diagonais $a_i$ ($i=2,\ldots,n$), $b_i$ ($i=1,\ldots,n$), $c_i$ ($i=1,\ldots,n-1$) e lado direito $d_i$. Saída: $\phi_1,\ldots,\phi_n$. Requer as condições de validade da seção 2.6 (dominância diagonal).

1. $b'_1 \leftarrow b_1$, $d'_1 \leftarrow d_1$.
2. Para $i=2,\ldots,n$: $m_i \leftarrow a_i/b'_{i-1}$; $b'_i \leftarrow b_i - m_i c_{i-1}$; $d'_i \leftarrow d_i - m_i d'_{i-1}$.
3. $\phi_n \leftarrow d'_n/b'_n$.
4. Para $i=n-1,\ldots,1$: $\phi_i \leftarrow (d'_i - c_i\phi_{i+1})/b'_i$.

### A.2 Algoritmo de Thomas periódico

Entrada: as diagonais do sistema periódico, com cantos $a_1$ e $c_n$, e o lado direito $\mathbf d$. Saída: $\boldsymbol\phi$.

1. Formar $T$ a partir das diagonais internas, com $b_1^*=b_1-a_1$ e $b_n^*=b_n-c_n$.
2. Formar $\mathbf v=(a_1,0,\ldots,0,c_n)^{\mathsf T}$.
3. Resolver por Thomas $T\boldsymbol\phi^{(1)}=\mathbf d$ e $T\boldsymbol\phi^{(2)}=\mathbf v$.
4. $\phi^* \leftarrow (\phi_1^{(1)}+\phi_n^{(1)})/(1+\phi_1^{(2)}+\phi_n^{(2)})$.
5. $\boldsymbol\phi \leftarrow \boldsymbol\phi^{(1)}-\phi^*\boldsymbol\phi^{(2)}$.

### A.3 Avanço do *solver* de Navier–Stokes

Entrada: velocidade inicial $\mathbf q^0$ com divergência discreta nula, pressão $p^0$, $\delta t$, $Re$ e número de passos $N$.

1. Preparar uma vez os coeficientes do ADI e os autovalores do Laplaciano usados pelo FFT2.
2. Para $n=0,\ldots,N-1$:
   1. calcular $\mathbf H^n$ e extrapolar $\mathbf H_{\mathrm{AB2}}$ (Euler no primeiro passo);
   2. montar $\mathbf b$ e resolver $(I-\alpha D_{xx})(I-\alpha D_{yy})\,\delta\mathbf q=\mathbf b$ pelas duas varreduras ADI; $\mathbf q^*=\mathbf q^n+\delta\mathbf q$;
   3. calcular $Q=\operatorname{div}_h(\mathbf q^*)/\delta t$;
   4. resolver $\Delta_h\phi=Q$ com média nula e corrigir $\mathbf q^{n+1}=\mathbf q^*-\delta t\,G_h\phi$;
   5. atualizar $\tilde p^{n+1}=p^n+\phi-\alpha\Delta_h\phi$ e subtrair a média.

## Apêndice B — Instruções de reprodução

Resumo do [guia de reprodução](../../guia-de-reproducao.md), que contém a lista completa de comandos. Os comandos são executados em PowerShell, na raiz do repositório.

| Componente | Versão usada |
| --- | --- |
| Sistema | Windows 11 Pro 10.0.26200, x86_64 |
| Python e NumPy | Python 3.10.11; NumPy 2.2.6; Matplotlib 3.10.9 |
| Fortran | GNU Fortran 13.2.0 (MinGW-W64 UCRT) |
| Compilação | CMake 3.29.2, Ninja 1.12.0, CTest 3.29.2 |
| FFT do Fortran | fftpack, revisão `0fffe7c`, incluído no repositório |

Etapas:

1. Criar o ambiente: `python -m venv .venv` e `.\.venv\Scripts\python.exe -m pip install numpy==2.2.6 matplotlib==3.10.9`.
2. Compilar os perfis Debug e Release com `cmake -S src/fortran -B build/<perfil> -G Ninja -DCMAKE_BUILD_TYPE=<Perfil>` e `cmake --build build/<perfil>`.
3. Rodar os testes: `ctest --test-dir build/<perfil> --output-on-failure` e `.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests`.
4. Reproduzir uma etapa com `.\.venv\Scripts\python.exe -B -X utf8 -m <módulo>`, conforme a tabela da seção 5 do guia.
5. Verificar sem simular: `experiments.consolidacao.verifica_reprodutibilidade` regenera os resultados consolidados das etapas 12 e 13 e os compara byte a byte; `experiments.consolidacao.inventario` recalcula o SHA-256 das evidências.

Os tempos das etapas 5 e 13 dependem da máquina. A igualdade bit a bit entre execuções exige o mesmo compilador, flags e bibliotecas; entre Python e Fortran, as diferenças são de arredondamento.

## Apêndice C — Rastreabilidade das evidências

Os resultados complementares não reproduzidos no texto estão nos registros abaixo, um por etapa. A [matriz de evidências](../matriz-de-evidencias.md) liga cada registro às seções da monografia.

| Código | Etapa | Registro principal |
| --- | --- | --- |
| E1 | Thomas | `experiments/tomas/resultado-validacao.md` |
| E2 | Thomas periódico | `experiments/tomas/resultado-validacao-periodico.md` |
| E3 | Malha e operadores | `experiments/operadores/resultado-validacao-etapa-3.md` |
| E4 | Equação do calor | `experiments/calor/resultado-calor-explicito.md` |
| E5 | ADI/Helmholtz | `experiments/calor/resultado-calor-implicito.md` |
| E6 | Poisson | `experiments/poisson/resultado-validacao-poisson.md` |
| E7 | Projeção | `experiments/projection/resultado-validacao.md` |
| E8 | *Solver* e Taylor–Green | `experiments/solver/registros/resultado-validacao-taylor-green.md` |
| E9 | Casos físicos | `experiments/solver/registros/resultado-consolidacao-etapa09.md` |
| E10 | Fortran | `experiments/fortran/registros/resultado-auditoria-final-10-15.md` |
| E11 | Refinamento | `experiments/refinamento/registros/resultado-refinamento-etapa11.md` |
| E12 | Erro e convergência | `experiments/convergencia/registros/resultado-erro-convergencia-etapa12.md` |
| E13 | Desempenho | `experiments/desempenho/registros/resultado-desempenho-etapa13.md` |
| E14 | Ambiente e consolidação | `experiments/consolidacao/registros/resultado-auditoria-final-etapa14.md` |

## Anexos

Não há anexos. As figuras do Capítulo 4 são saídas do projeto; as Figuras 12.5–12.8 de Danaila et al. (2007) são apenas citadas, não reproduzidas, porque pertencem à editora. O `\include` de `PosTextuais/Anexos.tex` foi comentado no arquivo principal; reative-o somente se um documento de terceiros precisar ser anexado com autorização ou dentro do uso permitido.
