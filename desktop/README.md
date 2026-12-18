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

## Limites

- O pacote não inclui o WebView2 Runtime.
- Tempos medidos com a interface são diagnósticos da sessão, não os
  benchmarks oficiais do TCC (ver `experiments/desempenho/`).
- Componentes de terceiros e licenças: `LICENCAS-TERCEIROS.md`.
