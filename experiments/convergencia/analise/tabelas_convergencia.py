"""Tabelas em Markdown geradas dos resultados da etapa 12 (microetapa 12.7).

As tabelas são escritas a partir dos mesmos dados dos CSVs, sem transcrição
manual, para uso no capítulo de Resultados.
"""

from pathlib import Path

from experiments.refinamento.comum import protocolo


def _f(valor, digitos=4):
    if valor is None:
        return "—"
    if isinstance(valor, str):
        return valor
    if valor == 0:
        return "0"
    return f"{valor:.{digitos}g}" if 1e-3 <= abs(valor) < 1e4 else f"{valor:.{digitos - 1}e}"


def _tabela(cabecalho, linhas):
    texto = ["| " + " | ".join(cabecalho) + " |", "| " + " | ".join("---" for _ in cabecalho) + " |"]
    texto += ["| " + " | ".join(_f(v) if not isinstance(v, str) else v for v in linha) + " |" for linha in linhas]
    return "\n".join(texto) + "\n"


def _busca(lista, **filtro):
    return [x for x in lista if all(x.get(k) == v for k, v in filtro.items())]


def gerar_tabelas(consolidado, espacial, temporal, casos, equivalencia, caminho):
    partes = ["# Tabelas da etapa 12 — erro e convergência\n",
              "Geradas por `experiments/convergencia/analise/analisa_convergencia.py`. "
              "Ordens com — indicam erro nulo, não finito ou dados insuficientes.\n"]
    a = consolidado["auditoria"]
    partes.append(f"\n## Auditoria\n\n{a['aprovadas']} de {a['total']} verificações aprovadas.\n")

    partes.append("\n## Taylor–Green: erros contra a solução analítica (série do protocolo, Python)\n\n")
    for campo in ("u", "omega", "p_bruta", "p_alinhada"):
        linhas = []
        for n in protocolo.MALHAS:
            e = _busca(espacial["erros"], serie="protocolo", linguagem="python", n=n, campo=campo)[0]
            linhas.append([str(n), e["dt"], e["l1"], e["l2"], e["linf"], e["l1_rel"], e["l2_rel"], e["linf_rel"]])
        partes.append(f"**{campo}**\n\n" + _tabela(["N", "δt", "L1", "L2", "L∞", "L1 rel.", "L2 rel.", "L∞ rel."],
                                                   linhas) + "\n")

    partes.append("\n## Taylor–Green: ordens espaciais (L2; Python)\n\n")
    linhas = []
    for serie in ("protocolo", "dt_1_320", "dt_1_640"):
        for campo in ("u", "v", "omega", "p_bruta", "p_alinhada"):
            locais = _busca(espacial["ordens"], serie=serie, linguagem="python", campo=campo, norma="l2")
            if not locais:
                continue
            regs = {r["intervalo"]: r for r in _busca(espacial["regressoes"], serie=serie, linguagem="python",
                                                         campo=campo, norma="l2")}
            linhas.append([serie, campo] + [o["ordem"] for o in locais]
                          + [regs["16-256"]["inclinacao"], regs["16-256"]["r2"], regs["64-256"]["inclinacao"],
                             regs["64-256"]["r2"]])
    partes.append(_tabela(["Série", "Campo", "16→32", "32→64", "64→128", "128→256", "Incl. 16–256", "R²",
                           "Incl. 64–256", "R²"], linhas))
    partes.append("\nNormas L1 e L∞ e Fortran: `tg_ordens_espaciais.csv` e `tg_regressoes_espaciais.csv`.\n")

    partes.append("\n## Taylor–Green: ordens temporais em 64² (L2)\n\n")
    linhas = []
    for metodo, linguagem in (("referencia_etapa9", "python"), ("referencia_etapa9", "fortran"),
                              ("autoconvergencia_64", "python"), ("autoconvergencia_64", "fortran")):
        for campo in ("u", "v", "omega", "p_bruta", "p_alinhada"):
            locais = _busca(temporal["ordens"], metodo=metodo, linguagem=linguagem, campo=campo, norma="l2")
            if not locais:
                continue
            reg = _busca(temporal["regressoes"], metodo=metodo, linguagem=linguagem, campo=campo, norma="l2")[0]
            ordens = ", ".join(_f(o["ordem"]) for o in locais)
            linhas.append([metodo, linguagem, campo, f"{locais[0]['passos_grosso']}–{locais[-1]['passos_fino']}",
                           ordens, reg["inclinacao"], reg["r2"]])
    partes.append(_tabela(["Método", "Linguagem", "Campo", "Passos", "Ordens locais", "Inclinação", "R²"], linhas))
    linhas = [[str(t["n"]), str(t["passos"]), t["campo"], t["ordem"]]
              for t in _busca(temporal["tres_niveis"], linguagem="python")]
    partes.append("\nTrês níveis por malha (δt, δt/2, δt/4; L2; Python):\n\n"
                  + _tabela(["N", "Passos base", "Campo", "Ordem"], linhas))

    partes.append("\n## Casos físicos: ordens aparentes (diferenças sucessivas, L2, instante final)\n\n")
    linhas = []
    for o in _busca(casos["ordens"], norma="l2"):
        linhas.append([o["caso"], o["linguagem"], o["campo"], o["malhas"], o["ordem_aparente"]])
    partes.append(_tabela(["Caso", "Linguagem", "Campo", "Malhas", "Ordem aparente"], linhas))
    linhas = [[o["caso"], o["linguagem"], o["grandeza"], o["malhas"], ", ".join(_f(v, 6) for v in o["valores"]),
               o["classificacao"], o["R"], o["ordem"]] for o in casos["ordens_escalares"]]
    partes.append("\nGrandezas escalares no instante final:\n\n"
                  + _tabela(["Caso", "Linguagem", "Grandeza", "Malhas", "Valores", "Classificação", "R", "Ordem"], linhas))

    partes.append("\n## Kelvin–Helmholtz: resolução e extremos do escalar\n\n")
    linhas = [[k["linguagem"], str(k["n"]), k["dy"], k["celulas_por_escala_da_camada"], k["reynolds_celula"],
               k["omega_max_t0"], k["chi_min_trajetoria"], k["chi_max_trajetoria"],
               "sim" if k["somente_fortran"] else "não"] for k in casos["kelvin_helmholtz"]]
    partes.append(_tabela(["Linguagem", "N", "Δy", "δ/Δy", "U0 Δy Re", "max|ω| (t=0)", "min χ", "max χ",
                           "Só Fortran"], linhas))
    partes.append(f"\nδ = 2Rj/Pj = {consolidado['casos']['kelvin_helmholtz'][0]['dy'] * consolidado['casos']['kelvin_helmholtz'][0]['celulas_por_escala_da_camada']:.4g}; "
                  f"pico de |ω| do campo contínuo antes da projeção: (1 + Ax) U0 Pj/(4Rj) = {consolidado['casos']['kelvin_helmholtz'][0]['omega_pico_continuo']:.4g}.\n")

    partes.append("\n## Python × Fortran\n\n")
    eq = consolidado["equivalencia"]
    linhas = [[str(e["n"]), e["dif_rel_campos_max"], e["erro_rel_l2_min"], e["razao"]] for e in eq["escala_tg"]]
    partes.append(_tabela(["N", "Dif. rel. máx. dos campos", "Menor erro rel. L2", "Razão"], linhas))
    partes.append(f"\nDiferença relativa máxima entre os erros de Taylor–Green: "
                  f"L1 {_f(eq['tg_erros_dif_max']['l1'])}, L2 {_f(eq['tg_erros_dif_max']['l2'])}, "
                  f"L∞ {_f(eq['tg_erros_dif_max']['linf'])}; maior diferença absoluta entre ordens: "
                  f"{_f(eq['tg_ordens_dif_max'])}; diferença relativa máxima entre as normas das diferenças "
                  f"dos casos: {_f(eq['casos_dif_l2_max'])}; campos de Taylor–Green bit a bit iguais: "
                  f"{eq['tg_campos_bits_iguais']} de {eq['tg_campos_total']}.\n\n")
    linhas = [[c["caso"], str(c["n"]), c["dif_rel_max"], c["limite"], "sim" if c["limite_extrapolado"] else "não",
               "sim" if c["equivalente"] else "não"] for c in eq["casos_etapa11"]]
    partes.append(_tabela(["Caso", "N", "Dif. rel. máx.", "L = 64NGε", "G extrapolado", "Equivalente"], linhas))
    Path(caminho).write_text("".join(partes), encoding="utf-8")
