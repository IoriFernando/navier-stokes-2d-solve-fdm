"""Mede erro e custo em três malhas do problema periódico do calor."""

import math

import numpy as np

from src.python.grid import create_grid
from src.python.heat_explicit import heat_step, stable_time_step


def run_case(nx, ny, target_time):
    """Avança até o primeiro instante discreto igual ou superior ao alvo."""
    grid = create_grid(1.0, 2.0, nx, ny)
    x, y = grid["u"]
    mode = np.sin(2 * np.pi * x[:, None]) * np.cos(np.pi * y[None, :])
    source = 5 * np.pi**2 * mode
    dt = stable_time_step(grid, 1.0)
    steps = math.ceil(target_time / dt)
    u = np.zeros_like(mode)

    for _ in range(steps):
        u = heat_step(u, source, grid, dt)

    actual_time = steps * dt
    exact = (1 - np.exp(-5 * np.pi**2 * actual_time)) * mode
    error = u - exact
    l2 = np.sqrt(np.mean(error**2))
    maximum = np.max(np.abs(error))

    # O modo da fonte é autovetor do Laplaciano discreto periódico.
    dx, dy = grid["dx"], grid["dy"]
    eigenvalue = 4 * np.sin(np.pi / nx) ** 2 / dx**2
    eigenvalue += 4 * np.sin(np.pi / ny) ** 2 / dy**2
    amplitude = 5 * np.pi**2 / eigenvalue * (1 - (1 - dt * eigenvalue) ** steps)
    discrete_error = np.max(np.abs(u - amplitude * mode))

    if actual_time < target_time or dt * (1 / dx**2 + 1 / dy**2) > 0.5 + 1e-14:
        raise RuntimeError("Tempo alvo ou condição CFL não atendidos.")
    if not all(np.isfinite(value) and value > 0 for value in (dt, l2, maximum)):
        raise RuntimeError("O experimento produziu um passo ou erro inválido.")
    if not np.isfinite(discrete_error) or discrete_error > 1e-10:
        raise RuntimeError("O resultado difere da amplitude discreta prevista.")

    return steps, dt, actual_time, l2, maximum, discrete_error


def main():
    target_time = 0.05
    sizes = ((20, 50), (40, 100), (80, 200))
    previous = None

    print("Nx Ny passos dt tempo L2_normalizado Linf erro_discreto atualizacoes p_L2 p_Linf")
    for nx, ny in sizes:
        steps, dt, actual_time, l2, maximum, discrete_error = run_case(nx, ny, target_time)
        if previous is None:
            p_l2 = p_max = None
        else:
            p_l2 = math.log2(previous[0] / l2)
            p_max = math.log2(previous[1] / maximum)
            if l2 >= previous[0] or maximum >= previous[1] or min(p_l2, p_max) < 1.8:
                raise RuntimeError("O refinamento não atendeu ao critério de convergência.")

        order_l2 = "-" if p_l2 is None else f"{p_l2:.9f}"
        order_max = "-" if p_max is None else f"{p_max:.9f}"
        print(
            f"{nx} {ny} {steps} {dt:.12e} {actual_time:.12e} "
            f"{l2:.12e} {maximum:.12e} {discrete_error:.12e} "
            f"{nx * ny * steps} {order_l2} {order_max}"
        )
        previous = l2, maximum


if __name__ == "__main__":
    main()
