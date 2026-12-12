# Regras de desenvolvimento — Navier–Stokes Simulator

## Objetivo

Desenvolver uma aplicação desktop científica offline para Windows x64, reutilizando os solvers Python e Fortran e as evidências experimentais existentes.

## Regras obrigatórias

- Trabalhar exclusivamente na microetapa solicitada.
- Reutilizar componentes, funções e testes existentes.
- Não reimplementar os métodos numéricos validados.
- Não modificar o solver sem necessidade comprovada.
- Não gerar dados fictícios, métricas simuladas, gráficos artificiais ou resultados aleatórios.
- Quando não houver dados disponíveis, apresentar um estado vazio.
- Utilizar os arquivos experimentais originais como fonte de evidências.
- Preservar a precisão numérica e a equivalência Python × Fortran.
- Executar simulações em processos separados da interface.
- Utilizar snapshots reais para visualização temporal.
- Separar medições científicas de desempenho das medições da aplicação gráfica.

## Interface

- Seguir as imagens em `desktop/ui-reference/`.
- Seguir o padrão visual definido em `docs/DESIGN.md`.
- Utilizar componentes compartilhados.
- Manter consistência visual entre as cinco telas.
- Não adicionar dependências desnecessárias.
- Todos os recursos necessários devem estar disponíveis offline.

## Economia de contexto

- Consultar somente os arquivos relevantes para a tarefa atual.
- Não carregar integralmente os registros experimentais.
- Não repetir explicações anteriores.
- Não reproduzir arquivos completos na resposta quando puder editá-los diretamente.
- Não realizar refatorações fora do escopo.
- Não avançar automaticamente para a próxima etapa.

## Entrega

Ao concluir cada tarefa, informar apenas:

1. Arquivos criados ou alterados.
2. Funcionalidade implementada.
3. Testes executados e resultados.
4. Pendências encontradas.

Aguardar autorização antes de avançar.