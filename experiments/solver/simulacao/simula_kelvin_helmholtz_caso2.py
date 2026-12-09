"""Simulação reproduzível do caso 2 de Kelvin–Helmholtz."""

import csv
from pathlib import Path

import numpy as np

from experiments.solver.comum import kelvin_helmholtz_common as common
from experiments.solver.simulacao import simula_kelvin_helmholtz_caso1 as case1


LX, LY = 2.0, 1.0
NX, NY = 64, 64
RE, CFL = 1000.0, 0.1
U0, PJ, RJ, AX, LAMBDA_X = 1.0, 20.0, 0.25, 0.5, 0.5
INTERVAL = 0.025
T_FINAL = 0.875
SNAPSHOT_INTERVALS = (0, 6, 18, 35)
SNAPSHOT_TIMES = (0.0, 0.15, 0.45, T_FINAL)
INITIAL_DIV_LIMIT = 1e-12
DIV_LIMIT = 1e-10
MEAN_LIMIT = 1e-10
CFL_MARGIN = 1e-12
TIME_LIMIT = 1e-12
OUTPUT = Path(__file__).parents[1] / "resultados" / "kelvin_helmholtz_caso2"

CONFIG = common.CaseConfig(
    lx=LX, ly=LY, nx=NX, ny=NY, re=RE, cfl=CFL,
    u0=U0, pj=PJ, rj=RJ, ax=AX, lambda_x=LAMBDA_X,
    interval=INTERVAL, snapshot_intervals=SNAPSHOT_INTERVALS,
    snapshot_times=SNAPSHOT_TIMES,
    snapshot_names=("t000", "t015", "t045", "t0875"),
    animation_name="vorticidade_t000_t0875.gif", snapshot_time_digits=3,
    initial_div_limit=INITIAL_DIV_LIMIT, div_limit=DIV_LIMIT,
    mean_limit=MEAN_LIMIT, cfl_margin=CFL_MARGIN, time_limit=TIME_LIMIT,
)


def prepare_case(nx=NX, ny=NY):
    """Constrói o estado inicial do caso 2."""
    return common.prepare_case(CONFIG, nx, ny)


def choose_time_step(u, v, grid, steps_per_interval=None):
    """Seleciona um passo constante que atinge os quatro instantes."""
    return common.choose_time_step(CONFIG, u, v, grid, steps_per_interval)


def simulate_case(nx=NX, ny=NY, intervals=35, steps_per_interval=None):
    """Executa o caso 2 até o intervalo solicitado."""
    return common.simulate_case(CONFIG, nx, ny, intervals, steps_per_interval)


def compare_cases(result, output=OUTPUT, case1_output=case1.OUTPUT):
    """Compara vorticidade e diagnósticos nos tempos comuns dos dois casos."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    output = Path(output)
    case1_output = Path(case1_output)
    (output / "figuras").mkdir(parents=True, exist_ok=True)
    common_times = (0.0, 0.15, 0.45)
    with np.load(case1_output / "campos.npz") as fields:
        times1 = fields["times"]
        omega1 = fields["omega"]
        x1 = np.r_[fields["x_primary"], case1.LX]
        y1 = np.r_[fields["y_primary"], case1.LY]
        maps1 = []
        for time in common_times:
            index = int(np.argmin(np.abs(times1 - time)))
            if abs(times1[index] - time) >= TIME_LIMIT:
                raise ValueError(f"O caso 1 não contém o instantâneo t={time}.")
            maps1.append(omega1[index])

    grid = result["grid"]
    x2 = np.r_[grid["x_primary"], grid["lx"]]
    y2 = np.r_[grid["y_primary"], grid["ly"]]
    maps2 = [result["snapshots"][time]["omega"] for time in common_times]
    limit = max(float(np.max(np.abs(field))) for field in maps1 + maps2)
    levels = np.linspace(-limit, limit, 41)
    fig, axes = plt.subplots(3, 2, figsize=(11, 9), layout="constrained")
    for row, time in enumerate(common_times):
        for column, (x, y, field, label) in enumerate(((x1, y1, maps1[row], "Caso 1"),
                                                      (x2, y2, maps2[row], "Caso 2"))):
            ax = axes[row, column]
            omega = np.pad(field, ((0, 1), (0, 1)), mode="wrap").T
            image = ax.contourf(x, y, omega, levels=levels,
                                cmap=common.VORTICITY_CMAP, extend="both")
            ax.set(xlim=(0, LX), ylim=(0, LY), xlabel="$x$", ylabel="$y$",
                   title=f"{label} — $t={time:.2f}$")
            ax.set_aspect("equal")
    fig.colorbar(image, ax=axes.ravel().tolist(), label=r"$\omega$")
    figure = output / "figuras" / "comparacao_casos_t000_t045.png"
    fig.savefig(figure, dpi=300)
    plt.close(fig)

    with (case1_output / "diagnosticos.csv").open(encoding="utf-8", newline="") as file:
        records1 = list(csv.DictReader(file))
    table = output / "comparacao_casos.csv"
    with table.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("caso", "tempo", "cfl", "divergencia_maxima",
                         "energia_cinetica_media", "enstrofia_media", "vorticidade_maxima_absoluta"))
        for label, records, maps in (("caso1", records1, maps1),
                                     ("caso2", result["records"], maps2)):
            for time, field in zip(common_times, maps):
                record = min(records, key=lambda item: abs(float(item["time"]) - time))
                if abs(float(record["time"]) - time) >= TIME_LIMIT:
                    raise ValueError(f"O {label} não contém diagnóstico em t={time}.")
                writer.writerow((label, time, record["cfl"], record["div_max"],
                                 record["kinetic_energy"], record["enstrophy"],
                                 float(np.max(np.abs(field)))))
    return table, figure


def main():
    """Executa o caso 2 e compara com os dados existentes do caso 1."""
    result, elapsed, attempts = common.run_case(CONFIG, OUTPUT)
    table, figure = compare_cases(result)
    print(f"Passos: {len(result['records']) - 1}; dt: {result['dt']:.12g}; "
          f"CFL máximo: {attempts[-1]['cfl_max']:.12g}; tempo de simulação: {elapsed:.3f} s")
    print(f"Resultados: {OUTPUT}")
    print(f"Comparação: {table}; {figure}")


if __name__ == "__main__":
    main()
