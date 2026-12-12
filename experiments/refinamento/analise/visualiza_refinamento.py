"""Figuras preliminares do refinamento de malha (microetapa 11.6).

Só desenha resultados já calculados por `analisa_refinamento`. Nas comparações
visuais entre malhas, cada coluna (instante) usa a mesma escala de cores em
todas as malhas: limites simétricos para omega e extremos comuns para chi.
"""

from pathlib import Path

import numpy as np

from experiments.refinamento.comum import protocolo

CORES = dict(u="tab:blue", v="tab:orange", omega="tab:green", p_bruta="tab:red", p_alinhada="tab:purple",
             p="tab:red", chi="tab:brown")


def _plt():
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    return plt


def _salvar(fig, caminho):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150)
    _plt().close(fig)


def _guia(ax, h, e0, rotulo="inclinação 2 (guia)"):
    h = np.array([min(h), max(h)])
    ax.loglog(h, e0 * (h / h[-1])**2, ls="--", color="0.5", lw=1, label=rotulo)


def figura_tg_erros(analise_tg, saida):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(7, 4.8), layout="constrained")
    for campo, cor in ((c, CORES[c]) for c in ("u", "v", "omega", "p_bruta", "p_alinhada")):
        for linguagem, estilo in (("python", dict(ls="-", marker="o", mfc="none")),
                                  ("fortran", dict(ls="none", marker="x"))):
            serie = [e for e in analise_tg["erros"] if e["campo"] == campo and e["linguagem"] == linguagem]
            ax.loglog([e["h"] for e in serie], [e["l2"] for e in serie], color=cor,
                      label=f"{campo} ({linguagem})", **estilo)
    serie = [e for e in analise_tg["erros"] if e["campo"] == "u" and e["linguagem"] == "python"]
    _guia(ax, [e["h"] for e in serie], serie[-1]["l2"])
    ax.set(xlabel="h = 2π/N", ylabel="erro L2 contra a solução analítica (t = 1)",
           title="Taylor–Green, Re = 10")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=7, ncol=2)
    _salvar(fig, saida / "tg_erro_vs_h.png")


def figura_tg_divergencia(analise_tg, saida):
    plt = _plt()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for linguagem, marcador in (("python", "o"), ("fortran", "x")):
        serie = [f for f in analise_tg["fracoes"] if f["linguagem"] == linguagem]
        ax1.semilogy([f["n"] for f in serie], [f["div_max"] for f in serie], marker=marcador,
                     label=f"div máx. ({linguagem})")
        ax1.semilogy([f["n"] for f in serie], [f["div_norm"] for f in serie], marker=marcador, ls=":",
                     label=f"div normalizada ({linguagem})")
    difs = {}
    for d in analise_tg["python_fortran"]:
        difs[d["n"]] = max(difs.get(d["n"], 0.0), d["dif_rel"])
    ax2.semilogy(list(difs), list(difs.values()), marker="s", color="k")
    for ax in (ax1, ax2):
        ax.set_xscale("log", base=2)
        ax.set_xticks(protocolo.MALHAS, [str(n) for n in protocolo.MALHAS])
        ax.grid(alpha=0.3, which="both")
        ax.set_xlabel("N (células por direção)")
    ax1.set(ylabel="divergência na trajetória", title="Divergência discreta")
    ax1.legend(fontsize=7)
    ax2.set(ylabel="max |F - P| / max |P|", title="Python × Fortran (u, v, p, ω; dt, dt/2, dt/4)")
    _salvar(fig, saida / "tg_divergencia_python_fortran.png")


def figura_casos_diferencas(analise_cf, decisoes, saida):
    plt = _plt()
    fig, eixos = plt.subplots(1, len(decisoes), figsize=(5.5 * len(decisoes), 4.5), layout="constrained",
                              squeeze=False)
    for ax, (label, decisao) in zip(eixos[0], decisoes.items()):
        final = max(d["passo"] for d in analise_cf["diferencas"] if d["caso"] == label)
        for campo in protocolo.CAMPOS_ENTRE_MALHAS[label]:
            for comparacao, estilo in (("referencia", "-"), ("sucessiva", ":")):
                serie = sorted((d for d in analise_cf["diferencas"]
                                if (d["caso"], d["linguagem"], d["campo"], d["comparacao"], d["passo"])
                                == (label, "fortran", campo, comparacao, final)), key=lambda d: d["n"])
                ax.loglog([d["dy"] for d in serie], [d["l2_rel"] for d in serie], ls=estilo, marker="o",
                          color=CORES[campo], label=f"{campo} ({comparacao})")
            # Python só quando sua malha de referência é a mesma do Fortran.
            serie = sorted((d for d in analise_cf["diferencas"]
                            if (d["caso"], d["linguagem"], d["campo"], d["comparacao"], d["passo"])
                            == (label, "python", campo, "referencia", final)
                            and d["n_comparada"] == max(decisao["malhas"])), key=lambda d: d["n"])
            ax.loglog([d["dy"] for d in serie], [d["l2_rel"] for d in serie], ls="none", marker="x",
                      color=CORES[campo])
        ax.set(xlabel="dy = Ly/N", ylabel="L2 relativa da diferença (t final)",
               title=f"{label}: contra {max(decisao['malhas'])}² e entre malhas sucessivas")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=7, ncol=2)
    _salvar(fig, saida / "casos_diferenca_vs_h.png")


def figura_conservacao(analise_tg, analise_cf, saida):
    plt = _plt()
    fig, eixos = plt.subplots(1, 3, figsize=(14, 4), layout="constrained")
    series = [("taylor_green", [(f["linguagem"], f["n"], f["div_max"], None, f["cfl_max"])
                                for f in analise_tg["fracoes"]])]
    for label in sorted({d["caso"] for d in analise_cf["diagnosticos"]}):
        series.append((label, [(d["linguagem"], d["n"], d["div_max"], d["deriva_massa_chi"], d["cfl_max"])
                               for d in analise_cf["diagnosticos"] if d["caso"] == label]))
    for nome, linhas in series:
        for linguagem, marcador in (("python", "o"), ("fortran", "x")):
            sub = sorted((l for l in linhas if l[0] == linguagem), key=lambda l: l[1])
            n = [l[1] for l in sub]
            eixos[0].plot(n, [l[2] for l in sub], marker=marcador, label=f"{nome} ({linguagem})")
            if sub[0][3] is not None:
                eixos[1].plot(n, [abs(l[3]) for l in sub], marker=marcador, label=f"{nome} ({linguagem})")
            eixos[2].plot(n, [l[4] for l in sub], marker=marcador, label=f"{nome} ({linguagem})")
    eixos[0].set(yscale="log", ylabel="divergência máxima na trajetória", title="Divergência")
    eixos[1].set(yscale="symlog", ylabel="|deriva da massa de χ| máxima", title="Conservação do escalar")
    eixos[1].set_yscale("symlog", linthresh=1e-17)
    eixos[2].set(ylabel="CFL máximo", title="CFL")
    for ax in eixos:
        ax.set_xscale("log", base=2)
        ax.set_xticks(protocolo.MALHAS, [str(n) for n in protocolo.MALHAS])
        ax.set_xlabel("N (células por direção)")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=6)
    _salvar(fig, saida / "conservacao_vs_resolucao.png")


def figura_series(cf_exec, decisoes, saida):
    from experiments.fortran.validacao import valida_casos_fisicos as vcf

    plt = _plt()
    k = {c: i for i, c in enumerate(vcf.REGISTROS)}
    for label, decisao in decisoes.items():
        fig, eixos = plt.subplots(1, 3, figsize=(14, 4), layout="constrained")
        for n in decisao["malhas"]:
            reg = cf_exec[(label, "fortran", n)][1]["registros"]
            for ax, chave in zip(eixos, ("kinetic_energy", "enstrophy", "chi_variance")):
                ax.plot(reg[:, k["time"]], reg[:, k[chave]], label=f"{n}²")
        for ax, titulo in zip(eixos, ("Energia cinética média", "Enstrofia média", "Variância de χ")):
            ax.set(xlabel="t", title=f"{label}: {titulo} (Fortran Release)")
            ax.grid(alpha=0.3)
            ax.legend(fontsize=7)
        _salvar(fig, saida / f"{label}_series_malhas.png")


def figura_campos(cf_exec, decisoes, saida, campo):
    plt = _plt()
    for label, decisao in decisoes.items():
        if campo not in protocolo.CAMPOS_ENTRE_MALHAS[label]:
            continue
        malhas = decisao["malhas"]
        dados = {n: cf_exec[(label, "fortran", n)] for n in malhas}
        registro, arrays = dados[malhas[-1]]
        lx, ly = registro["parametros"]["lx"], registro["parametros"]["ly"]
        tempos = arrays["tempos"]
        fig, eixos = plt.subplots(len(malhas), len(tempos), squeeze=False, layout="constrained",
                                  figsize=(3.2 * len(tempos) * (1.4 if lx > ly else 1), 2.6 * len(malhas)))
        for j in range(len(tempos)):
            valores = [dados[n][1][campo][j] for n in malhas]
            if campo == "omega":
                limite = max(float(np.max(np.abs(v))) for v in valores)
                vmin, vmax = -limite, limite
            else:
                vmin = min(float(np.min(v)) for v in valores)
                vmax = max(float(np.max(v)) for v in valores)
            for i, (n, valor) in enumerate(zip(malhas, valores)):
                dx, dy = lx / n, ly / n
                if campo == "omega":
                    imagem = np.pad(valor, ((0, 1), (0, 1)), mode="wrap").T
                    extensao = (-dx / 2, lx + dx / 2, -dy / 2, ly + dy / 2)
                else:
                    imagem, extensao = valor.T, (0, lx, 0, ly)
                ax = eixos[i, j]
                im = ax.imshow(imagem, origin="lower", extent=extensao, cmap="jet", vmin=vmin, vmax=vmax,
                               interpolation="nearest")
                ax.set(xlim=(0, lx), ylim=(0, ly), xticks=[], yticks=[])
                ax.set_title(f"{n}², t={tempos[j]:.4g}", fontsize=8)
            fig.colorbar(im, ax=eixos[:, j], shrink=0.6)
        fig.suptitle(f"{label}: {campo} por malha (escala comum por instante; Fortran Release)")
        _salvar(fig, saida / f"{label}_{campo}_malhas.png")


def figura_nucleos(analise_cf, saida):
    plt = _plt()
    diag = [d for d in analise_cf["diagnosticos"] if "nucleos" in d]
    if not diag:
        return
    fig, ax = plt.subplots(figsize=(6.5, 4), layout="constrained")
    for d in diag:
        x = [c["x_dipole"] for c in d["nucleos"]]
        ax.plot(range(len(x)), x, marker="o" if d["linguagem"] == "python" else "x",
                ls="-" if d["linguagem"] == "python" else "none", label=f"{d['n']}² ({d['linguagem']})")
    ax.set(xlabel="instante armazenado (0, 0,0708, 0,9207, 2,0538)", ylabel="x do centro do dipolo",
           title="caso3_01 (ψ0 = 0,1, hipótese experimental)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7, ncol=2)
    _salvar(fig, saida / "caso3_01_nucleos_malhas.png")


def gerar_figuras(tg_exec, cf_exec, decisoes, analise_tg, analise_cf, saida):
    saida = Path(saida)
    figura_tg_erros(analise_tg, saida)
    figura_tg_divergencia(analise_tg, saida)
    figura_casos_diferencas(analise_cf, decisoes, saida)
    figura_conservacao(analise_tg, analise_cf, saida)
    figura_series(cf_exec, decisoes, saida)
    figura_campos(cf_exec, decisoes, saida, "omega")
    figura_campos(cf_exec, decisoes, saida, "chi")
    figura_nucleos(analise_cf, saida)
