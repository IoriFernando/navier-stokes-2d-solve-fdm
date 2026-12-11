"""Figuras de desempenho da etapa 13 (microetapa 13.8).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.desempenho.analise.visualiza_desempenho

Só desenha dados já consolidados por `analisa_desempenho` (desempenho.json),
pelas medições brutas e por `perfila` (perfil/gargalos.csv). Pontos são
medianas; barras verticais vão do mínimo ao máximo das 10 repetições.
"""

import csv
import json
from collections import defaultdict

import numpy as np

from experiments.desempenho.analise.analisa_desempenho import ROTULOS
from experiments.desempenho.comum import protocolo as pr

FIGURAS = pr.RESULTADOS / "figuras"
CORES = dict(python="tab:blue", fortran="tab:orange")
ESTILO = dict(python=dict(ls="-", marker="o", mfc="none"), fortran=dict(ls="--", marker="s", mfc="none"))
CASOS = tuple(pr.MALHAS)


def _plt():
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    return plt


def _salvar(fig, nome):
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURAS / nome, dpi=150)
    _plt().close(fig)


def _serie(stats, cenario, caso, linguagem):
    return sorted((s for s in stats if s["cenario"] == cenario and s["caso"] == caso
                   and s["linguagem"] == linguagem), key=lambda s: s["celulas"])


def _barras(s, chave, escala=1.0):
    y = np.array([x[f"{chave}_mediana"] for x in s]) * escala
    baixo = y - np.array([x[f"{chave}_minimo"] for x in s]) * escala
    alto = np.array([x[f"{chave}_maximo"] for x in s]) * escala - y
    return y, np.vstack([baixo, alto])


def _eixo_malhas(ax, s):
    ax.set_xticks([x["celulas"] for x in s], [f"{x['n']}²" for x in s])
    ax.minorticks_off()


def figura_tempo_por_passo(stats):
    plt = _plt()
    fig, eixos = plt.subplots(1, 3, figsize=(15, 4.6), layout="constrained")
    for ax, caso in zip(eixos, CASOS):
        for ling in pr.LINGUAGENS:
            s = _serie(stats, "passos_fixos", caso, ling)
            x = [v["celulas"] for v in s]
            y, erro = _barras(s, "tempo_solver_s", 1e3 / pr.PASSOS_FIXOS)
            ax.errorbar(x, y, yerr=erro, color=CORES[ling], label=ling, capsize=3, **ESTILO[ling])
        ax.set(xscale="log", yscale="log", xlabel="malha (células)", ylabel="tempo do solver por passo (ms)",
               title=ROTULOS[caso])
        _eixo_malhas(ax, s)
        x = np.array([s[0]["celulas"], s[-1]["celulas"]], dtype=float)
        ax.plot(x, y[0] * x / x[0], ":", color="0.45", lw=1, label="∝ células (guia)")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=8)
    fig.suptitle(f"Cenário de passos fixos ({pr.PASSOS_FIXOS} passos): tempo do solver por passo")
    _salvar(fig, "tempo_por_passo.png")


def figura_tempo_fisico(stats):
    plt = _plt()
    fig, eixos = plt.subplots(1, 3, figsize=(15, 4.6), layout="constrained")
    for ax, caso in zip(eixos, CASOS):
        for ling in pr.LINGUAGENS:
            s = _serie(stats, "tempo_fisico", caso, ling)
            x = [v["celulas"] for v in s]
            for chave, rotulo, alfa in (("tempo_total_s", "total", 1.0), ("tempo_solver_s", "solver", 0.55)):
                y, erro = _barras(s, chave)
                estilo = dict(ESTILO[ling], marker="o" if chave == "tempo_total_s" else "^")
                ax.errorbar(x, y, yerr=erro, color=CORES[ling], alpha=alfa, capsize=3,
                            label=f"{ling}: {rotulo}", **estilo)
        ax.set(xscale="log", yscale="log", xlabel="malha (células)", ylabel="tempo de parede (s)",
               title=f"{ROTULOS[caso]} — {s[0]['passos']} passos" if len({v['passos'] for v in s}) == 1
               else f"{ROTULOS[caso]} — t = 1")
        _eixo_malhas(ax, s)
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=7)
    fig.suptitle("Cenário de tempo físico: tempo total do processo e tempo do solver")
    _salvar(fig, "tempo_fisico.png")


def figura_speedup(stats, comparacao):
    plt = _plt()
    fig, eixos = plt.subplots(1, 3, figsize=(15, 4.6), layout="constrained", sharey=True)
    for ax, caso in zip(eixos, CASOS):
        for cenario, cor in (("passos_fixos", "tab:green"), ("tempo_fisico", "tab:purple")):
            c = sorted((x for x in comparacao if x["caso"] == caso and x["cenario"] == cenario),
                       key=lambda x: x["celulas"])
            x = np.array([v["celulas"] for v in c], dtype=float)
            for chave, marcador, ls in (("tempo_solver", "o", "-"), ("tempo_total", "s", ":")):
                y = np.array([v[f"speedup_{chave}"] for v in c])
                erro = np.vstack([y - [v[f"speedup_{chave}_pares_min"] for v in c],
                                  np.array([v[f"speedup_{chave}_pares_max"] for v in c]) - y])
                ax.errorbar(x * (1.04 if cenario == "tempo_fisico" else 1), y, yerr=erro, color=cor,
                            marker=marcador, ls=ls, mfc="none", capsize=3,
                            label=f"{cenario}: {chave.replace('tempo_', '')}")
        ax.axhline(1.0, color="0.3", lw=1)
        ax.set(xscale="log", yscale="log", xlabel="malha (células)", title=ROTULOS[caso],
               ylabel="speedup = T_python / T_fortran", ylim=(0.8, 60))
        _eixo_malhas(ax, _serie(stats, "passos_fixos", caso, "python"))
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=7)
    fig.suptitle("Speedup (razão das medianas; barras: mínimo e máximo das razões por par de repetições)")
    _salvar(fig, "speedup.png")


def figura_memoria(stats, base):
    plt = _plt()
    fig, eixos = plt.subplots(1, 3, figsize=(15, 4.6), layout="constrained", sharey=True)
    for ax, caso in zip(eixos, CASOS):
        for ling in pr.LINGUAGENS:
            for cenario, marcador in (("passos_fixos", "o"), ("tempo_fisico", "^")):
                s = _serie(stats, cenario, caso, ling)
                y, erro = _barras(s, "pico_memoria_residente_bytes", 2.0 ** -20)
                ax.errorbar([v["celulas"] for v in s], y, yerr=erro, color=CORES[ling], capsize=3,
                            label=f"{ling}: {cenario}", **dict(ESTILO[ling], marker=marcador))
            ax.axhline(base[ling] / 2 ** 20, color=CORES[ling], lw=0.8, ls=":",
                       label=f"{ling}: processo sem simulação")
        ax.set(xscale="log", yscale="log", xlabel="malha (células)", ylabel="pico de memória residente (MiB)",
               title=ROTULOS[caso])
        _eixo_malhas(ax, s)
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=7)
    fig.suptitle("Pico de memória residente (PeakWorkingSetSize), medido externamente")
    _salvar(fig, "memoria.png")


def figura_escalabilidade(stats):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    marcadores = dict(taylor_green="o", caso1="s", caso3_01="^")
    for caso in CASOS:
        for ling in pr.LINGUAGENS:
            s = _serie(stats, "passos_fixos", caso, ling)
            ax.plot([v["celulas"] for v in s], [v["tempo_por_celula_passo_ns"] for v in s], color=CORES[ling],
                    marker=marcadores[caso], ls=ESTILO[ling]["ls"], mfc="none", label=f"{ROTULOS[caso]}: {ling}")
    ax.set(xscale="log", yscale="log", xlabel="malha (células)", ylabel="tempo por célula e passo (ns)",
           title="Escalabilidade: custo por célula e passo (constante = custo linear nas células)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=7, ncol=2)
    _salvar(fig, "escalabilidade.png")


def figura_variabilidade():
    plt = _plt()
    with (pr.RESULTADOS / "medicoes_brutas.csv").open(encoding="utf-8", newline="") as arquivo:
        linhas = [l for l in csv.DictReader(arquivo) if l["tipo"] == "medicao" and l["caso"] != "base"]
    grupos = defaultdict(list)
    for l in linhas:
        grupos[(l["cenario"], l["caso"], int(l["n"]), l["linguagem"])].append(float(l["tempo_solver_s"]))
    fig, eixos = plt.subplots(2, 1, figsize=(14, 7.5), layout="constrained", sharey=True)
    for ax, cenario in zip(eixos, pr.CENARIOS):
        chaves = sorted((k for k in grupos if k[0] == cenario),
                        key=lambda k: (CASOS.index(k[1]), k[2], pr.LINGUAGENS.index(k[3])))
        dados = [np.array(grupos[k]) / np.median(grupos[k]) for k in chaves]
        caixa = ax.boxplot(dados, patch_artist=True, widths=0.6)
        for patch, k in zip(caixa["boxes"], chaves):
            patch.set_facecolor(CORES[k[3]])
            patch.set_alpha(0.45)
        ax.set_xticks(range(1, len(chaves) + 1),
                      [f"{ {'taylor_green': 'TG', 'caso1': 'KH', 'caso3_01': 'Dip'}[k[1]]} {k[2]}\n{k[3][0].upper()}"
                       for k in chaves], fontsize=7)
        ax.axhline(1.0, color="0.3", lw=0.8)
        ax.set(ylabel="T_solver / mediana", title=f"Variabilidade das 10 repetições — {cenario} "
               "(P = Python, F = Fortran)")
        ax.grid(alpha=0.3, axis="y")
    _salvar(fig, "variabilidade.png")


def figura_gargalos():
    caminho = pr.RESULTADOS / "perfil" / "gargalos.csv"
    if not caminho.exists():
        return
    plt = _plt()
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        linhas = [l for l in csv.DictReader(arquivo) if l["tipo"] == "exclusivo"]
    chaves = list(dict.fromkeys((l["configuracao"], l["linguagem"]) for l in linhas))
    categorias = list(dict.fromkeys(l["item"] for l in sorted(linhas, key=lambda l: -float(l["fracao"]))))
    paleta = plt.get_cmap("tab20")
    fig, ax = plt.subplots(figsize=(13, 0.5 * len(chaves) + 2.5), layout="constrained")
    esquerda = np.zeros(len(chaves))
    for i, categoria in enumerate(categorias):
        largura = np.array([sum(float(l["fracao"]) for l in linhas if (l["configuracao"], l["linguagem"]) == k
                                and l["item"] == categoria) for k in chaves])
        ax.barh(range(len(chaves)), 100 * largura, left=100 * esquerda, color=paleta(i % 20), label=categoria)
        esquerda += largura
    ax.set_yticks(range(len(chaves)), [f"{c.replace('passos_fixos_', '')} — {l}" for c, l in chaves], fontsize=8)
    ax.invert_yaxis()
    ax.set(xlabel="% do tempo perfilado (exclusivo)", xlim=(0, 100),
           title="Distribuição do tempo por componente (cProfile no Python; gprof no Fortran)")
    ax.legend(fontsize=7, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    _salvar(fig, "gargalos.png")


def main():
    dados = json.loads((pr.RESULTADOS / "desempenho.json").read_text(encoding="utf-8"))
    stats = [s for s in dados["estatisticas"] if s["caso"] != "base"]
    comparacao = [c for c in dados["comparacao"] if c["caso"] != "base"]
    figura_tempo_por_passo(stats)
    figura_tempo_fisico(stats)
    figura_speedup(stats, comparacao)
    figura_memoria(stats, dados["memoria_base_mediana_bytes"])
    figura_escalabilidade(stats)
    figura_variabilidade()
    figura_gargalos()
    print(f"Figuras em {FIGURAS}")


if __name__ == "__main__":
    main()
