"""Malha cartesiana uniforme e índices periódicos da etapa 3.1."""

import numpy as np


def create_grid(lx, ly, nx, ny):
    """Cria as coordenadas 1D das posições escalonadas em um domínio periódico.

    Cada campo p, u e v possui forma (nx, ny). Os pares retornados em
    ``p``, ``u`` e ``v`` indicam os vetores de coordenadas de seus dois eixos.
    """
    lx = float(lx)
    ly = float(ly)
    if not np.isfinite(lx) or not np.isfinite(ly) or lx <= 0 or ly <= 0:
        raise ValueError("Os comprimentos do domínio devem ser positivos e finitos.")
    if any(not isinstance(n, (int, np.integer)) or n < 3 for n in (nx, ny)):
        raise ValueError("Nx e Ny devem ser inteiros maiores ou iguais a 3.")

    dx = lx / nx
    dy = ly / ny
    x_primary = np.arange(nx, dtype=np.float64) * dx
    y_primary = np.arange(ny, dtype=np.float64) * dy
    x_secondary = (np.arange(nx, dtype=np.float64) + 0.5) * dx
    y_secondary = (np.arange(ny, dtype=np.float64) + 0.5) * dy

    return {
        "lx": lx,
        "ly": ly,
        "nx": nx,
        "ny": ny,
        "dx": dx,
        "dy": dy,
        "x_primary": x_primary,
        "y_primary": y_primary,
        "x_secondary": x_secondary,
        "y_secondary": y_secondary,
        "p": (x_secondary, y_secondary),
        "u": (x_primary, y_secondary),
        "v": (x_secondary, y_primary),
    }


def periodic_index(index, n):
    """Retorna o índice equivalente no período de n posições distintas."""
    if not isinstance(n, (int, np.integer)) or n < 3:
        raise ValueError("O período deve ser um inteiro maior ou igual a 3.")
    if not isinstance(index, (int, np.integer)):
        raise ValueError("O índice periódico deve ser inteiro.")
    return index % n
