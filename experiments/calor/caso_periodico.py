"""Caso analítico do calor periódico no domínio [0, 1) × [0, 2)."""

import numpy as np

from src.python.grid import create_grid


def create_heat_case(nx, ny):
    """Retorna malha, estado inicial, fonte e referência estacionária.

    Os três campos têm forma (nx, ny) em dupla precisão, com x no eixo 0
    e y no eixo 1. As amostras ocupam as posições (x_c, y_m) da malha.
    """
    grid = create_grid(1.0, 2.0, nx, ny)
    x, y = grid["u"]
    u_exact = np.sin(2 * np.pi * x[:, None]) * np.cos(np.pi * y[None, :])
    source = 5 * np.pi**2 * u_exact
    u_initial = np.zeros_like(u_exact)
    return grid, u_initial, source, u_exact


def autovalores(grid, m=1, k=1):
    lambda_x = 4 * np.sin(np.pi * m / grid["nx"])**2 / grid["dx"]**2
    lambda_y = 4 * np.sin(np.pi * k / grid["ny"])**2 / grid["dy"]**2
    return lambda_x, lambda_y


def erro_maximo(field, reference):
    return float(np.max(np.abs(field - reference)))


def error_norms(field, reference):
    """Retorna o erro L2 discreto normalizado e o maior erro absoluto."""
    error = field - reference
    return np.sqrt(np.mean(error**2)), np.max(np.abs(error))


def amplitude_discreta(amplitude, grid, dt, *, kappa=1.0):
    """Calcula a amplitude do modo do Exercício 12.3 após um avanço."""
    lambda_x, lambda_y = autovalores(grid)
    factor = (1 + kappa * dt * lambda_x / 2) * (1 + kappa * dt * lambda_y / 2)
    residual = 5 * np.pi**2 - kappa * (lambda_x + lambda_y) * amplitude
    return amplitude + dt * residual / factor


def verificar_ordens(label, errors, lower, upper):
    errors = np.asarray(errors)
    order = np.log2(errors[:-1] / errors[1:])
    print(label, "erros", *(f"{value:.12e}" for value in errors))
    print(label, "ordens", *(f"{value:.8f}" for value in order))
    if not np.all((lower <= order) & (order <= upper)):
        raise AssertionError(f"A ordem observada em {label} ficou fora do intervalo previsto.")
