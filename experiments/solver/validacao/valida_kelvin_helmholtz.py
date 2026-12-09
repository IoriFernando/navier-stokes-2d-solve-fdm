"""Mede a condição inicial e sua projeção nos dois casos de Kelvin–Helmholtz."""

import numpy as np

from src.python.grid import create_grid
from src.python.initial_conditions import kelvin_helmholtz, project_initial_velocity
from src.python.operators import divergence
from src.python.poisson_fft import prepare_poisson_fft


def validate_cases():
    """Retorna métricas reproduzíveis dos dois casos de 64 por 64 células."""
    grid = create_grid(2.0, 1.0, 64, 64)
    prepared = prepare_poisson_fft(grid["nx"], grid["ny"], grid["dx"], grid["dy"])
    results = []
    for wavelength in (1.0, 0.5):
        u, v = kelvin_helmholtz(grid, 1.0, 20.0, 0.25, 0.5, wavelength)
        u0, v0 = project_initial_velocity(u, v, grid, prepared)
        divergence_original = float(np.max(np.abs(divergence(u, v, grid))))
        divergence_projected = float(np.max(np.abs(divergence(u0, v0, grid))))
        results.append({
            "shape": u.shape,
            "dx": grid["dx"],
            "dy": grid["dy"],
            "lambda_x": wavelength,
            "u_min": float(np.min(u)),
            "u_max": float(np.max(u)),
            "divergence_original": divergence_original,
            "divergence_projected": divergence_projected,
            "v_projected_max": float(np.max(np.abs(v0))),
            "u_mean_original": float(np.mean(u)),
            "u_mean_projected": float(np.mean(u0)),
            "incompressible": divergence_projected < 1e-12,
        })
    return results


if __name__ == "__main__":
    for case, result in enumerate(validate_cases(), start=1):
        print(f"Caso {case}")
        for name, value in result.items():
            print(f"  {name}: {value}")
