"""Valida o calor periódico do Exercício 12.2 até o equilíbrio numérico."""

import numpy as np

from src.python.grid import create_grid
from src.python.heat_explicit import heat_step, stable_time_step


def error_norms(field, reference):
    """Retorna o erro L2 discreto normalizado e o maior erro absoluto."""
    error = field - reference
    return np.sqrt(np.mean(error**2)), np.max(np.abs(error))


def run_simulation():
    """Retorna a evolução do Exercício 12.2 e um epsilon por passo realizado."""
    grid = create_grid(1.0, 2.0, 20, 50)
    x, y = grid["u"]
    mode = np.sin(2 * np.pi * x[:, None]) * np.cos(np.pi * y[None, :])
    source = 5 * np.pi**2 * mode
    dt = stable_time_step(grid, 1.0)
    u = np.zeros_like(mode)

    transient = None
    epsilon_history = []
    for step in range(1, 1001):
        u_next = heat_step(u, source, grid, dt)
        # O livro usa a norma espacial integral da mudança entre dois passos.
        epsilon = np.sqrt(grid["dx"] * grid["dy"] * np.sum((u_next - u) ** 2))
        epsilon_history.append(float(epsilon))
        u = u_next
        if step == 100:
            transient = u.copy()
        if epsilon < 1e-6:
            break
    else:
        raise RuntimeError("O critério de parada não foi atingido em 1000 passos.")

    if transient is None:
        raise RuntimeError("A parada ocorreu antes do passo 100 de validação.")

    return {
        "grid": grid,
        "u": u,
        "u_exact": mode,
        "dt": dt,
        "iterations": step,
        "epsilon": epsilon,
        "epsilon_history": np.asarray(epsilon_history, dtype=np.float64),
        "transient": transient,
    }


def main():
    result = run_simulation()
    grid = result["grid"]
    u = result["u"]
    mode = result["u_exact"]
    dt = result["dt"]
    step = result["iterations"]
    epsilon = result["epsilon"]
    transient = result["transient"]

    transient_time = 100 * dt
    transient_exact = (1 - np.exp(-5 * np.pi**2 * transient_time)) * mode
    transient_l2, transient_max = error_norms(transient, transient_exact)
    steady_l2, steady_max = error_norms(u, mode)

    dx, dy = grid["dx"], grid["dy"]
    nx, ny = grid["nx"], grid["ny"]
    eigenvalue = 4 * np.sin(np.pi / nx) ** 2 / dx**2
    eigenvalue += 4 * np.sin(np.pi / ny) ** 2 / dy**2
    discrete_steady = (5 * np.pi**2 / eigenvalue) * mode
    discrete_l2, discrete_max = error_norms(u, discrete_steady)
    mean = np.mean(u)

    print(f"Nx={nx} Ny={ny} cfl=1 dt={dt:.12e}")
    print(f"passos={step} tempo_simulado={step * dt:.12e} epsilon={epsilon:.12e}")
    print("referencia L2_normalizado Linf")
    print(f"transiente_passo_100 {transient_l2:.12e} {transient_max:.12e}")
    print(f"estacionaria_continua {steady_l2:.12e} {steady_max:.12e}")
    print(f"estacionaria_discreta {discrete_l2:.12e} {discrete_max:.12e}")
    print(f"media_final={mean:.12e}")

    for name, l2, maximum in (
        ("transiente", transient_l2, transient_max),
        ("estacionária", steady_l2, steady_max),
    ):
        if not np.isfinite(l2) or not np.isfinite(maximum) or l2 > 0.005 or maximum > 0.01:
            raise RuntimeError(f"Os erros da comparação {name} excederam o critério.")
    if not np.isfinite(mean) or abs(mean) > 1e-12:
        raise RuntimeError("A média final excedeu o critério.")


if __name__ == "__main__":
    main()
