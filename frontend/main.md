Levantamento atualizado sem as referências a etapas do TCC.

---

### 1. Estrutura final do aplicativo (5 telas)

| Tela | Objetivo principal | Escopo técnico |
| --- | --- | --- |
| **Início** | Visão geral do projeto e apresentação rápida | Resumo do TCC, fluxograma do método numérico e atalhos para os casos principais |
| **Simular** | Execução personalizada e comparação em tempo real | Seleção de caso base, linguagem (Python/Fortran), parâmetros físicos/numéricos e visualização interativa |
| **Validações anteriores** | Biblioteca navegável de evidências experimentais | Experimentos pré-computados, métricas, gráficos reais e botão para reproduzir o caso na tela *Simular* |
| **Histórico** | Registro local das execuções feitas no app | Listagem de simulações salvas em disco, reabertura de resultados e exportação |
| **Sobre** | Contexto acadêmico e reprodutibilidade | Autoria, orientação, UEMA, referências bibliográficas, versões de compiladores/bibliotecas e licença |

---

### 2. Organização de *Validações anteriores* (agrupada e escalável)

Em vez de 8 abas isoladas com layouts distintos, organize em **5 categorias principais** alimentadas por um único esquema JSON padronizado (`manifest.json`), reduzindo o código de interface e facilitando a navegação na banca:

| Categoria | Conteúdo agrupado |
| --- | --- |
| **1. Núcleo numérico** | Algoritmos de Thomas (convencional e periódico), operadores discretos em malha escalonada, ADI/Helmholtz, Poisson e método da projeção |
| **2. Validação analítica** | Equação do calor 2D (periódica) e vórtices de Taylor–Green comparados às soluções exatas |
| **3. Casos físicos** | Instabilidade de Kelvin–Helmholtz (variações de Reynolds/perturbação), propagação e colisão de dipolos |
| **4. Verificação e convergência** | Equivalência Python × Fortran (diferenças ponto a ponto e tolerâncias), refinamento de malha e ordens de convergência observadas ($L_2$ e $L_\infty$) |
| **5. Desempenho e reprodutibilidade** | Tempo de execução, uso de memória, *speedup* Fortran vs. Python, ambiente de compilação e integridade dos artefatos |

---

### 3. Ficha padrão de cada validação

Todas as validações seguem exatamente o mesmo contrato de dados para renderização automática:

* **Identificação:** Título do experimento e status de aprovação (`Aprovado` / indicador numérico).
* **Objetivo:** O que o experimento verifica.
* **Formulação e método:** Equações governantes, condições de contorno e esquema numérico efetivamente utilizado no caso.
* **Parâmetros:** Resolução da malha ($N_x \times N_y$), números adimensionais ($Re$, $Pe$), passo temporal ($\Delta t$), critério CFL e condições iniciais.
* **Evidências e resultados:** Campos visuais (vorticidade, velocidade, pressão), séries temporais e tabelas de erro/resíduo geradas pelos scripts originais.
* **Critérios de aceitação:** Tolerâncias definidas e valores obtidos (ex.: erro relativo, divergência máxima $\vert{}\nabla \cdot \mathbf{u}\vert{}_{\max}$).
* **Síntese e limitações:** O que ficou demonstrado e o escopo de validade do teste.
* **Ações:**
* **Reproduzir na tela Simular:** Carrega automaticamente os parâmetros da validação no formulário de execução.
* **Exportar evidências:** Salva cópia local dos arquivos originais (`.npz`, `.csv`, `.json` e figuras).



---

### 4. Priorização de funcionalidades (MVP Defesa vs. Pós-Defesa)

#### Essenciais para a defesa (Prioridade Alta)

* **Modo apresentação (tela cheia):** Oculta menus laterais e expande gráficos/campos para projeção em sala.
* **Reprodutor temporal interativo:** *Play/pause*, controle de passo de tempo e seletor de campo escalar/vetorial (vorticidade $\omega$, velocidade $u, v$, magnitude $\vert{}\mathbf{u}\vert{}$ e pressão $p$).
* **Escala de cores sincronizada (Python × Fortran):** Mesmos limites mínimo/máximo e mapa de cores ao comparar resultados lado a lado, evitando distorção visual.
* **Pré-visualização da condição inicial:** Exibição do campo em $t = 0$ antes de iniciar a simulação.
* **Reproduzir validação e comparar:** Execução de um caso validado com sobreposição ou diferença direta em relação ao resultado de referência.

#### Desejáveis se houver folga no cronograma (Prioridade Média/Baixa)

* **Perfis de corte 1D:** Extração de perfis de velocidade em linhas horizontais/verticais ($x = \text{const}$ ou $y = \text{const}$).
* **Esquema visual da malha escalonada:** Diagrama interativo mostrando o posicionamento de $u_{i,j}$, $v_{i,j}$ e $p_{i,j}$ no modo didático.
* **Exportação VTK (ParaView) e alternância de tema (claro/escuro):** Implementar apenas após o núcleo offline estar estável.

---

### 5. Modo didático alinhado ao solver real

Para evitar divergências entre a interface e o código apresentado na arguição, o **Modo didático** deve espelhar exatamente a arquitetura implementada no seu *solver*:

1. **Discretização espacial (Malha escalonada):** Armazenamento deslocado de pressão no centro da célula e componentes de velocidade nas faces para evitar modos espúrios de pressão (*checkerboard*).
2. **Termos convectivos e difusivos:** Formulação explícita ou semi-implícita (conforme a variação implementada em cada caso, deixando explícito qual esquema está ativo).
3. **Velocidade intermediária ($\mathbf{u}^*$):** Cálculo do campo preditor sem a restrição de incompressibilidade.
4. **Equação de Poisson para pressão:** Resolução do sistema linear resultante (via métodos diretos/tridiagonais periódicos, ADI ou transformadas espectrais, conforme a configuração).
5. **Etapa de projeção:** Correção da velocidade ($\mathbf{u}^{n+1} = \mathbf{u}^* - \Delta t \nabla \phi$) para garantir conservação de massa ($\nabla \cdot \mathbf{u}^{n+1} \approx 0$).

Cada componente exibe a equação discreta correspondente, seu papel físico-numérico e um atalho direto para a validação onde aquele bloco foi testado isoladamente.

---

### 6. Arquitetura e plano de execução

#### Stack técnica

* **Interface:** React + TypeScript + Vite + Tailwind CSS + shadcn/ui
* **Visualização científica:** Plotly.js (heatmaps, contornos, perfis 1D e curvas de convergência)
* **Shell Desktop:** `pywebview` (comunicação local sem necessidade de navegador externo)
* **Orquestração Backend:** Python (gerenciamento de manifestos, leitura de `.npz`/`.csv`, chamada de processos)
* **Motor Numérico:** Executáveis Fortran compilados invocados via `subprocess` + módulos Python de referência
* **Persistência e Empacotamento:** Arquivos locais (`JSON`, `CSV`, `NPZ`, binários) empacotados via `PyInstaller` em distribuição **Windows x64 100% offline**.

#### Ordem obrigatória de construção

1. **Marco 1 — Esqueleto empacotado (`Hello World` offline):** Validar `pywebview` + React + chamada a um executável Fortran de teste empacotado com `PyInstaller`, garantindo resolução correta de caminhos relativos no Windows.
2. **Marco 2 — Contrato de dados e *Validações anteriores*:** Estruturar os resultados das validações em pastas padronizadas com `manifest.json` e construir a navegação completa com gráficos reais.
3. **Marco 3 — *Modo didático* e *Modo apresentação*:** Conectar as explicações do método numérico às validações e habilitar visualização limpa para projeção.
4. **Marco 4 — Tela *Simular* e *Histórico*:** Integrar a execução dinâmica (Python e Fortran), reprodutor temporal, comparação lado a lado e salvamento automático no histórico.