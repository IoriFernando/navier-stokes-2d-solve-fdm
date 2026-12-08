"""Preparação e aplicação da fatoração ADI em uma malha periódica."""

from dataclasses import dataclass
from math import frexp, ldexp

import numpy as np

from src.python.grid import _real_field
from src.python.thomas import Thomas


@dataclass(frozen=True, eq=False)
class PreparedAdi:
    """Sistemas direcionais e parâmetros que definem seus coeficientes."""

    system_x: tuple
    system_y: tuple
    shape: tuple[int, int]
    dx: float
    dy: float
    dt: float
    kappa: float

    def __iter__(self):
        return iter((self.system_x, self.system_y))

    def __getitem__(self, index):
        return (self.system_x, self.system_y)[index]

    def __len__(self):
        return 2


def prepare_adi(grid, dt, kappa=1.0):
    """Retorna os sistemas preparados na ordem (x, y).

    A malha vem de create_grid, dt é positivo e kappa é a difusividade
    constante não negativa. A preparação guarda esses parâmetros.
    """
    dt = float(dt)
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("O passo temporal do ADI deve ser positivo e finito.")
    kappa = float(kappa)
    if not np.isfinite(kappa) or kappa < 0:
        raise ValueError("A difusividade do ADI deve ser não negativa e finita.")
    dx, dy = float(grid["dx"]), float(grid["dy"])
    if not (np.isfinite(dx) and np.isfinite(dy) and dx > 0 and dy > 0):
        raise ValueError("O espaçamento da direção deve ser positivo e finito.")

    nx, ny = grid["nx"], grid["ny"]
    system_x = _prepare_direction(nx, dx, dt, kappa)
    system_y = _prepare_direction(ny, dy, dt, kappa)
    return PreparedAdi(system_x, system_y, (nx, ny), dx, dy, dt, kappa)


def _prepare_direction(n, spacing, dt, kappa):
    # Separar os expoentes evita que kappa*dt ou spacing**2 excedam
    # a faixa do float quando o quociente beta ainda é representável.
    dt_m, dt_exp = frexp(dt)
    kappa_m, kappa_exp = frexp(kappa)
    h_m, h_exp = frexp(spacing)
    try:
        beta = ldexp(kappa_m * dt_m / (h_m * h_m), kappa_exp + dt_exp - 2 * h_exp - 1)
    except OverflowError as exc:
        raise ValueError("Os coeficientes do sistema direcional devem ser finitos.") from exc
    center = 1 + 2 * beta
    # A correção periódica acrescenta beta à diagonal nas duas extremidades.
    if not np.isfinite(center + beta):
        raise ValueError("Os coeficientes do sistema direcional devem ser finitos.")

    # Os extremos dos vetores também fornecem os dois cantos periódicos.
    neighbors = np.full(n, -beta, dtype=np.float64)
    diagonal = np.full(n, center, dtype=np.float64)
    return Thomas.prepare_cyclic_thomas(neighbors, diagonal, neighbors)


def solve_adi(rhs, prepared):
    """Resolve o sistema fatorado para um campo (Nx, Ny) em dupla precisão.

    A preparação tem a ordem (x, y) retornada por prepare_adi. O lado
    direito é preservado e o incremento satisfaz A_x A_y delta_u = rhs.
    """
    rhs = _real_field(rhs)
    if not isinstance(prepared, PreparedAdi):
        raise ValueError("O ADI requer os sistemas retornados por prepare_adi.")
    if rhs.shape != prepared.shape:
        raise ValueError("O lado direito do ADI deve ter a forma da malha preparada.")

    w = Thomas.solve_cyclic_thomas_batch(prepared.system_x, rhs)
    # Em y, cada linha de w passa a ser uma coluna do lote.
    return Thomas.solve_cyclic_thomas_batch(prepared.system_y, w.T).T
