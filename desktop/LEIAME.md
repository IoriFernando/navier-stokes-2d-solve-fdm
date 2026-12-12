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
3. Execuções, histórico e exportações ficam em `%LOCALAPPDATA%\NS-Sim\`,
   separados da pasta do programa e das evidências oficiais.

O SmartScreen pode alertar sobre um executável não assinado; escolha
*Mais informações → Executar assim mesmo* somente se o pacote veio da fonte
esperada e o SHA-256 confere com o registrado em `SHA256.txt`.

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
