"""Validação numérica e figuras académicas da equação do calor periódica (Fig. 12.4)."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Permite salvar figuras sem abrir uma janela gráfica.

from matplotlib.colors import BoundaryNorm
import matplotlib.pyplot as plt
import numpy as np

from experiments.calor.valida_calor_explicit import run_simulation
from src.python.heat_explicit import stable_time_step


FIGURES = Path(__file__).resolve().parents[2] / "figures"
OUTPUT_SPATIAL = FIGURES / "heat_contours.png"
OUTPUT_CONVERGENCE = FIGURES / "heat_convergence.png"

# Largura útil da monografia: A4 com margens de 3 cm e 2 cm (PacotesBasicos.tex).
# As frações devem coincidir com o \includegraphics para que a escala seja 1.
TEXT_WIDTH = 16.0 / 2.54
SPATIAL_FIGSIZE = (0.50 * TEXT_WIDTH, 0.58 * TEXT_WIDTH)
CONVERGENCE_FIGSIZE = (0.80 * TEXT_WIDTH, 0.48 * TEXT_WIDTH)

TOLERANCE = 1e-6
LEVELS_DISCRETE = np.linspace(-1.0, 1.0, 11)  # Faixas de 0.2 de -1.0 a 1.0

# Cores e estilos consistentes, também distinguíveis em escala de cinza.
ANALYTIC_COLOR = "#263746"
CONVERGENCE_COLOR = "#245b77"

PLOT_STYLE = {
    "font.family": "serif",
    "font.serif": ["DejaVu Serif"],
    "mathtext.fontset": "dejavuserif",
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "svg.fonttype": "none",  # Mantém textos editáveis em programas vetoriais.
}


def validate_result(result):
    """Valida a consistência dos dados e calcula L2, RMSE e L-infinito."""
    grid = result["grid"]
    u = np.asarray(result["u"])
    exact = np.asarray(result["u_exact"])
    history = np.asarray(result["epsilon_history"])
    nx, ny = grid["nx"], grid["ny"]
    dx, dy = grid["dx"], grid["dy"]
    iterations = int(result["iterations"])
    epsilon = float(result["epsilon"])
    dt = float(result["dt"])

    if (nx, ny) != (20, 50) or u.shape != (20, 50) or exact.shape != u.shape:
        raise RuntimeError("As dimensões da malha ou dos campos estão incorretas.")
    if u.dtype != np.float64 or exact.dtype != np.float64:
        raise RuntimeError("Os campos devem usar precisão float64.")
    if not np.isclose(dx, 0.05, rtol=0, atol=1e-14) or not np.isclose(
        dy, 0.04, rtol=0, atol=1e-14
    ):
        raise RuntimeError("Os espaçamentos não correspondem ao Exercício 12.2.")
    if not np.isclose(dt, stable_time_step(grid, 1.0), rtol=0, atol=1e-14):
        raise RuntimeError("O passo de tempo não corresponde à condição CFL.")
    if not np.isclose(dt, 1.0 / 2050.0, rtol=0, atol=1e-14):
        raise RuntimeError("O passo de tempo difere do valor esperado.")
    if history.ndim != 1 or iterations < 1 or history.size != iterations:
        raise RuntimeError("É necessário um valor de epsilon por iteração.")
    if not np.all(np.isfinite(history)) or np.any(history <= 0):
        raise RuntimeError("O histórico possui valores inválidos para escala logarítmica.")
    if not np.all(np.isfinite(u)) or not np.all(np.isfinite(exact)):
        raise RuntimeError("Os campos contêm NaN ou infinito.")
    if not np.isclose(epsilon, history[-1], rtol=1e-12, atol=1e-15):
        raise RuntimeError("O epsilon final difere do último valor do histórico.")
    if epsilon >= TOLERANCE:
        raise RuntimeError("O critério de parada não foi satisfeito.")

    x, y = grid["u"]
    x, y = np.asarray(x), np.asarray(y)
    if x.shape != (nx,) or y.shape != (ny,):
        raise RuntimeError("As coordenadas x e y devem ser vetores unidimensionais.")
    # Verifica a convenção x nas faces e y nos centros das células.
    expected_x = np.arange(nx) * dx
    expected_y = (np.arange(ny) + 0.5) * dy
    if not (np.allclose(x, expected_x, rtol=0, atol=1e-13) and
            np.allclose(y, expected_y, rtol=0, atol=1e-13)):
        raise RuntimeError("As coordenadas da malha não seguem a convenção esperada.")

    error = u - exact
    l2_integral = np.sqrt(np.sum(error**2) * dx * dy)
    rmse = np.sqrt(np.mean(error**2))
    linf = np.max(np.abs(error))
    return float(l2_integral), float(rmse), float(linf)


def plot_spatial(result):
    """Gera o mapa de faixas preenchidas no domínio periódico completo."""
    grid = result["grid"]
    x, y = grid["u"]
    x_plot = np.append(x, grid["lx"])
    y_plot = np.concatenate(([y[-1] - grid["ly"]], y, [y[0] + grid["ly"]]))
    exact = np.pad(result["u_exact"], ((0, 1), (1, 1)), mode="wrap").T

    cmap = plt.get_cmap("coolwarm")
    norm = BoundaryNorm(LEVELS_DISCRETE, ncolors=cmap.N, clip=True)

    with plt.rc_context(PLOT_STYLE):
        fig, ax = plt.subplots(figsize=SPATIAL_FIGSIZE, layout="constrained")
        try:
            fill = ax.contourf(
                x_plot,
                y_plot,
                exact,
                levels=LEVELS_DISCRETE,
                cmap=cmap,
                norm=norm,
            )
            ax.set(
                xlim=(0, grid["lx"]),
                ylim=(0, grid["ly"]),
                xlabel="$x$",
                ylabel="$y$",
            )
            ax.set_aspect("equal", adjustable="box")
            ax.tick_params(direction="out", length=4, width=0.8, top=False, right=False)

            cbar = fig.colorbar(
                fill,
                ax=ax,
                orientation="vertical",
                ticks=LEVELS_DISCRETE,
                pad=0.07,
                aspect=25,
            )
            cbar.set_label("Solução analítica $u(x,y)$")
            cbar.ax.tick_params(length=3, width=0.8)

            FIGURES.mkdir(parents=True, exist_ok=True)
            fig.savefig(OUTPUT_SPATIAL, dpi=300)
        finally:
            plt.close(fig)


def plot_convergence(result):
    """Salva o histórico da mudança entre passos em escala semilogarítmica."""
    with plt.rc_context(PLOT_STYLE):
        fig, ax = plt.subplots(figsize=CONVERGENCE_FIGSIZE, layout="constrained")
        try:
            iterations = np.arange(1, result["iterations"] + 1)
            ax.semilogy(
                iterations, result["epsilon_history"],
                color=CONVERGENCE_COLOR, label=r"$\varepsilon_n$",
            )
            ax.axhline(
                TOLERANCE, color=ANALYTIC_COLOR, linestyle=":",
                label=r"Tolerância $10^{-6}$",
            )
            # O título fica na legenda da figura no texto.
            ax.set(xlabel="Iteração $n$", ylabel=r"$\varepsilon_n$",
                   xlim=(1, result["iterations"]))
            ax.grid(True, which="major", alpha=0.25)
            ax.legend()
            FIGURES.mkdir(parents=True, exist_ok=True)
            fig.savefig(OUTPUT_CONVERGENCE, dpi=300)
        finally:
            plt.close(fig)


def main():
    result = run_simulation()
    l2_integral, rmse, linf = validate_result(result)
    plot_spatial(result)
    plot_convergence(result)

    for output in (OUTPUT_SPATIAL, OUTPUT_CONVERGENCE):
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError(f"O PNG não foi salvo: {output}")

    grid = result["grid"]
    print(f"Nx={grid['nx']} Ny={grid['ny']} dx={grid['dx']:.12e} dy={grid['dy']:.12e} CFL=1")
    print(f"dt={result['dt']:.12e} iteracoes={result['iterations']} "
          f"epsilon_final={result['epsilon']:.12e}")
    print(f"L2_integral={l2_integral:.12e} L2_normalizado={rmse:.12e} "
          f"Linf={linf:.12e}")
    print(f"png_contornos={OUTPUT_SPATIAL}")
    print(f"png_convergencia={OUTPUT_CONVERGENCE}")


if __name__ == "__main__":
    main()