"""Figuras de erro e convergência da etapa 12 (microetapa 12.7).

Só desenha dados já calculados. As linhas de referência de primeira e segunda
ordem passam pelo ponto mais fino da primeira série desenhada, apenas como
guia de inclinação. Divergência e conservação por resolução já estão em
`experiments/refinamento/resultados/figuras/conservacao_vs_resolucao.png` e
não são redesenhadas.
"""

from pathlib import Path

import numpy as np

from experiments.refinamento.comum import protocolo

CORES = dict(u="tab:blue", v="tab:orange", omega="tab:green", p_bruta="tab:red", p_alinhada="tab:purple",
             p="tab:red", chi="tab:brown")
ESTILO = dict(python=dict(ls="-", marker="o", mfc="none"), fortran=dict(ls="none", marker="x", ms=7))


def _plt():
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    return plt


def _salvar(fig, caminho):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150)
    _plt().close(fig)


def _guias(ax, x, y):
    """Retas de inclinação 1 e 2 ancoradas em (min x, y no menor x)."""
    x = np.array([min(x), max(x)])
    for ordem, estilo in ((1, ":"), (2, "--")):
        ax.loglog(x, y * (x / x[0])**ordem, ls=estilo, color="0.45", lw=1, label=f"ordem {ordem} (guia)")


def _por(lista, **filtro):
    return [x for x in lista if all(x.get(k) == v for k, v in filtro.items())]


def figura_tg_espacial(espacial, saida):
    plt = _plt()
    fig, eixos = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
    for ax, norma, rotulo in zip(eixos, ("l2", "linf"), ("L2 = (ΔxΔy Σe²)^½", "L∞ = max|e|")):
        for campo in ("u", "omega", "p_bruta", "p_alinhada"):
            for linguagem in ("python", "fortran"):
                serie = _por(espacial["erros"], serie="protocolo", linguagem=linguagem, campo=campo)
                ax.loglog([e["h"] for e in serie], [e[norma] for e in serie], color=CORES[campo],
                          label=f"{campo} ({linguagem})", **ESTILO[linguagem])
        ref = _por(espacial["erros"], serie="protocolo", linguagem="python", campo="u")
        _guias(ax, [e["h"] for e in ref], ref[-1][norma])
        ax.set(xlabel="h = 2π/N (N = 16, …, 256)", ylabel=f"erro {rotulo} em t = 1",
               title=f"Taylor–Green, Re = 10: erro {norma.upper()} contra a solução analítica")
        ax.grid(alpha=0.3, which="both")
    eixos[0].legend(fontsize=7, ncol=2)
    fig.text(0.01, 0.005, "v coincide com u. δt = 1/160 até 128² e 1/320 em 256²; pressão alinhada = 2p(δt/2) − p(δt).",
             fontsize=7)
    _salvar(fig, saida / "tg_convergencia_espacial.png")


def figura_tg_ordens(espacial, saida):
    plt = _plt()
    campos = ("u", "omega", "p_bruta", "p_alinhada")
    fig, eixos = plt.subplots(1, len(campos), figsize=(15, 3.8), layout="constrained", sharey=True)
    for ax, campo in zip(eixos, campos):
        for serie, marcador in (("protocolo", "o"), ("dt_1_320", "s"), ("dt_1_640", "^")):
            ordens = _por(espacial["ordens"], serie=serie, linguagem="python", campo=campo, norma="l2")
            if ordens:
                ax.plot([o["n_fina"] for o in ordens], [np.nan if o["ordem"] is None else o["ordem"] for o in ordens],
                        marker=marcador, label=serie)
        ax.axhline(2, color="0.5", ls="--", lw=1)
        ax.axhline(1, color="0.5", ls=":", lw=1)
        ax.set_xscale("log", base=2)
        ax.set_xticks(protocolo.MALHAS[1:], [str(n) for n in protocolo.MALHAS[1:]])
        ax.set(xlabel="N da malha fina da transição", title=campo)
        ax.grid(alpha=0.3)
    eixos[0].set_ylabel("ordem local log2(E_h/E_h/2), L2")
    eixos[0].legend(fontsize=7)
    _salvar(fig, saida / "tg_ordens_locais.png")


def figura_tg_temporal(temporal, saida):
    plt = _plt()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
    for campo, chave in (("u", "u"), ("p_bruta", "p")):
        for linguagem in ("python", "fortran"):
            linhas = _por(temporal["referencia_etapa9"], linguagem=linguagem)
            ax1.loglog([1 / l["passos"] for l in linhas], [l[chave] for l in linhas], color=CORES[campo],
                       label=f"{campo} ({linguagem})", **ESTILO[linguagem])
    linhas = _por(temporal["referencia_etapa9"], linguagem="python")
    _guias(ax1, [1 / l["passos"] for l in linhas], linhas[-1]["p"])
    ax1.set(xlabel="δt (64², t = 1)", ylabel="erro L2 contra referência de 5120/10240 passos",
            title="Etapas 9 e 10.13: erro temporal")
    for campo in ("u", "omega", "p_bruta", "p_alinhada"):
        for linguagem in ("python", "fortran"):
            linhas = _por(temporal["autoconvergencia_64"], linguagem=linguagem, campo=campo)
            ax2.loglog([l["dt"] for l in linhas], [l["l2"] for l in linhas], color=CORES[campo],
                       label=f"{campo} ({linguagem})", **ESTILO[linguagem])
    linhas = _por(temporal["autoconvergencia_64"], linguagem="python", campo="p_bruta")
    _guias(ax2, [l["dt"] for l in linhas], linhas[-1]["l2"])
    ax2.set(xlabel="δt (64², t = 1)", ylabel="L2 de q(δt) − q(δt/2)", title="Autoconvergência temporal")
    for ax in (ax1, ax2):
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=7, ncol=2)
    _salvar(fig, saida / "tg_convergencia_temporal.png")


def figura_casos(casos, saida):
    plt = _plt()
    rotulos = sorted({d["caso"] for d in casos["diferencas"]})
    fig, eixos = plt.subplots(1, len(rotulos), figsize=(6 * len(rotulos), 4.8), layout="constrained", squeeze=False)
    for ax, label in zip(eixos[0], rotulos):
        final = max(d["passo"] for d in casos["diferencas"] if d["caso"] == label)
        campos = sorted({d["campo"] for d in casos["diferencas"] if d["caso"] == label})
        for campo in campos:
            for linguagem in ("python", "fortran"):
                linhas = sorted(_por(casos["diferencas"], caso=label, linguagem=linguagem, tipo="sucessiva",
                                     campo=campo, passo=final), key=lambda d: d["n"])
                if linhas:
                    ax.loglog([d["h"] for d in linhas], [d["l2_rel"] for d in linhas], color=CORES[campo],
                              label=f"{campo} ({linguagem})", **ESTILO[linguagem])
        ref = sorted(_por(casos["diferencas"], caso=label, linguagem="fortran", tipo="sucessiva", campo="u",
                          passo=final), key=lambda d: d["n"])
        _guias(ax, [d["h"] for d in ref], ref[-1]["l2_rel"])
        ax.set(xlabel="Δy = Ly/N da malha grossa do par", ylabel="L2 relativa de q_N − R q_2N (t final)",
               title=f"{label}: diferenças entre malhas sucessivas")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=7, ncol=2)
    _salvar(fig, saida / "casos_diferencas_sucessivas.png")


def figura_contribuicao_temporal(contribuicao, saida):
    plt = _plt()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2), layout="constrained")
    for campo in ("u", "omega", "p_bruta", "p_alinhada"):
        linhas = [f for f in contribuicao["taylor_green"] if f["linguagem"] == "fortran"]
        ax1.semilogy([f["n"] for f in linhas], [f[campo] for f in linhas], marker="o", color=CORES[campo], label=campo)
    ax1.axhline(0.01, color="0.4", ls="--", lw=1, label="1 % (critério da etapa 9)")
    ax1.set_xscale("log", base=2)
    ax1.set_xticks(protocolo.MALHAS, [str(n) for n in protocolo.MALHAS])
    ax1.set(xlabel="N", ylabel="‖q(δt) − q(δt/2)‖ / erro espacial", title="Taylor–Green (Fortran Release)")
    rotulos, valores, cores = [], [], []
    for v in contribuicao["casos"]:
        rotulos.append(f"{v['caso']}\n{v['campo']}")
        valores.append(v["fracao"])
        cores.append(CORES[v["campo"]])
    ax2.bar(range(len(valores)), valores, color=cores)
    ax2.set_yscale("log")
    ax2.set_xticks(range(len(valores)), rotulos, fontsize=7)
    ax2.set(ylabel="‖q(δt) − q(δt/2)‖ / ‖q_{N/2} − R q_N‖", title="Casos físicos, malha mais fina (Fortran)")
    for ax in (ax1, ax2):
        ax.grid(alpha=0.3, which="both")
    ax1.legend(fontsize=7)
    _salvar(fig, saida / "contribuicao_temporal.png")


def figura_python_fortran(equivalencia, casos, saida):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(7.5, 4.8), layout="constrained")
    escala = equivalencia["escala_tg"]
    ax.semilogy([e["n"] for e in escala], [e["dif_rel_campos_max"] for e in escala], "k-o",
                label="TG: max |F − P|/max |P| (campos)")
    ax.semilogy([e["n"] for e in escala], [e["erro_rel_l2_min"] for e in escala], "b-s",
                label="TG: menor erro relativo L2 (discretização)")
    for c, marcador in (("caso1", "^"), ("caso3_01", "v")):
        linhas = [x for x in equivalencia["casos_etapa11"] if x["caso"] == c]
        ax.semilogy([x["n"] for x in linhas], [x["dif_rel_max"] for x in linhas], ls="-", marker=marcador,
                    color="0.3", label=f"{c}: diferença entre linguagens")
        dif = sorted(_por(casos["diferencas"], caso=c, linguagem="fortran", tipo="sucessiva", campo="u"),
                     key=lambda d: (d["n"], d["passo"]))
        final = max(d["passo"] for d in dif)
        dif = [d for d in dif if d["passo"] == final]
        ax.semilogy([d["n"] for d in dif], [d["l2_rel"] for d in dif], ls="--", marker=marcador, color="tab:green",
                    label=f"{c}: diferença entre malhas (u, L2 rel.)")
    ax.set_xscale("log", base=2)
    ax.set_xticks(protocolo.MALHAS, [str(n) for n in protocolo.MALHAS])
    ax.set(xlabel="N", ylabel="diferença relativa", title="Diferença entre linguagens × erro de discretização")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=7)
    _salvar(fig, saida / "python_fortran_escala.png")


def figura_kh(casos, saida):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(7.5, 4.2), layout="constrained")
    for s in casos["series_kh"]:
        ax.plot(s["tempo"], s["chi_min"], label=f"{s['n']}²")
    ax.axhline(0, color="0.4", lw=1)
    ax.set(xlabel="t", ylabel="min χ na malha", title="Kelvin–Helmholtz (caso 1, Fortran Release): mínimo de χ")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    _salvar(fig, saida / "kh_minimo_escalar.png")


def gerar_figuras(espacial, temporal, casos, equivalencia, contribuicao, saida):
    saida = Path(saida)
    figura_tg_espacial(espacial, saida)
    figura_tg_ordens(espacial, saida)
    figura_tg_temporal(temporal, saida)
    figura_casos(casos, saida)
    figura_contribuicao_temporal(contribuicao, saida)
    figura_python_fortran(equivalencia, casos, saida)
    figura_kh(casos, saida)
