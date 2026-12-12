DESIGN.md — Padrão visual e comportamento
1. Direção visual
Aplicativo desktop científico, sóbrio, tema escuro, inspirado nas imagens em docs/ui-reference/. Priorizar legibilidade em projeção e fidelidade científica, não decoração. As imagens orientam composição e hierarquia, não valores, equações ou dados.
Referência	Tela
1-inicio.webp	Início
2-simular.webp	Simular
3-historico.webp	Histórico
4-sobre.webp	Sobre


Validações anteriores usa o mesmo layout e componentes, sem necessidade de nova imagem de referência.
2. Tokens visuais
Centralizar em CSS global/variáveis do tema shadcn; não repetir cores em cada tela.
Token	Valor
Background	#101620
Sidebar	#111A26
Cards	#1B2533
Superfície elevada	#263241
Bordas	#374151
Primária	#3478F6
Texto principal	#E5E7EB
Texto secundário	#9CA3AF
Sucesso	#4ADE80
Alerta	#FBBF24
Erro	#F87171


- Fonte: Inter local se disponível/licenciada; fallback Segoe UI, sans-serif. Monoespaçada para números técnicos quando útil.
- Títulos 20–24 px; texto 14 px; legendas 12 px. Espaçamento base 4 px, com 8/12/16/24 px. Raio 8 px. Bordas 1 px, sombras leves.
- Ícones Lucide 16–20 px. Evitar gradientes decorativos, animações ornamentais e excesso de badges.
- Botão primário azul; ação secundária com borda; ação destrutiva exige confirmação.
- Foco visível, controles com rótulos, status com texto além da cor.
3. Layout compartilhado
Sidebar esquerda (~200 px), área principal flexível, painel contextual direito (~300 px, recolhível). Cabeçalho com título, contexto e modo apresentação. Conteúdo com rolagem interna; gráficos sem deformação. Projetar para 1440×900 e verificar 1280×720; abaixo disso, recolher painéis conforme necessário.

Modo apresentação: expandir a área científica, ocultar painéis laterais, manter controles essenciais e permitir sair com Esc/botão visível. Não alterar parâmetros da execução ao alternar o modo.
4. Cinco telas
Início
Resumo curto do TCC, fluxograma do solver e atalhos para Taylor–Green, Kelvin–Helmholtz e dipolos. Imagens de casos somente de arquivos experimentais reais, identificadas como evidências anteriores. Se não existirem, usar estado vazio, não ilustração de resultado.

Fluxo didático: malha escalonada → convecção AB2 (partida Euler) e difusão CN/ADI → preditor → Poisson FFT2 para incremento phi → projeção → atualização da pressão. Vincular cada bloco à validação disponível. Não confundir ADI de Helmholtz com Poisson do solver principal.
Simular
Painel direito com caso, linguagem (Python, Fortran ou comparação), malha e parâmetros efetivamente aceitos pelo solver. Validar entradas; campos dependentes do caso aparecem conforme contrato real. Preview de t=0 calculado pela condição inicial real. Executar/cancelar; estado e progresso derivados do backend.

Área principal: gráfico único ou comparação lado a lado, seletor de campo, tempo atual, indicadores numéricos e reprodutor. Exibir vorticidade, u, v, magnitude e pressão somente se disponíveis/calculáveis com operadores corretos. Mostrar limites de comparação e diferenças em tempos equivalentes. Play/pause controla reprodução, não o cálculo, salvo se pausa computacional for realmente implementada.
Validações anteriores
Cinco categorias: núcleo numérico; validação analítica; casos físicos; verificação e convergência; desempenho e reprodutibilidade. Lista/pesquisa simples e ficha reutilizável renderizada a partir de manifesto JSON. Usar arquivos originais e indicar fonte, limitações e status verificável. Botão Reproduzir habilitado somente para casos suportados na tela Simular; demais apontam para o procedimento original. Exportar evidências sem modificá-las.
Histórico
Listar apenas execuções realizadas no aplicativo, ordenadas por data, com caso, linguagem, malha, Re quando aplicável, estado, tempo e métricas disponíveis. Abrir resultado, exportar e excluir com confirmação. Histórico vazio explícito. Identificar execução incompleta/cancelada; não mostrar como concluída.
Sobre
Autoria, orientação, UEMA, título, referências confirmadas, método, versões reais, licença se definida e integridade dos componentes. Status obtido de verificações reais; não usar selo estático de aprovação. Distinguir ambiente experimental original do ambiente atual do aplicativo.
5. Componentes compartilhados
AppLayout, Sidebar, PageHeader, StatusPanel, MetricCard, ScientificPlot, SimulationPlayer, ParameterForm, ValidationCard, DataTable, EmptyState. Começar apenas pelos componentes necessários ao marco atual.
6. Visualização científica
- Plotly local, atualização incremental do gráfico (evitar recriar toda a figura a cada snapshot). Eixos e proporção física do domínio corretos; verificar orientação x/y com caso conhecido.
- Escala divergente azul–branco–vermelho para campos com sinal (ex.: vorticidade); sequencial para magnitude. Comparação exige a mesma escala, limites, campo, tempo e unidade. Preferir limites fixos por replay/comparação quando disponíveis; se dinâmicos, usar limites comuns e informar.
- Respeitar a malha escalonada: para magnitude/combinação de u e v, alinhar variáveis por interpolação consistente e documentada. Não apresentar arrays deslocados como se estivessem na mesma posição.
- Para diferença de pressão, usar convenção de referência comum (ex.: média nula quando aplicável). Não ocultar diferenças por suavização ou normalização independente.
- Rótulos de tempo adimensional e unidades conforme a formulação. Mostrar precisão e tolerância quando relevantes. Nenhum valor hardcoded de speedup, divergência ou aprovação.
- Estado inicial: “Nenhuma simulação executada”. Campo ausente: “Não disponível”. Erro: motivo real e ação para recuperar.
7. Critério visual de conclusão
Comparar com as referências em 1440×900 e 1280×720; verificar alinhamento, contraste, navegação, redimensionamento e modo apresentação. Testar com dados reais disponíveis e também sem dados. Não aceitar interface bonita que esconda falhas ou invente resultados.