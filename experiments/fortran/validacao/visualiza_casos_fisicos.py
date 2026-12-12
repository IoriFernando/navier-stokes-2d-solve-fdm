"""Figuras comparativas Python × Fortran dos casos físicos (microetapa 10.14).

Só visualização: lê os campos e diagnósticos já calculados por
`valida_casos_fisicos.py` e os campos salvos da etapa 9.

- `comparacao_<config>.png`: vorticidade e escalar no instante final, Python,
  Fortran e diferença F - P (escala própria da diferença);
- `diferencas_diagnosticos.png`: |F - P| / max|P| de energia, enstrofia,
  massa e variância de chi ao longo do tempo, nas seis configurações;
- `diferencas_campos.png`: maior diferença relativa dos campos em cada
  instante armazenado, com o limite 64 N G eps de cada configuração.
"""

from pathlib import Path

import numpy as np

CAMPOS = ("u", "v", "p", "omega", "chi")
SERIES = ("kinetic_energy", "enstrophy", "chi_mass", "chi_variance")


def _painel(fig, ax, valores, grid, titulo, vertices, simetrico, cmap="jet"):
    lx, ly, dx, dy = grid["lx"], grid["ly"], grid["dx"], grid["dy"]
    if vertices:
        valores = np.pad(valores, ((0, 1), (0, 1)), mode="wrap")
        extent = (-dx / 2, lx + dx / 2, -dy / 2, ly + dy / 2)
    else:
        extent = (0, lx, 0, ly)
    limite = float(np.max(np.abs(valores)))
    vmin, vmax = (-limite, limite) if simetrico else (float(np.min(valores)), float(np.max(valores)))
    imagem = ax.imshow(valores.T, origin="lower", extent=extent, cmap=cmap, vmin=vmin, vmax=vmax,
                       interpolation="nearest")
    ax.set(xlim=(0, lx), ylim=(0, ly), xlabel="x", ylabel="y", title=titulo)
    fig.colorbar(imagem, ax=ax, shrink=0.8)


def gerar_figuras(cache, guardados, resumos, saida):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    for label, (registros, campos_f) in guardados.items():
        config, campos_p, _, grid = cache[label][:4]
        tempo = float(campos_p["times"][-1])
        fig, axes = plt.subplots(2, 3, figsize=(15, 7.5 if grid["lx"] > grid["ly"] else 9.5),
                                 layout="constrained")
        for linha, (nome, vertices, titulo) in enumerate((("omega", True, "Vorticidade"),
                                                           ("chi", False, "Escalar"))):
            p, f = campos_p[nome][-1], campos_f[nome][-1]
            _painel(fig, axes[linha, 0], p, grid, f"{titulo} Python  t={tempo:.5g}", vertices, nome == "omega")
            _painel(fig, axes[linha, 1], f, grid, f"{titulo} Fortran  t={tempo:.5g}", vertices, nome == "omega")
            _painel(fig, axes[linha, 2], f - p, grid,
                    f"F - P (max |F-P| = {np.max(np.abs(f - p)):.2e})", vertices, True, cmap="RdBu_r")
        fig.suptitle(f"{label}: Python × Fortran no instante final ({config['n_steps']} passos)")
        fig.savefig(saida / f"comparacao_{label}.png", dpi=120)
        plt.close(fig)

    from experiments.fortran.validacao.valida_casos_fisicos import REGISTROS
    indice = {c: i for i, c in enumerate(REGISTROS)}
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    for ax, serie in zip(axes.ravel(), SERIES):
        for label, (registros, _) in guardados.items():
            linhas = cache[label][2]
            p = np.array([float(l[serie]) for l in linhas])
            f = registros[:, indice[serie]]
            dif = np.abs(f - p) / np.max(np.abs(p))
            ax.semilogy(registros[:, indice["time"]], np.where(dif > 0, dif, np.nan), label=label, lw=1)
        ax.set(xlabel="Tempo t", ylabel="|F - P| / max|P|", title=serie)
        ax.grid(alpha=0.25, which="both")
        ax.legend(fontsize=8)
    fig.suptitle("Diferenças dos diagnósticos por passo (pontos iguais a zero omitidos)")
    fig.savefig(saida / "diferencas_diagnosticos.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    cores = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    for cor, (label, (_, campos_f)) in zip(cores, guardados.items()):
        campos_p = cache[label][1]
        tempos = campos_p["times"]
        rel = [max(float(np.max(np.abs(campos_f[c][k] - campos_p[c][k]))) / max(float(np.max(np.abs(campos_p[c][k]))), 1e-300)
                   if np.max(np.abs(campos_p[c][k])) else float(np.max(np.abs(campos_f[c][k])))
                   for c in CAMPOS) for k in range(len(tempos))]
        ax.semilogy(tempos / tempos[-1], np.where(np.array(rel) > 0, rel, np.nan), "o-", color=cor, label=label)
        ax.axhline(resumos[label]["limite"], color=cor, ls="--", lw=0.8)
    ax.set(xlabel="t / t_final", ylabel="max campo ||F - P||_inf / max|P|",
           title="Diferença relativa dos campos nos instantes armazenados (tracejado: 64 N G eps)")
    ax.grid(alpha=0.25, which="both")
    ax.legend(fontsize=8)
    fig.savefig(saida / "diferencas_campos.png", dpi=150)
    plt.close(fig)
