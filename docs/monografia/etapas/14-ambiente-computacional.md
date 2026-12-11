# Etapa 14 — Ambiente computacional e consolidação final

A etapa registra o ambiente das evidências, documenta a reprodução, verifica
a reprodutibilidade a partir dos dados gravados, audita as 14 etapas e repete
a compilação e a regressão completas. Os detalhes estão no
[registro da auditoria final](../../../experiments/consolidacao/registros/resultado-auditoria-final-etapa14.md)
e no [guia de reprodução](../../guia-de-reproducao.md).

## Microetapas

| Microetapa | Resultado | Evidência |
| --- | --- | --- |
| 14.1 — Ambiente | hardware, sistema, compiladores, bibliotecas, flags e pacotes consolidados | registro, 14.1; `logs/pacotes_venv_e_base.txt` |
| 14.2 — Reprodução | instalação, compilação, testes e módulos por etapa | `docs/guia-de-reproducao.md`; `README.md` |
| 14.3 — Reprodutibilidade | 22/22 consolidados das etapas 12–13 regenerados idênticos, sem simulação | `resultados/reprodutibilidade.csv` |
| 14.4 — Auditoria | inventário com SHA-256; situação das 14 etapas; lacunas documentais | `inventario_evidencias.csv`; registro, 14.4 |
| 14.5 — Regressão | Debug e Release do zero (0 avisos); CTest 14/14 nos dois perfis; Python 360/360 | `resultados/logs/` |
| 14.6 — Consolidação | objetivos específicos e limitações | registro, 14.6; seção 3.9 |

## Decisões

[DECISÃO DE IMPLEMENTAÇÃO] Decisões da etapa:

- nenhuma simulação ou benchmark refeito. A reprodutibilidade é verificada
  regenerando os consolidados a partir das execuções gravadas, com a gravação
  de execuções novas bloqueada;
- inventário com SHA-256, para conferir depois que as evidências não mudaram;
- as versões exatas dos pacotes ficam no guia. O `requirements.txt` não foi
  alterado;
- nenhum checkpoint criado a posteriori para as etapas 1–8; as lacunas ficam
  registradas;
- código-fonte, parâmetros e tolerâncias inalterados.

## Resultados principais

[RESULTADO EXPERIMENTAL] Compilação e testes:

- compilação do zero: 140/140 passos por perfil, sem avisos;
- CTest: 14/14 em Debug (3,71 s) e em Release (2,14 s);
- regressão Python: 360 testes, `OK`, nenhum ignorado (114,8 s).

[RESULTADO EXPERIMENTAL] Reprodutibilidade: 22 arquivos regenerados idênticos
byte a byte, e a auditoria da etapa 12 voltou a dar 224/224.

[INTERPRETAÇÃO] Objetivos específicos:

- a, b, c e e foram atendidos;
- d foi atendido quanto a erro e convergência. A estabilidade foi monitorada
  (CFL, divergência, conservação), mas o limite do solver não foi determinado.

## Limitações

[LIMITAÇÃO] Ver o registro, 14.6. Em resumo:

- ordem analítica só no Taylor–Green;
- KH sem regime assintótico;
- $\psi_0=0{,}1$ como hipótese;
- tolerância calibrada em $64^2$;
- sem GCI;
- limite de estabilidade não medido;
- desempenho em uma máquina;
- notas das etapas 7–8 ausentes.

## Checkpoint da etapa 14

**🟢 CHECKPOINT**
- **STATUS:** CONCLUÍDA (14.1–14.6). Fase experimental encerrada.
- **IMPLEMENTADO:**
  - `experiments/consolidacao/` (`verifica_reprodutibilidade.py`,
    `inventario.py`, registro e resultados);
  - `docs/guia-de-reproducao.md`;
  - atualização da seção 3.9 e do `README.md`.
- **VALIDADO:**
  - CTest 14/14 (Debug e Release);
  - Python 360/360;
  - 22/22 consolidados reproduzidos;
  - núcleo numérico inalterado.
- **EVIDÊNCIAS:**
  `experiments/consolidacao/registros/resultado-auditoria-final-etapa14.md`;
  `experiments/consolidacao/resultados/` (logs, reprodutibilidade, inventário).
- **METODOLOGIA:** seção 3.9; guia de reprodução.
- **DECISÕES:** reprodução sem simulação; inventário com hash; sem checkpoints
  retroativos.
- **PENDÊNCIAS** (fase de redação):
  - notas das etapas 7–8 e checkpoints das etapas 1–6;
  - redação integral da monografia.
- **PRÓXIMO PASSO:** redação da monografia (não iniciada).
