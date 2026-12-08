"""Malha cartesiana uniforme e índices periódicos da etapa 3.1."""

import numpy as np


def create_grid(lx, ly, nx, ny):
    """Cria as coordenadas 1D das posições escalonadas em um domínio periódico.

    Cada campo p, u e v possui forma (nx, ny). Os pares retornados em
    ``p``, ``u`` e ``v`` indicam os vetores de coordenadas de seus dois eixos.
    """
    if any(np.ndim(length) != 0 or np.iscomplexobj(length) for length in (lx, ly)):
        raise ValueError("Os comprimentos do domínio devem ser escalares reais.")
    lx = float(lx)
    ly = float(ly)
    if not np.isfinite(lx) or not np.isfinite(ly) or lx <= 0 or ly <= 0:
        raise ValueError("Os comprimentos do domínio devem ser positivos e finitos.")
    if any(not isinstance(n, (int, np.integer)) or n < 3 for n in (nx, ny)):
        raise ValueError("Nx e Ny devem ser inteiros maiores ou iguais a 3.")

    dx = lx / nx
    dy = ly / ny
    if dx == 0.0 or dy == 0.0:
        raise ValueError("Os espaçamentos da malha devem ser positivos em precisão dupla.")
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


def _real_field(values):
    """Converte um campo físico para float64, rejeitando componentes complexas."""
    field = np.asarray(values)
    if np.iscomplexobj(field) or (
        field.dtype.kind == "O"
        and any(isinstance(value, (complex, np.complexfloating)) for value in field.flat)
    ):
        raise ValueError("O campo deve conter valores reais.")
    return field.astype(np.float64, copy=False)
