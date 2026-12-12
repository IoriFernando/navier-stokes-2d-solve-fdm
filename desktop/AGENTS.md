AGENTS.md — Navier–Stokes Simulator
Missão e escopo
Construir uma aplicação científica desktop Windows x64, offline, para executar e visualizar os solvers Python e Fortran já desenvolvidos no TCC. A aplicação é uma camada de apresentação, não um novo solver.
- docs/APP_PLAN.md: roteiro, prioridades e critérios de conclusão.
- docs/DESIGN.md: identidade visual e contrato de interface.
- docs/ui-reference/: quatro imagens de referência; não são evidências científicas.
- src/python/, src/fortran/, tests/, experiments/: código e evidências existentes; confirmar caminhos no repositório.
Regras inegociáveis
1. Trabalhar apenas no marco/microetapa solicitado. Não avançar sem autorização. Preservar alterações existentes do usuário.
2. Auditar antes de editar. Reutilizar funções, executáveis, testes, scripts e formatos reais. Não criar um segundo solver nem refatorar o núcleo para atender à interface.
3. Não alterar métodos, parâmetros padrão, precisão, tolerâncias ou evidências oficiais sem justificativa e autorização. Mudanças de instrumentação devem ser opcionais, isoladas e testadas contra a execução original.
4. Proibido gerar campos, gráficos científicos, métricas, históricos, status de aprovação, progresso ou resultados fictícios. Sem dados: mostrar estado vazio/indisponível. Dados de testes sintéticos só em testes isolados, nunca no aplicativo distribuído.
5. Distinguir execução ao vivo, reprodução de execução concluída e evidência anterior. Exibir origem, configuração, linguagem e tempo físico/adimensional dos dados. Não chamar replay de execução ao vivo.
6. Python e Fortran devem usar os mesmos parâmetros, malha, condições iniciais, tempos de saída e critérios de comparação. Usar a tolerância documentada aplicável; não prometer equivalência de 100% nem extrapolar tolerâncias.
7. Medições com GUI, snapshots ou execução simultânea são diagnósticos de sessão, não benchmarks oficiais. Não substituir os registros de desempenho do TCC.
8. A interface não pode depender da internet, CDN ou fontes remotas. Não adicionar servidor web externo, banco de dados ou novas dependências sem necessidade comprovada.
9. Não declarar teste aprovado, executável funcional ou empacotamento concluído sem execução real. Registrar falhas e limitações.
Arquitetura acordada
React + TypeScript + Vite + Tailwind CSS + shadcn/ui + Lucide React + Plotly.js; pywebview como shell; Python como orquestrador; Fortran via subprocesso; persistência local; PyInstaller inicialmente em modo onedir. Confirmar as versões compatíveis no ambiente real e fixá-las no lockfile.
Economia de tokens e contexto
- Ler este arquivo e apenas as seções de DESIGN/APP_PLAN relevantes ao pedido atual.
- Inspecionar a árvore de arquivos e localizar interfaces com busca direcionada (rg ou equivalente). Evitar ler logs, CSVs, binários e notas extensas integralmente.
- Usar as imagens apenas ao criar ou revisar layout; não recarregá-las a cada tarefa. Implementar componentes compartilhados antes de duplicar estruturas.
- Não instalar todos os componentes shadcn: adicionar somente os utilizados. Evitar abstrações e bibliotecas redundantes.
- Editar os arquivos diretamente. Não imprimir código completo nem repetir o plano na resposta, salvo se solicitado. Resumir saídas de ferramentas e relatar apenas o necessário.
- Não reexecutar centenas de experimentos para uma mudança visual. Executar primeiro testes focados e regressão pertinente; regressão completa nos marcos de integração e release.
Fluxo de trabalho por tarefa
Identificar arquivos e contratos existentes → fazer menor alteração verificável → executar testes pertinentes → registrar resultado real → parar. Se uma dependência do núcleo não estiver confirmada, informar a lacuna e não inventar uma API.
Entrega curta
- Alterações: caminhos e função de cada alteração.
- Testes: comandos, resultado real ou motivo de não execução.
- Pendências/decisões: bloqueios e desvios do plano.
- Próximo passo: uma microetapa, sem implementá-la.