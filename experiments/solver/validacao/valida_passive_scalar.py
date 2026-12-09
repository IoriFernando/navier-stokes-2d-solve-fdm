"""Valida o escalar periódico contra advecção e difusão analíticas."""

import json
from pathlib import Path

import numpy as np

from src.python.grid import create_grid
from src.python.passive_scalar import (advance_scalar, initial_scalar_state,
                                       prepare_passive_scalar, scalar_diagnostics)


OUTPUT = Path(__file__).parents[1] / "resultados" / "consolidacao_etapa09"
PE = 1000.0
U, V = 0.3, -0.2
T_FINAL = 0.08


def analytic(grid, t, u=U, v=V):
    x, y = grid["p"]
    kx, ky = 2 * np.pi / grid["lx"], 2 * np.pi / grid["ly"]
    return 0.4 + 0.2 * np.exp(-(kx**2 + ky**2) * t / PE) * np.sin(
        kx * (x[:, None] - u * t) + ky * (y[None, :] - v * t))


def run_mode(nx, ny, dt, u=U, v=V):
    grid = create_grid(2.0, 1.0, nx, ny)
    u_field, v_field = np.full((nx, ny), u), np.full((nx, ny), v)
    chi0 = analytic(grid, 0.0)
    state = initial_scalar_state(chi0, u_field, v_field, grid)
    prepared = prepare_passive_scalar(grid, dt, PE)
    masses = [scalar_diagnostics(chi0, grid)["mass"]]
    for _ in range(round(T_FINAL / dt)):
        state = advance_scalar(state, u_field, v_field, grid, dt, PE, prepared)
        masses.append(scalar_diagnostics(state["chi"], grid)["mass"])
    error = state["chi"] - analytic(grid, T_FINAL, u, v)
    return dict(nx=nx, ny=ny, dt=dt, u=u, v=v,
                l2=float(np.sqrt(np.mean(error**2))), linf=float(np.max(np.abs(error))),
                mass_drift=float(max(abs(mass - masses[0]) for mass in masses)),
                chi=state["chi"])


def main(output=OUTPUT):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    spatial = [run_mode(n, 3 * n // 4, 0.0005) for n in (24, 48, 96)]
    temporal = [run_mode(64, 48, dt) for dt in (0.004, 0.002, 0.001, 0.0005)]
    reference = run_mode(64, 48, 0.00025)["chi"]
    temporal_errors = [float(np.sqrt(np.mean((item["chi"] - reference)**2)))
                       for item in temporal]
    diffusion = run_mode(64, 48, 0.001, 0.0, 0.0)
    summary = dict(spatial=[{k: v for k, v in item.items() if k != "chi"} for item in spatial],
                   temporal=[dict(dt=item["dt"], l2_analytic=item["l2"],
                                  l2_to_fine=error, mass_drift=item["mass_drift"])
                             for item, error in zip(temporal, temporal_errors)],
                   diffusion={k: v for k, v in diffusion.items() if k != "chi"})
    (output / "validacao_escalar_passivo.json").write_text(json.dumps(summary, indent=2) + "\n",
                                            encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
