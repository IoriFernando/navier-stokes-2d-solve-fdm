"""Figuras da validação do operador convectivo em PNG e PDF vetorial."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import NullLocator, ScalarFormatter
import numpy as np

FIGURES = Path(__file__).with_name("figures")
CORES = ("#17658a", "#a3432f")
COMPONENTES = ("$H_u$", "$H_v$")
ESTILO = {
    "font.family": "DejaVu Sans",
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
}


def _salvar(fig, nome):
    try:
        fig.savefig(FIGURES / "png" / f"{nome}.png", dpi=300)
        fig.savefig(FIGURES / "pdf" / f"{nome}.pdf", metadata={"CreationDate": None, "ModDate": None})
    finally:
        plt.close(fig)
    print(f"figures/png/{nome}.png e figures/pdf/{nome}.pdf")


def _convergencia(refinamentos):
    h = np.array([passo for _, _, passo, _ in refinamentos])
    erros = np.array([erro for _, _, _, erro in refinamentos])
    fig, ax = plt.subplots(figsize=(7.4, 4.6), layout="constrained")
    ax.loglog(h, erros[:, 0], "o-", color=CORES[0], label=COMPONENTES[0])
    ax.loglog(h, erros[:, 1], "s-", color=CORES[1], label=COMPONENTES[1])
    referencia = 2 * erros[0, 0] * (h / h[0])**2
    ax.loglog(h, referencia, "--", color="#414b56", label=r"Referência $O(h^2)$")
    rotulos = [f"{passo:.3g}".replace(".", ",") + f"\n{nx} × {ny}"
               for nx, ny, passo, _ in refinamentos]
    ax.set_xticks(h, rotulos)
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set(xlabel=r"Espaçamento $h=\max(\Delta x,\Delta y)$ (adimensional)",
           ylabel=r"Erro $L_2$ discreto", title="Convergência espacial dos termos convectivos")
    ax.grid(which="major", alpha=0.25)
    ax.legend()
    _salvar(fig, "conveccao_convergencia")


def _mapa(ax, grid, componente, campo, norm, cmap, titulo):
    x, y = grid[componente]
    # A face sobre a borda é repetida no fim do período apenas no desenho.
    extra_x, extra_y = int(componente == "u"), int(componente == "v")
    bordas_x = x[0] + (np.arange(x.size + 1 + extra_x) - 0.5) * grid["dx"]
    bordas_y = y[0] + (np.arange(y.size + 1 + extra_y) - 0.5) * grid["dy"]
    periodico = np.pad(campo, ((0, extra_x), (0, extra_y)), mode="wrap")
    mapa = ax.pcolormesh(bordas_x, bordas_y, periodico.T, norm=norm, cmap=cmap,
                        shading="flat", edgecolors="face", linewidth=0.12)

    marcas = np.arange(5) * np.pi / 2
    rotulos = ("0", r"$\pi/2$", r"$\pi$", r"$3\pi/2$", r"$2\pi$")
    ax.set_xticks(marcas, rotulos)
    ax.set_yticks(marcas, rotulos)
    ax.set(title=titulo, xlabel="$x$", ylabel="$y$", xlim=(0, grid["lx"]),
           ylim=(0, grid["ly"]), aspect="equal")
    return mapa


def _barra(fig, mapa, ax, rotulo, *, cientifica=False):
    formato = ScalarFormatter(useMathText=True)
    if cientifica:
        formato.set_powerlimits((0, 0))
    barra = fig.colorbar(mapa, cax=ax, label=rotulo, format=formato)
    barra.solids.set_rasterized(False)
    barra.solids.set_edgecolor("face")


def _comparacao(grid, numerico, exato):
    fig = plt.figure(figsize=(11.0, 7.1), layout="constrained")
    fig.suptitle(f"Comparação dos termos convectivos · {grid['nx']} × {grid['ny']}\n"
                 r"Domínio adimensional $[0,2\pi]\times[0,2\pi]$", fontsize=13)
    layout = fig.add_gridspec(2, 5, width_ratios=(1, 1, 0.05, 1, 0.05))
    erros = tuple(np.abs(campo - ref) for campo, ref in zip(numerico, exato))
    escala_erro = Normalize(0, max(np.max(erro) for erro in erros))
    for i, (componente, simbolo) in enumerate(zip(("u", "v"), COMPONENTES)):
        campo = numerico[i]
        ref = np.broadcast_to(exato[i], campo.shape)
        maximo = max(np.max(np.abs(ref)), np.max(np.abs(campo)))
        escala_campo = Normalize(-maximo, maximo)
        mapa = _mapa(fig.add_subplot(layout[i, 0]), grid, componente, ref,
                     escala_campo, "RdBu_r", f"{simbolo} analítico")
        _mapa(fig.add_subplot(layout[i, 1]), grid, componente, campo,
              escala_campo, "RdBu_r", f"{simbolo} numérico")
        _barra(fig, mapa, fig.add_subplot(layout[i, 2]), simbolo)
        mapa_erro = _mapa(fig.add_subplot(layout[i, 3]), grid, componente, erros[i],
                          escala_erro, "magma", f"Erro absoluto · {simbolo}")
    _barra(fig, mapa_erro, fig.add_subplot(layout[:, 4]), "Erro absoluto", cientifica=True)
    _salvar(fig, "conveccao_comparacao")


def _conservacao(balancos):
    residuos = np.array([residuo for _, _, residuo, _ in balancos])
    limites = np.array([limite for _, _, _, limite in balancos])
    malhas = [f"{nx} × {ny}" for nx, ny, _, _ in balancos]
    posicoes = np.arange(len(malhas))
    fig, ax = plt.subplots(figsize=(7.4, 4.7), layout="constrained")
    zeros = []
    for i, (simbolo, cor) in enumerate(zip(COMPONENTES, CORES)):
        pos = posicoes + (-0.14, 0.14)[i]
        positivo = residuos[:, i] > 0
        ax.vlines(pos[positivo], residuos[positivo, i], limites[positivo, i],
                  colors=cor, alpha=0.35, linestyles=":")
        ax.scatter(pos[positivo], residuos[positivo, i], color=cor, marker="o",
                   label=f"Resíduo de {simbolo}", zorder=3)
        ax.scatter(pos, limites[:, i], color=cor, marker="_", s=300,
                   label=f"Limite de {simbolo}", zorder=3)
        zeros.extend(f"{malhas[j]} ({simbolo})" for j in np.flatnonzero(~positivo))
    if zeros:
        fig.supxlabel("Resíduo exatamente nulo em " + ", ".join(zeros), fontsize=9)
    ax.set_xticks(posicoes, malhas)
    ax.set(xlim=(-0.45, len(malhas) - 0.55), yscale="log", xlabel="Malha ($N_x$ × $N_y$)",
           ylabel="Resíduo global e limite")
    fig.suptitle("Conservação global dos termos convectivos", fontsize=12)
    ax.grid(axis="y", which="major", alpha=0.25)
    ax.legend(ncols=2, loc="lower center", bbox_to_anchor=(0.5, 1))
    _salvar(fig, "conveccao_conservacao")


def gerar_figuras(refinamentos, grid, numerico, exato, balancos):
    """Salva as figuras a partir dos mesmos resultados usados no experimento."""
    for formato in ("png", "pdf"):
        (FIGURES / formato).mkdir(parents=True, exist_ok=True)
    with plt.rc_context(ESTILO):
        _convergencia(refinamentos)
        _comparacao(grid, numerico, exato)
        _conservacao(balancos)
    print(f"Matplotlib {matplotlib.__version__} · NumPy {np.__version__} · backend {matplotlib.get_backend()}")
