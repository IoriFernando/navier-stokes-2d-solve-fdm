"""Desenha a comparação externa de Taylor–Green a partir do CSV."""

import csv

import matplotlib
import numpy as np

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.ticker import NullLocator

from experiments.fortran.validacao.compara_taylor_green_literatura import CONFIGURACOES, CSV
from experiments.operadores.visualiza_conveccao import CORES, ESTILO

FIGURA = CSV.parent / "figuras" / "comparacao_convergencia_taylor_green"


def gerar_figura(caminho_csv=CSV, destino=FIGURA):
    """Exporta a figura em PDF vetorial e PNG."""
    with caminho_csv.open(newline="", encoding="utf-8") as arquivo:
        linhas = sorted(csv.DictReader(arquivo), key=lambda linha: int(linha["n"]))

    malhas = [int(linha["n"]) for linha in linhas]
    if malhas != [n for n, _, _ in CONFIGURACOES]:
        raise ValueError("O CSV precisa conter uma linha para cada malha do protocolo.")

    h = np.array([float(linha["h"]) for linha in linhas])
    erro_fortran = np.array([float(linha["erro_l2_fortran"]) for linha in linhas])
    erro_literatura = np.array([float(linha["erro_l2_literatura"]) for linha in linhas])
    dados = np.array([h, erro_fortran, erro_literatura])
    if not (np.isfinite(dados).all() and (dados > 0).all()):
        raise ValueError("Espaçamentos e erros devem ser positivos e finitos.")

    # Posiciona a referência entre as curvas, mantendo visíveis os dois conjuntos de pontos.
    referencia = np.sqrt(erro_fortran[-1] * erro_literatura[-1]) * (h / h[-1])**2
    destino.parent.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(ESTILO):
        fig, ax = plt.subplots(figsize=(7.4, 4.5), layout="constrained")
        try:
            ax.loglog(h, erro_fortran, "o-", color=CORES[0], label="Fortran do projeto")
            ax.loglog(h, erro_literatura, "s-", color=CORES[1], label="Ferrari e Dumbser (2024)")
            ax.loglog(h, referencia, "--", color="0.4", label=r"Referência $O(h^2)$")
            rotulos = [f"{espaco:.4f}".replace(".", ",") + f"\n${n}^2$"
                       for n, espaco in zip(malhas, h)]
            ax.set_xticks(h, rotulos)
            ax.xaxis.set_minor_locator(NullLocator())
            ax.set(xlabel=r"Espaçamento $h$ e número de células",
                   ylabel=r"Erro $L_2$ da velocidade horizontal $u$",
                   title=r"Taylor–Green bidimensional · $Re=10$ e $t_f=0{,}1$")
            ax.grid(which="major", alpha=0.25)
            ax.legend()
            fig.supxlabel("Dados externos de Ferrari e Dumbser (2024), Tabela 1.", fontsize=8)
            fig.savefig(destino.with_suffix(".pdf"), metadata={"CreationDate": None, "ModDate": None})
            fig.savefig(destino.with_suffix(".png"), dpi=300)
        finally:
            plt.close(fig)


if __name__ == "__main__":
    gerar_figura()
    print(f"{FIGURA.name}.pdf e {FIGURA.name}.png gerados.")
