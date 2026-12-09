"""Termos convectivos conservativos na malha escalonada periódica."""

import numpy as np

from src.python.operators import _scalar_field


def convective_terms(u, v, grid):
    """Retorna (Hu, Hv) nas faces oeste e sul, sem alterar u ou v.

    Os campos têm forma (Nx, Ny), com x no eixo 0 e y no eixo 1.
    As diferenças de fluxos periódicos seguem Danaila et al., cap. 12,
    equações (12.31) e (12.32), com cálculos em float64.
    """
    if any(not isinstance(n, (int, np.integer)) or n < 3 for n in (grid["nx"], grid["ny"])):
        raise ValueError("Nx e Ny devem ser inteiros maiores ou iguais a 3.")

    dx, dy = grid["dx"], grid["dy"]
    if any(np.ndim(h) != 0 or np.iscomplexobj(h) for h in (dx, dy)):
        raise ValueError("Os espaçamentos da malha devem ser escalares reais.")
    try:
        dx, dy = float(dx), float(dy)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Os espaçamentos da malha devem ser positivos e finitos.") from exc
    if not (np.isfinite(dx) and np.isfinite(dy) and dx > 0.0 and dy > 0.0):
        raise ValueError("Os espaçamentos da malha devem ser positivos e finitos.")

    u = _scalar_field(u, grid)
    v = _scalar_field(v, grid)
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        # Fluxos normais no centro e fluxo misto no vértice sudoeste.
        fxx = (0.5 * (u + np.roll(u, -1, axis=0)))**2
        fyy = (0.5 * (v + np.roll(v, -1, axis=1)))**2
        u_vertex = 0.5 * (u + np.roll(u, 1, axis=1))
        v_vertex = 0.5 * (v + np.roll(v, 1, axis=0))
        fxy = u_vertex * v_vertex

        hu = -(
            (fxx - np.roll(fxx, 1, axis=0)) / dx
            + (np.roll(fxy, -1, axis=1) - fxy) / dy
        )
        hv = -(
            (np.roll(fxy, -1, axis=0) - fxy) / dx
            + (fyy - np.roll(fyy, 1, axis=1)) / dy
        )
    return hu, hv
