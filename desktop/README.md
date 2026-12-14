# NS-Sim — aplicativo desktop do TCC

Aplicativo Windows x64 offline para executar e visualizar os solvers Python e
Fortran das equações de Navier–Stokes 2D incompressíveis desenvolvidos no TCC,
comparar as duas implementações e consultar as validações já registradas. O
aplicativo é uma camada de apresentação: não contém um solver próprio.

## Requisitos da máquina

- Windows 10 ou 11, 64 bits (x64).
- Microsoft Edge WebView2 Runtime. Já vem instalado no Windows 11 e na maioria
  das instalações atualizadas do Windows 10. Para conferir, procure
  "Microsoft Edge WebView2 Runtime" em *Configurações → Aplicativos*. Se
  faltar, instale o **Evergreen Standalone Installer x64**, obtido
  previamente na página oficial da Microsoft ("Microsoft Edge WebView2"),
  que funciona sem rede.
- Não são necessários Python, Node, compilador Fortran nem acesso à internet;
  o pacote contém o interpretador, as bibliotecas, a interface compilada, os
  executáveis Fortran e as DLLs do runtime GNU Fortran.

## Execução

1. Descompacte `NS-Sim-release.zip` em uma pasta com permissão de escrita do
   usuário (por exemplo, `Documentos\NS-Sim`). Não execute de dentro do ZIP.
2. Execute `NS-Sim\NS-Sim.exe`.
3. Execuções, histórico e exportações de execuções ficam em
   `%LOCALAPPDATA%\NS-Sim\`.

O SmartScreen pode alertar sobre um executável não assinado; escolha
*Mais informações → Executar assim mesmo* somente se o pacote veio da fonte
esperada e o SHA-256 confere com o registrado em `SHA256.txt`.

## Modo de desenvolvimento

Use o PowerShell na raiz do repositório, na pasta que contém `desktop` e o
`requirements.txt` principal. Confira a pasta com este comando. O resultado
deve ser `True`.

```powershell
Test-Path -LiteralPath .\desktop\main.py
```

### Preparar o ambiente na primeira vez

Use Python 3 e Node.js 22.12 ou superior. Se já existe uma `.venv`, confira se
`.\.venv\Scripts\python.exe --version` exibe a versão. Se retornar
`No Python at ...`, renomeie a pasta `.venv` para `.venv-anterior` e crie
um novo ambiente. Se a versão aparecer, pule a criação.

```powershell
py -m venv .venv
```

Se `py` não localizar o Python, use `python -m venv .venv` caso
`python --version` funcione.

Instale as dependências do projeto. Copie o comando inteiro, incluindo o
caminho após `-r`.

```powershell
.\.venv\Scripts\python.exe -m pip install -r ".\requirements.txt"
```

Instale as dependências do aplicativo desktop.

```powershell
.\.venv\Scripts\python.exe -m pip install -r ".\desktop\requirements.txt"
```

Instale as dependências do frontend.

```powershell
npm.cmd --prefix ".\desktop\frontend" ci
```

Esses comandos funcionam com a `.venv` desativada e a política de execução
do PowerShell atual.

### Compilar os executáveis Fortran

Para simular ao vivo ou comparar com o Fortran em modo dev, gere
`run_component.exe` (Taylor–Green) e `run_case.exe` (casos físicos) em
`build/release`. Esses arquivos são gerados localmente após clonar o
repositório. Com `gfortran`, `cmake` e `ninja` no `PATH`, execute na raiz do
repositório:

```powershell
cmake -S src/fortran -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/release --target run_component run_case
```

Abra o aplicativo no mesmo terminal para que o solver encontre as DLLs do
GNU Fortran no `PATH`.

### Abrir a janela do NS-Sim

```powershell
.\.venv\Scripts\python.exe -B -X utf8 .\desktop\main.py --dev
```

O aplicativo inicia o Vite ou reutiliza o servidor deste checkout. Se outro
servidor estiver usando a porta `5173`, encerre-o e abra a janela novamente.
As alterações no frontend (`desktop/frontend/src/`) aparecem na janela ao
salvar, sem executar `npm run build`. Se alterar o código Python, feche a
janela e execute o comando `--dev` novamente. Este README é a documentação do
projeto e pode ser lido diretamente no VS Code.

### Ativar a `.venv` pelo Prompt de Comando (opcional)

No `cmd.exe`, use `py -m venv .venv` para criar o ambiente se ele ainda não
existir. Para ativá-lo, execute o script abaixo na raiz do repositório. Tanto
a criação quanto o `activate.bat` funcionam sem bypass.
[Documentação do Python](https://docs.python.org/3/library/venv.html#how-venvs-work)

```bat
call .venv\Scripts\activate.bat
```

Se preferir usar `Activate.ps1` e o PowerShell bloquear o script, este
comando no `cmd.exe` abre uma sessão do PowerShell com `Bypass` apenas para
essa sessão. A configuração termina ao fechar a sessão.
[Documentação do PowerShell](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies#set-a-different-policy-for-one-session)

```bat
powershell.exe -NoProfile -NoExit -ExecutionPolicy Bypass
```

No PowerShell aberto pelo comando acima, ative o ambiente.

```powershell
.\.venv\Scripts\Activate.ps1
```

## Estrutura da interface

A janela tem navegação à esquerda, conteúdo no centro e um painel contextual
recolhível à direita quando a tela oferece informações adicionais. A tela
**Início** abre por padrão. O React controla a navegação, as abas de simulação
e o **Modo apresentação**, que amplia a área dos gráficos em tela cheia e
mantém a execução em andamento. [AppLayout.tsx](frontend/src/components/AppLayout.tsx)
e [main.tsx](frontend/src/main.tsx).

| Tela ou aba | Função | Componente |
| --- | --- | --- |
| Início | Mostra o fluxograma do solver e os cartões de casos. **Carregar Caso** abre a aba de simulação correspondente. | [HomePage.tsx](frontend/src/pages/HomePage.tsx) |
| Simular → Fortran ao vivo | Configura e executa Taylor–Green. Mostra a prévia em `t = 0`, o progresso e o mapa de vorticidade em cada instante disponível. | [SimulationPage.tsx](frontend/src/pages/SimulationPage.tsx) |
| Simular → Python × Fortran | Compara os campos `u`, `v`, `p` e `ω` nos instantes comuns aos dois solvers. Exibe três mapas (Python, Fortran e a diferença), erro e tolerância. | [ComparisonPage.tsx](frontend/src/pages/ComparisonPage.tsx) |
| Validações anteriores | Consulta as fichas do TCC com parâmetros, critérios, métricas, figuras e artefatos registrados. | [ValidationsPage.tsx](frontend/src/pages/ValidationsPage.tsx) |
| Histórico | Reabre execuções locais. Em uma execução concluída, permite escolher o campo, navegar pelos snapshots ou usar **Reproduzir** até o último quadro. | [HistoryPage.tsx](frontend/src/pages/HistoryPage.tsx) |
| Sobre | Mostra o contexto acadêmico, as versões do ambiente e a disponibilidade dos componentes. | [AboutPage.tsx](frontend/src/pages/AboutPage.tsx) |

### Da janela ao gráfico

```text
Tela React → API do pywebview → backend Python → processos dos solvers
Mapa Plotly ← campos do snapshot ← backend Python ← arquivos da execução
```

- A janela usa pywebview e WebView2. Em `--dev`, carrega o frontend servido
  pelo Vite. Na distribuição, carrega os arquivos compilados em `frontend/dist`.
  [main.py](main.py)
- O contrato TypeScript define as chamadas de `window.pywebview.api`. A API
  Python delega as operações aos módulos de simulação, comparação, histórico
  e validações. [bridge.ts](frontend/src/services/bridge.ts) e [api.py](backend/api.py)
- Para Taylor–Green, `run_component.exe` avança a solução e publica os
  snapshots nos passos configurados. A tela agenda consultas ao progresso
  com intervalo de 300 ms e pede o último snapshot disponível ao acompanhar
  ao vivo. Na comparação dos casos físicos, `run_case.exe` disponibiliza os
  snapshots Fortran ao concluir. [simulation_manager.py](backend/simulation_manager.py)
  e [comparison_manager.py](backend/comparison_manager.py)
- Plotly desenha os mapas de campo. O navegador temporal permite selecionar
  passos nas duas abas de **Simular**. [VorticityPlot.tsx](frontend/src/components/VorticityPlot.tsx)
  e [TimeNavigator.tsx](frontend/src/components/TimeNavigator.tsx)

Os snapshots e metadados do **Histórico** ficam em
`%LOCALAPPDATA%\NS-Sim\runs`. As **Validações anteriores** consultam as
evidências oficiais dos experimentos pelo manifesto. [history_repository.py](backend/history_repository.py)
e [validation_manifest.json](validation_manifest.json).

## Autoverificação (opcional)

Na pasta `NS-Sim`, em um terminal `cmd`, execute cada verificação com
`start /wait` (o programa é de interface e, sem isso, o terminal não espera
o término) e confira o código de saída, que deve ser 0:

```bat
start /wait "" NS-Sim.exe --probe-fortran
echo %errorlevel%
```

| Argumento | O que verifica |
| --- | --- |
| `--probe-fortran` | `run_case` executa um passo do caso 1 (Kelvin–Helmholtz) em malha 16×16 |
| `--probe-compare-physical` | Python × Fortran no dipolo oficial (`caso3_001`): u, v, p e ω no instante final dentro da tolerância calibrada |
| `--probe-gui` | janela, interface e ponte local |
| `--probe-gui-presentation` | ensaio do modo apresentação; compara o campo final com execução sem interface |

Os probes gráficos abrem e fecham a janela sozinhos.

## Limites

- O pacote não inclui o WebView2 Runtime.
- Tempos medidos com a interface são diagnósticos da sessão, não os
  benchmarks oficiais do TCC (ver `experiments/desempenho/`).
- Componentes de terceiros e licenças: `LICENCAS-TERCEIROS.md`.
