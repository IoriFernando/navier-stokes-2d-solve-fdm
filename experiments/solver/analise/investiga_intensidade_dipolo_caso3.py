"""Testa se a intensidade do dipolo explica a diferença com a Figura 12.7.

O caso publicado (psi0 = 0,01) não é alterado. A intensidade psi0 = 0,1 é
apenas uma hipótese diagnóstica, sugerida pelos instantes impressos na figura.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

from experiments.solver.simulacao import simula_vortex_dipole_caso3 as case3
from experiments.solver.analise.investiga_vortex_dipole_caso3 import periodic_difference, subcell_cores
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import divergence, vorticity


OUTPUT = Path(__file__).parents[1] / "resultados" / "caso3_dipolo"
FIGURE_TIMES = case3.SNAPSHOT_TIMES[1:]
# Execuções: (rótulo, psi0, N, passos). Os passos mantêm CFL <= 0,4 na convenção do solver.
RUNS = (("publicado_64", 0.01, 64, 40), ("hipotese_64", 0.1, 64, 400),
        ("hipotese_64_meio_dt", 0.1, 64, 800), ("hipotese_128", 0.1, 128, 800))
# Faixas verticais (pixels) dos painéis de vorticidade da p. 282 renderizada a 200 dpi.
FIGURE_PANELS = ((175, 495), (650, 970), (1125, 1445))


def book_time_step(psi0, nx=case3.NX, cfl=case3.CFL):
    """Passo da equação 12.58 com o máximo pontual em (0,25; 0,5), onde v = 0."""
    lv2 = 0.02
    u_mid = 4 * case3.A * psi0 / lv2 * np.exp(-case3.A**2 / lv2)
    return cfl * (case3.LX / nx) / u_mid


def dipole_initial(psi0, n):
    """Dipolo do caso 3 com intensidade psi0, projetado como no ensaio original."""
    grid, _, _, u0, v0, _ = case3.prepare_case(n, n, psi0=psi0)
    return grid, u0, v0


def track_run(label, psi0, n, n_steps):
    """Avança a trajetória e registra o centro subcelular nos passos mais próximos da figura."""
    grid, u0, v0 = dipole_initial(psi0, n)
    dt = case3.T_FINAL / n_steps
    estado, _ = solve_navier_stokes(u0, v0, np.zeros_like(u0), grid, dt, case3.RE, 0)
    prepared = prepare_navier_stokes(grid, dt, case3.RE)
    targets = {int(round(t / dt)): t for t in FIGURE_TIMES}
    x0 = subcell_cores(vorticity(u0, v0, grid), grid)["x_dipole_subcell"]
    rows = [dict(run=label, psi0=psi0, nx=n, n_steps=n_steps, dt=dt, requested_time=0.0,
                 effective_time=0.0, x_dipole_subcell=x0, displacement=0.0,
                 u_max=float(np.max(np.abs(u0))))]
    cfl_max, div_max, u_max = 0.0, 0.0, rows[0]["u_max"]
    for step in range(1, n_steps + 1):
        estado = advance_step(estado, grid, dt, case3.RE, prepared)
        u, v = estado["u"], estado["v"]
        um, vm = float(np.max(np.abs(u))), float(np.max(np.abs(v)))
        cfl_max = max(cfl_max, dt * (um / grid["dx"] + vm / grid["dy"]))
        div_max = max(div_max, float(np.max(np.abs(divergence(u, v, grid)))))
        u_max = max(u_max, um)
        if step in targets:
            x = subcell_cores(vorticity(u, v, grid), grid)["x_dipole_subcell"]
            rows.append(dict(run=label, psi0=psi0, nx=n, n_steps=n_steps, dt=dt,
                             requested_time=targets[step], effective_time=estado["tempo"],
                             x_dipole_subcell=x,
                             displacement=periodic_difference(x0, x, grid["lx"]), u_max=um))
    summary = dict(run=label, psi0=psi0, nx=n, n_steps=n_steps, dt=dt, cfl_max=cfl_max,
                   div_max=div_max, u_max_trajectory=u_max, displacement_final=rows[-1]["displacement"])
    return rows, summary


def measure_figure(png_path):
    """Centroide dos pixels saturados (vermelho e azul) nos painéis de vorticidade."""
    import matplotlib.image as mpimg

    image = mpimg.imread(png_path)[..., :3]
    red, green, blue = image[..., 0], image[..., 1], image[..., 2]
    colored = np.abs(red - green) + np.abs(green - blue) > 0.15
    readings = []
    for time, (y0, y1) in zip(FIGURE_TIMES, FIGURE_PANELS):
        window = (slice(y0, y1), slice(150, 620))
        cols = np.nonzero(colored[window].any(axis=0))[0] + 150
        xa, xb = cols.min(), cols.max()
        reading = dict(time=time)
        for name, mask in (("positive", (red > 0.55) & (green < 0.15) & (blue < 0.15)),
                           ("negative", (blue > 0.55) & (green < 0.15) & (red < 0.15))):
            _, xx = np.nonzero(mask[window])
            reading[f"x_{name}"] = float((xx.mean() + 150 - xa) / (xb - xa))
        reading["x_dipole"] = 0.5 * (reading["x_positive"] + reading["x_negative"])
        readings.append(reading)
    return readings


def main():
    book = {str(psi0): dict(dt=book_time_step(psi0),
                            steps=[t / book_time_step(psi0) for t in FIGURE_TIMES])
            for psi0 in (0.01, 0.1)}
    rows, summaries = [], []
    for run in RUNS:
        run_rows, summary = track_run(*run)
        rows.extend(run_rows)
        summaries.append(summary)
        print(f"{summary['run']}: CFL máximo={summary['cfl_max']:.6g}, "
              f"deslocamento final={summary['displacement_final']:.6g}")
    figure = measure_figure(sys.argv[1]) if len(sys.argv) > 1 else None
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / "investigacao_intensidade.json").open("w", encoding="utf-8") as file:
        json.dump(dict(book_time_step=book, runs=summaries, figure_12_7=figure),
                  file, ensure_ascii=False, indent=2)
        file.write("\n")
    with (OUTPUT / "investigacao_trajetorias_intensidade.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Resultados: {OUTPUT}")


if __name__ == "__main__":
    main()
