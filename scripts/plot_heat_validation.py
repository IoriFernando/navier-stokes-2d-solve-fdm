"""Gera os gráficos de validação da equação do calor."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D
import numpy as np

from experiments.calor.valida_calor_explicit import run_simulation
from src.python.heat_explicit import stable_time_step


FIGURES = Path(__file__).resolve().parents[1] / "figures"
OUTPUT_SPATIAL = FIGURES / "figure_12_4_heat_contours.png"
OUTPUT_CONVERGENCE = FIGURES / "figure_12_4_heat_convergence.png"


def validate_result(result):
    """Confere a simulação e calcula os erros frente ao estado estacionário."""
    grid = result["grid"]
    u, exact = result["u"], result["u_exact"]
    history = result["epsilon_history"]

    if (grid["nx"], grid["ny"]) != (20, 50) or u.shape != (20, 50) or exact.shape != u.shape:
        raise RuntimeError("A malha ou os campos não têm as dimensões esperadas.")
    if u.dtype != np.float64 or exact.dtype != np.float64:
        raise RuntimeError("Os campos devem usar float64.")
    if not np.isclose(result["dt"], stable_time_step(grid, 1.0), rtol=0, atol=1e-15):
        raise RuntimeError("O passo temporal não corresponde ao CFL do exercício.")
    if history.shape != (result["iterations"],) or not np.all(np.isfinite(history)):
        raise RuntimeError("O histórico deve conter um valor finito por iteração.")
    if np.any(history <= 0) or not np.all(np.isfinite(u)) or not np.all(np.isfinite(exact)):
        raise RuntimeError("A simulação produziu valores inválidos.")
    if history[-1] != result["epsilon"] or result["epsilon"] >= 1e-6:
        raise RuntimeError("O critério de parada não foi satisfeito.")

    error = u - exact
    l2_integral = np.sqrt(grid["dx"] * grid["dy"] * np.sum(error**2))
    l2_normalized = np.sqrt(np.mean(error**2))
    maximum = np.max(np.abs(error))
    return l2_integral, l2_normalized, maximum


def plot_spatial(result):
    """
    Gera a comparacao academica dos isocontornos
    das solucoes analitica e numerica estacionarias.

    Preserva a proporcao geometrica do dominio.
    """

    x, y = result["grid"]["u"]

    # Extensao periodica para representar todo o dominio
    x_plot = np.append(x, x[0] + 1.0)
    y_plot = np.concatenate((
        [y[-1] - 2.0],
        y,
        [y[0] + 2.0]
    ))

    exact = np.pad(
        result["u_exact"],
        ((0, 1), (1, 1)),
        mode="wrap"
    ).T

    numeric = np.pad(
        result["u"],
        ((0, 1), (1, 1)),
        mode="wrap"
    ).T

    # Niveis identicos para as duas solucoes
    levels = np.linspace(-0.8, 0.8, 9)
    fill_levels = np.linspace(-1.0, 1.0, 25)

    fig, ax = plt.subplots(
        figsize=(8.0, 8.0)
    )
    ax.set_position([0.33, 0.24, 0.34, 0.68])

    try:
        # Fundo suave: valores do campo analitico
        fill = ax.contourf(
            x_plot,
            y_plot,
            exact,
            levels=fill_levels,
            cmap="RdBu_r",
            norm=Normalize(vmin=-1, vmax=1),
            alpha=0.28
        )

        # Isocontornos analiticos: linha continua
        ax.contour(
            x_plot,
            y_plot,
            exact,
            levels=levels,
            colors="#1f2937",
            linestyles="-",
            linewidths=1.4
        )

        # Isocontornos numericos: linha tracejada
        ax.contour(
            x_plot,
            y_plot,
            numeric,
            levels=levels,
            colors="#b91c1c",
            linestyles="--",
            linewidths=1.2
        )

        # Limites fisicos
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 2)

        # Preserva a escala espacial real
        ax.set_aspect("equal", adjustable="box")

        # Identificacao dos eixos
        ax.set_xlabel("$x$", fontsize=11)
        ax.set_ylabel("$y$", fontsize=11)

        ax.set_title(
            "Comparacao das solucoes estacionarias",
            fontsize=12,
            pad=14
        )

        # Marcacoes uniformes
        ax.set_xticks(np.linspace(0, 1, 5))
        ax.set_yticks(np.linspace(0, 2, 5))
        ax.tick_params(labelsize=9)

        # Legenda com estilos correspondentes
        ax.legend(
            handles=[
                Line2D(
                    [0], [0],
                    color="#1f2937",
                    linestyle="-",
                    linewidth=1.4,
                    label="Solucao analitica"
                ),
                Line2D(
                    [0], [0],
                    color="#b91c1c",
                    linestyle="--",
                    linewidth=1.2,
                    label="Solucao numerica"
                )
            ],
            loc="upper center",
            bbox_to_anchor=(0.5, -0.12),
            ncol=2,
            frameon=False,
            fontsize=9
        )

        # Barra horizontal para manter o campo no centro da pagina quadrada
        color_axis = fig.add_axes([0.26, 0.05, 0.48, 0.035])
        colorbar = fig.colorbar(
            fill,
            cax=color_axis,
            orientation="horizontal",
            ticks=[-1, -0.5, 0, 0.5, 1]
        )

        colorbar.set_label(
            "Valor de $u(x,y)$",
            fontsize=10
        )

        colorbar.ax.tick_params(labelsize=9)

        # Exportacao em alta resolucao
        FIGURES.mkdir(parents=True, exist_ok=True)

        fig.savefig(
            OUTPUT_SPATIAL,
            dpi=300,
            facecolor="white"
        )

    finally:
        plt.close(fig)


def plot_convergence(result):
    """Salva o histórico de epsilon em escala semilogarítmica."""
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    try:
        iterations = np.arange(1, result["iterations"] + 1)
        ax.semilogy(iterations, result["epsilon_history"], color="#c2410c",
                    label="$\\varepsilon_n$")
        ax.axhline(1e-6, color="#475569", linestyle=":", linewidth=1,
                   label="Tolerância $10^{-6}$")
        ax.set(xlabel="Iteração $n$", ylabel="$\\varepsilon_n$",
               title="Convergência de Euler explícito", xlim=(1, 500))
        ax.grid(True, which="major", alpha=0.25)
        ax.legend()

        FIGURES.mkdir(parents=True, exist_ok=True)
        fig.savefig(OUTPUT_CONVERGENCE, dpi=300, bbox_inches="tight", facecolor="white")
    finally:
        plt.close(fig)


def main():
    result = run_simulation()
    l2_integral, l2_normalized, maximum = validate_result(result)
    plot_spatial(result)
    plot_convergence(result)

    for output in (OUTPUT_SPATIAL, OUTPUT_CONVERGENCE):
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError(f"O PNG não foi salvo: {output}")

    grid = result["grid"]
    print(f"Nx={grid['nx']} Ny={grid['ny']} dx={grid['dx']:.12e} dy={grid['dy']:.12e} CFL=1")
    print(f"dt={result['dt']:.12e} iteracoes={result['iterations']} "
          f"epsilon_final={result['epsilon']:.12e}")
    print(f"L2_integral={l2_integral:.12e} L2_normalizado={l2_normalized:.12e} "
          f"Linf={maximum:.12e}")
    print(f"png_contornos={OUTPUT_SPATIAL}")
    print(f"png_convergencia={OUTPUT_CONVERGENCE}")


if __name__ == "__main__":
    main()
