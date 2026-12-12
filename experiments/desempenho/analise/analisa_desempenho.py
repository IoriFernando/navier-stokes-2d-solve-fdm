"""Consolidação das medições de desempenho (microetapas 13.4-13.6).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.desempenho.analise.analisa_desempenho

Lê `medicoes_brutas.csv` (só as linhas de medição; os aquecimentos ficam
preservados no arquivo, mas não entram nas estatísticas) e `equivalencia.csv`.
Grava `estatisticas.csv` (por configuração e linguagem), `comparacao.csv`
(speedup e reduções), `escalabilidade.csv`, `desempenho.json` e
`tabelas_desempenho.md`. Todas as razões usam medianas.
"""

import csv
import json
from collections import defaultdict

from experiments.desempenho.comum import estatisticas as est, protocolo as pr
from experiments.desempenho.benchmarks.executa_benchmarks import BRUTAS, EQUIVALENCIA, AMBIENTE

METRICAS = ("tempo_total_s", "tempo_solver_s", "cpu_total_s", "pico_memoria_residente_bytes",
            "pico_memoria_privada_bytes")
MIB = 2.0 ** 20
ROTULOS = {"taylor_green": "Taylor–Green", "caso1": "Kelvin–Helmholtz (caso 1)",
           "caso3_01": "Dipolo (ψ₀ = 0,1)"}


def _ler(caminho):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def _gravar(caminho, linhas):
    colunas = list(dict.fromkeys(c for linha in linhas for c in linha))
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)


def agrupar(linhas):
    """Medições por (configuração, linguagem): {métrica: {repetição: valor}} e metadados."""
    grupos = defaultdict(lambda: dict(valores=defaultdict(dict)))
    for linha in linhas:
        if linha["tipo"] != "medicao":
            continue
        g = grupos[(linha["configuracao"], linha["linguagem"])]
        g.update(cenario=linha["cenario"], caso=linha["caso"], n=int(linha["n"]),
                 celulas=int(linha["celulas"]), passos=int(linha["passos"]))
        for m in METRICAS:
            if linha[m] != "":
                g["valores"][m][int(linha["repeticao"])] = float(linha[m])
    return grupos


def estatisticas(grupos):
    base = {ling: est.resumo(grupos[("base_base_n000", ling)]["valores"]["pico_memoria_residente_bytes"]
                             .values())["mediana"] for ling in pr.LINGUAGENS}
    saida = {}
    for (config, ling), g in sorted(grupos.items()):
        linha = dict(configuracao=config, cenario=g["cenario"], caso=g["caso"], n=g["n"],
                     celulas=g["celulas"], passos=g["passos"], linguagem=ling)
        for m, valores in g["valores"].items():
            for chave, valor in est.resumo(valores.values()).items():
                linha[f"{m}_{chave}"] = valor
        if g["caso"] != "base":
            solver = linha["tempo_solver_s_mediana"]
            linha.update(
                tempo_por_passo_s=solver / g["passos"],
                tempo_por_celula_passo_ns=1e9 * solver / (g["passos"] * g["celulas"]),
                vazao_mcups=g["celulas"] * g["passos"] / solver / 1e6,
                fracao_fora_do_solver=1.0 - solver / linha["tempo_total_s_mediana"],
                cpu_por_parede=linha["cpu_total_s_mediana"] / linha["tempo_total_s_mediana"],
                memoria_incremental_mib=(linha["pico_memoria_residente_bytes_mediana"] - base[ling]) / MIB)
        linha["pico_memoria_residente_mib"] = linha["pico_memoria_residente_bytes_mediana"] / MIB
        saida[(config, ling)] = linha
    return saida, base


def comparacao(grupos, stats):
    linhas = []
    configs = sorted({c for c, _ in stats})
    for config in configs:
        p, f = stats[(config, "python")], stats[(config, "fortran")]
        linha = dict(configuracao=config, cenario=p["cenario"], caso=p["caso"], n=p["n"],
                     celulas=p["celulas"], passos=p["passos"])
        metricas = ("tempo_total_s", "tempo_solver_s") if p["caso"] != "base" else ("tempo_total_s",)
        for m in metricas:
            linha[f"speedup_{m[:-2]}"] = est.razao(p[f"{m}_mediana"], f[f"{m}_mediana"])
            pares = est.razoes_pareadas(grupos[(config, "python")]["valores"][m],
                                        grupos[(config, "fortran")]["valores"][m])
            linha[f"speedup_{m[:-2]}_pares_min"] = pares["minimo"]
            linha[f"speedup_{m[:-2]}_pares_max"] = pares["maximo"]
            linha[f"reducao_{m[:-2]}_pct"] = est.reducao_percentual(p[f"{m}_mediana"], f[f"{m}_mediana"])
        linha["reducao_memoria_residente_pct"] = est.reducao_percentual(
            p["pico_memoria_residente_bytes_mediana"], f["pico_memoria_residente_bytes_mediana"])
        linha["razao_memoria_residente"] = est.razao(p["pico_memoria_residente_bytes_mediana"],
                                                     f["pico_memoria_residente_bytes_mediana"])
        if p["caso"] != "base":
            linha["razao_memoria_incremental"] = (p["memoria_incremental_mib"] / f["memoria_incremental_mib"]
                                                  if f["memoria_incremental_mib"] > 0 else None)
        linhas.append(linha)
    return linhas


def escalabilidade(stats, comp):
    linhas = []
    for cenario in pr.CENARIOS:
        for caso in pr.MALHAS:
            for ling in pr.LINGUAGENS:
                pontos = sorted((s for (c, l), s in stats.items()
                                 if l == ling and s["cenario"] == cenario and s["caso"] == caso),
                                key=lambda s: s["celulas"])
                celulas = [s["celulas"] for s in pontos]
                for grandeza in ("tempo_por_passo_s", "memoria_incremental_mib"):
                    valores = [s[grandeza] for s in pontos]
                    e = est.expoente_escala(celulas, valores)
                    linhas.append(dict(cenario=cenario, caso=caso, linguagem=ling, grandeza=grandeza,
                                       malhas=" ".join(str(s["n"]) for s in pontos),
                                       expoentes_locais=" ".join("-" if x is None else f"{x:.3f}"
                                                                 for x in e["locais"]),
                                       expoente_regressao=e["regressao"]["inclinacao"],
                                       r2=e["regressao"]["r2"]))
    return linhas


def equivalencia():
    linhas = _ler(EQUIVALENCIA)
    por_config = defaultdict(list)
    for linha in linhas:
        por_config[linha["configuracao"]].append(linha)
    resumo = {}
    for config, ls in por_config.items():
        resumo[config] = dict(
            dif_rel_max_python_fortran=max(float(l["dif_rel_max_python_fortran"]) for l in ls),
            campos=len(ls),
            bits_iguais_python_fortran=sum(l["bits_iguais_python_fortran"] == "True" for l in ls),
            etapa11=("não aplicável" if ls[0]["referencia_etapa11"] == "não aplicável" else
                     all(l["fortran_bits_iguais_etapa11"] == "True" and l["python_bits_iguais_etapa11"] == "True"
                         and l["registros_iguais_etapa11"] == "True" for l in ls)))
    return resumo


def _fmt(x, casas=3):
    if x is None:
        return "-"
    if abs(x) >= 1e4 or (abs(x) < 1e-2 and x != 0):
        return f"{x:.{casas}e}"
    return f"{x:.{casas}f}"


def tabelas_markdown(stats, comp, escala, equiv, base):
    linhas = ["# Tabelas de desempenho (etapa 13)", "",
              "Gerado por `experiments/desempenho/analise/analisa_desempenho.py` a partir de",
              "`medicoes_brutas.csv`. Medianas de 10 repetições; T em segundos.", ""]
    linhas += ["## Custo fixo do processo (caso base)", "",
               "| Linguagem | T total mediana (s) | CV | RSS pico (MiB) |", "|---|---|---|---|"]
    for ling in pr.LINGUAGENS:
        s = stats[("base_base_n000", ling)]
        linhas.append(f"| {ling} | {_fmt(s['tempo_total_s_mediana'])} | {_fmt(s['tempo_total_s_cv'])} | "
                      f"{_fmt(s['pico_memoria_residente_mib'], 1)} |")
    for cenario in pr.CENARIOS:
        linhas += ["", f"## Cenário {cenario}", "",
                   "| Caso | N | Passos | T_py total | T_f total | S total | T_py solver | T_f solver | "
                   "S solver (pares mín–máx) | CV py / f (solver) | RSS py / f (MiB) | Redução RSS | "
                   "Dif. rel. Py×F | = etapa 11 |",
                   "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for c in (c for c in comp if c["cenario"] == cenario):
            p, f = stats[(c["configuracao"], "python")], stats[(c["configuracao"], "fortran")]
            e = equiv.get(c["configuracao"], {})
            linhas.append(
                f"| {ROTULOS[c['caso']]} | {c['n']} | {c['passos']} | {_fmt(p['tempo_total_s_mediana'])} | "
                f"{_fmt(f['tempo_total_s_mediana'])} | {_fmt(c['speedup_tempo_total'], 2)} | "
                f"{_fmt(p['tempo_solver_s_mediana'])} | {_fmt(f['tempo_solver_s_mediana'])} | "
                f"{_fmt(c['speedup_tempo_solver'], 2)} ({_fmt(c['speedup_tempo_solver_pares_min'], 2)}–"
                f"{_fmt(c['speedup_tempo_solver_pares_max'], 2)}) | "
                f"{_fmt(p['tempo_solver_s_cv'])} / {_fmt(f['tempo_solver_s_cv'])} | "
                f"{_fmt(p['pico_memoria_residente_mib'], 1)} / {_fmt(f['pico_memoria_residente_mib'], 1)} | "
                f"{_fmt(c['reducao_memoria_residente_pct'], 1)} % | "
                f"{_fmt(e.get('dif_rel_max_python_fortran'), 1)} | {e.get('etapa11', '-')} |")
        linhas += ["", f"### Custo por passo e vazão ({cenario})", "",
                   "| Caso | N | Linguagem | T/passo (ms) | ns por célula·passo | Mcélulas·passo/s | "
                   "Fração fora do solver | CPU/parede | Memória incremental (MiB) |",
                   "|---|---|---|---|---|---|---|---|---|"]
        for (config, ling), s in sorted(stats.items(), key=lambda kv: (kv[1]["caso"], kv[1]["n"], kv[0][1])):
            if s["cenario"] != cenario:
                continue
            linhas.append(f"| {ROTULOS[s['caso']]} | {s['n']} | {ling} | {_fmt(1e3 * s['tempo_por_passo_s'])} | "
                          f"{_fmt(s['tempo_por_celula_passo_ns'], 1)} | {_fmt(s['vazao_mcups'], 2)} | "
                          f"{_fmt(s['fracao_fora_do_solver'])} | {_fmt(s['cpu_por_parede'])} | "
                          f"{_fmt(s['memoria_incremental_mib'], 2)} |")
    linhas += ["", "## Escalabilidade (expoente α em grandeza ∝ células^α)", "",
               "| Cenário | Caso | Linguagem | Grandeza | Malhas | α locais | α regressão | R² |",
               "|---|---|---|---|---|---|---|---|"]
    for e in escala:
        linhas.append(f"| {e['cenario']} | {ROTULOS[e['caso']]} | {e['linguagem']} | {e['grandeza']} | "
                      f"{e['malhas']} | {e['expoentes_locais']} | {_fmt(e['expoente_regressao'])} | "
                      f"{_fmt(e['r2'], 4)} |")
    return "\n".join(linhas) + "\n"


def main():
    grupos = agrupar(_ler(BRUTAS))
    incompletos = [k for k, g in grupos.items()
                   if any(len(v) != pr.REPETICOES for v in g["valores"].values())]
    if incompletos:
        raise AssertionError(f"Medições incompletas: {incompletos}")
    stats, base = estatisticas(grupos)
    comp = comparacao(grupos, stats)
    escala = escalabilidade(stats, comp)
    equiv = equivalencia()
    faltando = sorted({c["configuracao"] for c in comp if c["caso"] != "base"} - set(equiv))
    if faltando:
        raise AssertionError(f"Configurações sem verificação de equivalência: {faltando}")
    _gravar(pr.RESULTADOS / "estatisticas.csv", list(stats.values()))
    _gravar(pr.RESULTADOS / "comparacao.csv", comp)
    _gravar(pr.RESULTADOS / "escalabilidade.csv", escala)
    dados = dict(protocolo=dict(cenarios=pr.CENARIOS, passos_fixos=pr.PASSOS_FIXOS,
                                aquecimentos=pr.AQUECIMENTOS, repeticoes=pr.REPETICOES, malhas=pr.MALHAS,
                                ambiente_processos=pr.AMBIENTE),
                 ambiente=json.loads(AMBIENTE.read_text(encoding="utf-8")),
                 memoria_base_mediana_bytes=base, estatisticas=list(stats.values()), comparacao=comp,
                 escalabilidade=escala, equivalencia=equiv)
    (pr.RESULTADOS / "desempenho.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    (pr.RESULTADOS / "tabelas_desempenho.md").write_text(
        tabelas_markdown(stats, comp, escala, equiv, base), encoding="utf-8")
    print(f"{len(stats)} grupos, {len(comp)} comparações, {len(escala)} ajustes de escala.")


if __name__ == "__main__":
    main()
