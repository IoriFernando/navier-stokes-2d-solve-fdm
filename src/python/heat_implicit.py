"""Avanço implícito da equação do calor em malha periódica."""

import numpy as np

from src.python.adi import PreparedAdi, prepare_adi, solve_adi
from src.python.operators import laplacian


def heat_step(u, source, grid, dt, prepared, *, kappa=1.0):
    """Retorna u^(n+1) pela formulação incremental de Crank–Nicolson/ADI.

    O campo e a fonte têm forma (Nx, Ny) e são preservados. Os sistemas
    devem ter sido preparados com a mesma malha, dt e kappa.
    """
    u = np.asarray(u, dtype=np.float64)
    source = np.asarray(source, dtype=np.float64)
    shape = (grid["nx"], grid["ny"])
    if u.shape != shape or source.shape != shape:
        raise ValueError("O campo e a fonte devem ter forma (Nx, Ny) da malha.")
    if not np.all(np.isfinite(u)) or not np.all(np.isfinite(source)):
        raise ValueError("O campo e a fonte devem conter apenas valores finitos.")

    dt = float(dt)
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("O passo temporal do calor implícito deve ser positivo e finito.")
    kappa = float(kappa)
    if not np.isfinite(kappa) or kappa < 0:
        raise ValueError("A difusividade deve ser não negativa e finita.")
    dx, dy = float(grid["dx"]), float(grid["dy"])
    if not isinstance(prepared, PreparedAdi) or (
        prepared.shape, prepared.dx, prepared.dy, prepared.dt, prepared.kappa
    ) != (shape, dx, dy, dt, kappa):
        raise ValueError("A preparação do ADI é incompatível com a malha, dt ou kappa.")

    with np.errstate(over="raise", invalid="raise", divide="raise"):
        rhs = dt * _heat_residual(u, source, grid, kappa)
        delta_u = solve_adi(rhs, prepared)
        return u + delta_u


def _heat_residual(u, source, grid, kappa):
    if kappa == 0:
        return source
    return source + kappa * laplacian(u, grid)


def _residual_infinity(u, source, grid, kappa):
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        return float(np.max(np.abs(_heat_residual(u, source, grid, kappa))))


def solve_heat(u, source, grid, dt, tol, max_iter, *, kappa=1.0, residual_tol=None):
    """Avança até a tolerância ou o limite de passos.

    Com residual_tol, exige também que a norma máxima do resíduo
    estacionário seja menor ou igual ao limite. Retorna o campo final,
    o histórico do incremento, o resíduo final e o motivo de parada.
    """
    tol = float(tol)
    if not np.isfinite(tol) or tol <= 0:
        raise ValueError("A tolerância deve ser positiva e finita.")
    if (
        not isinstance(max_iter, (int, np.integer))
        or isinstance(max_iter, bool)
        or max_iter < 1
    ):
        raise ValueError("O limite de passos deve ser um inteiro positivo.")

    if residual_tol is not None:
        residual_tol = float(residual_tol)
        if not np.isfinite(residual_tol) or residual_tol <= 0:
            raise ValueError("A tolerância do resíduo deve ser positiva e finita.")

    prepared = prepare_adi(grid, dt, kappa=kappa)
    kappa = prepared.kappa
    u = np.asarray(u, dtype=np.float64)
    source = np.asarray(source, dtype=np.float64)
    cell_weight = np.sqrt(grid["dx"]) * np.sqrt(grid["dy"])

    epsilon_history = []
    for iteration in range(1, int(max_iter) + 1):
        u_next = heat_step(u, source, grid, dt, prepared, kappa=kappa)
        with np.errstate(over="raise", invalid="raise"):
            scaled_increment = cell_weight * (u_next - u)
            # A redução evita elevar ao quadrado incrementos muito pequenos.
            epsilon = float(np.hypot.reduce(scaled_increment.ravel()))
        epsilon_history.append(epsilon)
        u = u_next
        if epsilon < tol and (
            residual_tol is None or _residual_infinity(u, source, grid, kappa) <= residual_tol
        ):
            stop_reason = "tolerance"
            break
    else:
        stop_reason = "max_iter"

    return {
        "u": u,
        "iterations": iteration,
        "epsilon": epsilon,
        "epsilon_history": np.asarray(epsilon_history, dtype=np.float64),
        "stationary_residual": _residual_infinity(u, source, grid, kappa),
        "stop_reason": stop_reason,
    }
