# Implementação Numérica das Equações de Navier-Stokes

Implementação Numérica das Equações de Navier-Stokes em Fortran
Utilizando o Método das Diferenças Finitas.

## Objetivo

Desenvolver inicialmente uma implementação de referência em Python
para compreensão e validação dos métodos numéricos utilizados na
solução das equações de Navier-Stokes bidimensionais incompressíveis.

Após a validação da implementação Python, os algoritmos serão
migrados para Fortran e avaliados em termos de erro, convergência,
estabilidade e desempenho computacional.

## Estratégia de desenvolvimento

O projeto será desenvolvido progressivamente:

1. Algoritmo de Thomas;
2. Sistema tridiagonal periódico;
3. Operadores de diferenças finitas;
4. Equação do calor;
5. Método ADI / Helmholtz;
6. Equação de Poisson;
7. Método de projeção;
8. Navier-Stokes 2D;
9. Validação;
10. Implementação em Fortran;
11. Refinamento de malha;
12. Erro e convergência;
13. Análise de desempenho;
14. Ambiente computacional e consolidação.

## Estrutura

```text
src/python/      Implementação de referência em Python
src/fortran/     Implementação posterior em Fortran
tests/           Testes de corretude
scripts/         Execução dos experimentos
experiments/     Configurações e resultados experimentais
docs/            Registros metodológicos
figures/         Figuras produzidas pelos experimentos
monografia-latex/ Projeto LaTeX da monografia
```

## Estado atual

As 14 etapas do [roteiro](docs/roteiro-de-desenvolvimento.md) estão
concluídas, e a fase experimental foi encerrada em 2026-12-10:

- implementação de referência em Python (etapas 1–9);
- migração para Fortran (etapa 10);
- refinamento de malha (etapa 11);
- erro e convergência (etapa 12);
- desempenho (etapa 13);
- ambiente e auditoria final (etapa 14).

Na última verificação, CTest 14/14 nos perfis Debug e Release e 360/360
testes Python passaram. A situação de cada etapa está na
[nota da etapa 14](docs/monografia/etapas/14-ambiente-computacional.md), e os
comandos de reprodução no [guia de reprodução](docs/guia-de-reproducao.md).
A próxima fase é a redação da monografia.

## Requisitos

As versões específicas usadas para produzir as evidências estão abaixo. Os
comandos completos de instalação, compilação, testes e experimentos estão no
[guia de reprodução](docs/guia-de-reproducao.md).

| Componente | Versão |
| --- | --- |
| Python | 3.10.11 (CPython, MSVC, 64 bits) |
| NumPy | 2.2.6 |
| Matplotlib | 3.10.9 |
| GNU Fortran | 13.2.0 (MinGW-W64, Strawberry Perl) |
| CMake | 3.29.2 |
| Ninja | 1.12.0 |
| TeX Live | Distribuição completa (para compilar a monografia) |

### Python

Na raiz do repositório, em PowerShell, crie o ambiente virtual e instale as
dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para usar as mesmas versões das evidências:

```powershell
.\.venv\Scripts\python.exe -m pip install numpy==2.2.6 matplotlib==3.10.9
```

### Fortran

A compilação Fortran requer GNU Fortran, CMake e Ninja. Para detalhes sobre
flags, perfis de compilação (Debug e Release) e integração com fftpack, veja o
[guia de reprodução](docs/guia-de-reproducao.md#3-compilação-fortran).

### Monografia

Para compilar a monografia em PDF, entre em
[monografia-latex/](monografia-latex/LEIAME.md) e use uma distribuição TeX
completa, como o TeX Live no Windows.

## Executar a validação do Thomas

Na raiz do repositório, em PowerShell, use o Python da `.venv`:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas
```

O primeiro comando executa os testes automatizados dos casos especiais. O segundo
executa o caso numérico com solução conhecida, comparação com NumPy e resíduo.
Os critérios e resultados observados estão no [registro experimental](experiments/tomas/resultado-validacao.md)
e na [nota da etapa 1](docs/monografia/etapas/01-algoritmo-de-thomas.md).

Para o Thomas periódico, execute:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.tomas.valida_thomas_periodico
```

O caso periódico, suas quatro métricas e os testes específicos estão no
[registro experimental da etapa 2](experiments/tomas/resultado-validacao-periodico.md)
e na [nota da etapa 2](docs/monografia/etapas/02-thomas-periodico.md).

## Experimentos do calor

Na raiz do repositório, execute o módulo correspondente com o Python do
ambiente virtual. Por exemplo, `.\.venv\Scripts\python.exe -B -m experiments.calor.valida_calor_explicit`.

| Experimento | Módulo | Registro |
| --- | --- | --- |
| Validação de Euler explícito | `experiments.calor.valida_calor_explicit` | [Euler explícito](experiments/calor/resultado-calor-explicito.md) |
| Validação do ADI e do laço implícito | `experiments.calor.valida_calor_implicit` | [ADI/Helmholtz](experiments/calor/resultado-calor-implicito.md) |
| Refinamento de Euler e do ADI | `experiments.calor.refina_calor` | [Euler explícito](experiments/calor/resultado-calor-explicito.md) · [ADI/Helmholtz](experiments/calor/resultado-calor-implicito.md) |
| Comparação até o equilíbrio e varreduras em lote | `experiments.calor.compara_calor` | [Desempenho](experiments/calor/resultado-desempenho-calor.md) |

Para gerar os [isocontornos](figures/heat_contours.png) e a curva de
[convergência](figures/heat_convergence.png), execute:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.calor.visualiza_calor_explicit
```

## Validação de Poisson

Na raiz do repositório, execute a comparação e o refinamento espacial com
`.\.venv\Scripts\python.exe -B -m experiments.poisson.validation`.
Os critérios e resultados estão no
[registro experimental da etapa 6](experiments/poisson/resultado-validacao-poisson.md).

## Organização da monografia

O mapa da monografia, os registros de etapas e os modelos de notas ficam em
`docs/monografia/` e `docs/modelos/`. Para navegação visual, abra
[INICIO.md](INICIO.md). A configuração local do Obsidian (`.obsidian/`)
não é versionada.

## Fluxo de consulta da monografia para agentes de IA

Antes de qualquer tarefa de escrita, revisão ou alteração da monografia, leia
as diretrizes de escrita (`monografia-latex/DIRETRIZES_ESCRITA.md` — local no seu repositório).
Depois, abra apenas os arquivos ligados à seção ou à afirmação em análise. Para
compilar ou configurar o modelo, consulte o [manual LaTeX](monografia-latex/LEIAME.md).

| Arquivo | Finalidade | Frequência de leitura |
| --- | --- | --- |
| `DIRETRIZES_ESCRITA.md` | Padrões obrigatórios de escrita | Sempre, antes de escrever ou revisar |
| [CONTEXTO.md](monografia-latex/CONTEXTO.md) | Mapeamento e localização de arquivos | Somente quando necessário |
| Arquivos `.tex` | Conteúdo da monografia | Apenas as seções envolvidas |
| Documentação `.md` | Referência das implementações | Conforme a tarefa |
| Código-fonte | Verificação da implementação | Conforme a tarefa |
| Referências bibliográficas | Fundamentação científica | Conforme a tarefa |
