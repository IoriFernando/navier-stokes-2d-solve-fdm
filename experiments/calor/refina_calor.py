"""Estudos de refinamento para Euler explícito e ADI no caso periódico."""

import math

import numpy as np

from experiments.calor.caso_periodico import (
    autovalores,
    create_heat_case,
    error_norms,
    erro_maximo,
    verificar_ordens,
)
from src.python.adi import prepare_adi
from src.python.heat_explicit import heat_step as explicit_step
from src.python.heat_explicit import stable_time_step
from src.python.heat_implicit import heat_step, solve_heat

MALHAS = ((20, 50), (40, 100), (80, 200))


def run_case(nx, ny, target_time):
    """Avança até o primeiro instante discreto igual ou superior ao alvo."""
    grid, u, source, mode = create_heat_case(nx, ny)
    dt = stable_time_step(grid, 1.0)
    steps = math.ceil(target_time / dt)

    for _ in range(steps):
        u = explicit_step(u, source, grid, dt)

    actual_time = steps * dt
    exact = (1 - np.exp(-5 * np.pi**2 * actual_time)) * mode
    l2, maximum = error_norms(u, exact)

    # O modo da fonte é autovetor do Laplaciano discreto periódico.
    dx, dy = grid["dx"], grid["dy"]
    eigenvalue = sum(autovalores(grid))
    amplitude = 5 * np.pi**2 / eigenvalue * (1 - (1 - dt * eigenvalue) ** steps)
    discrete_error = np.max(np.abs(u - amplitude * mode))

    if actual_time < target_time or dt * (1 / dx**2 + 1 / dy**2) > 0.5 + 1e-14:
        raise RuntimeError("Tempo alvo ou condição CFL não atendidos.")
    if not all(np.isfinite(value) and value > 0 for value in (dt, l2, maximum)):
        raise RuntimeError("O experimento produziu um passo ou erro inválido.")
    if not np.isfinite(discrete_error) or discrete_error > 1e-10:
        raise RuntimeError("O resultado difere da amplitude discreta prevista.")

    return steps, dt, actual_time, l2, maximum, discrete_error


def verificar_refinamento_explicito():
    target_time = 0.05
    previous = None

    print("Nx Ny passos dt tempo L2_normalizado Linf erro_discreto atualizacoes p_L2 p_Linf")
    for nx, ny in MALHAS:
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


def verificar_ordem_temporal(grid, initial, source, mode):
    target_time = 0.05
    eigenvalue = sum(autovalores(grid))
    exact = (5 * np.pi**2 / eigenvalue) * (-np.expm1(-eigenvalue * target_time)) * mode
    errors = []
    for steps in (10, 20, 40, 80):
        dt = target_time / steps
        prepared = prepare_adi(grid, dt)
        field = initial
        for _ in range(steps):
            field = heat_step(field, source, grid, dt, prepared)
        errors.append(erro_maximo(field, exact))
    verificar_ordens("temporal", errors, 1.9, 2.1)


def verificar_ordem_espacial():
    errors = []
    for nx, ny in MALHAS:
        grid, initial, source, mode = create_heat_case(nx, ny)
        result = solve_heat(initial, source, grid, 2 / 41, 1e-13, 200, residual_tol=1e-9)
        reference = (5 * np.pi**2 / sum(autovalores(grid))) * mode
        if result["stop_reason"] != "tolerance" or erro_maximo(result["u"], reference) > 1e-11:
            raise AssertionError("O refinamento espacial exige equilíbrio discreto.")
        errors.append(erro_maximo(result["u"], mode))
        print(f"{nx}x{ny} resíduo_estacionário={result['stationary_residual']:.12e}")
    verificar_ordens("espacial", errors, 1.9, 2.1)


def main():
    print("Euler explícito")
    verificar_refinamento_explicito()
    print("\nADI: refinamentos temporal e espacial")
    verificar_ordem_temporal(*create_heat_case(20, 50))
    verificar_ordem_espacial()


if __name__ == "__main__":
    main()
