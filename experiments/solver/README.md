# Experimentos do solver (etapas 8 e 9)

| Pasta | Conteúdo |
|---|---|
| `comum/` | Módulos compartilhados: `kelvin_helmholtz_common.py`, `passive_scalar_common.py` |
| `simulacao/` | Casos físicos: `simula_casos_completos.py` (seis ensaios com escalar) e os ensaios individuais dos casos 1–4 |
| `validacao/` | Validações e figuras de verificação: integração, Taylor–Green, Kelvin–Helmholtz, dipolo inicial e escalar passivo |
| `analise/` | Investigações do dipolo (caso 3) e `consolida_etapa09.py` (auditoria sem simular) |
| [`registros/`](registros/) | Relatórios `.md` e tabelas `.csv` de cada microetapa |
| [`resultados/`](resultados/README.md) | Dados e figuras da etapa 9, uma pasta por caso |
| [`figures/`](figures/) | Figuras da validação de integração (etapa 8) |

Execute os scripts a partir da raiz do repositório, com `python -m experiments.solver.<pasta>.<nome>`. Por exemplo:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.simulacao.simula_casos_completos
.\.venv\Scripts\python.exe -B -X utf8 -W error -m experiments.solver.analise.consolida_etapa09 [p283-200dpi.png]
```

O registro final está em [`registros/resultado-consolidacao.md`](registros/resultado-consolidacao.md).

O [plano de comparação externa para Taylor–Green](registros/plano-comparacao-taylor-green.md)
define o protocolo para confrontar o solver Fortran com os resultados de
Ferrari e Dumbser (2024). O [registro da comparação](registros/resultado-comparacao-taylor-green.md)
reúne os erros medidos, as ordens de convergência e a figura.
