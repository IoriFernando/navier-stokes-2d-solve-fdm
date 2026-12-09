"""Mede convergência e conservação do operador convectivo da microetapa 8.4."""

from math import fsum

import numpy as np

from src.python.convection import convective_terms
from src.python.grid import create_grid


def _refinamentos():
    """Gera campos nas faces, erros L2 e ordens para cada malha."""
    anterior = None
    for nx, ny in ((16, 32), (32, 64), (64, 128), (128, 256)):
        grid = create_grid(2 * np.pi, 2 * np.pi, nx, ny)
        x_u, y_u = grid["u"]
        x_v, y_v = grid["v"]
        x_u, x_v = x_u[:, None], x_v[:, None]
        u = np.sin(x_u) * np.cos(y_u)
        v = -np.cos(x_v) * np.sin(y_v)

        hu, hv = convective_terms(u, v, grid)
        hu_exato = -np.sin(x_u) * np.cos(x_u)
        hv_exato = -np.sin(y_v) * np.cos(y_v)
        area_celula = grid["dx"] * grid["dy"]
        erros = np.sqrt(area_celula * np.array([
            np.sum((hu - hu_exato)**2), np.sum((hv - hv_exato)**2),
        ]))
        ordens = np.log2(anterior / erros) if anterior is not None else None
        yield grid, (hu, hv), (hu_exato, hv_exato), erros, ordens
        anterior = erros


def convergencia():
    """Gera os erros L2 e as ordens observadas nas posições das faces."""
    for grid, _, _, erros, ordens in _refinamentos():
        yield grid["nx"], grid["ny"], erros, ordens


def conservacao():
    """Gera os resíduos de conservação e os limites de arredondamento."""
    rng = np.random.default_rng(2026)
    eps = np.finfo(np.float64).eps
    for lx, ly, nx, ny in ((2.3, 1.7, 13, 9), (1.7, 3.2, 8, 15)):
        grid = create_grid(lx, ly, nx, ny)
        dx, dy = grid["dx"], grid["dy"]
        u, v = rng.uniform(-1.0, 1.0, size=(2, nx, ny))
        hu, hv = convective_terms(u, v, grid)
        residuos = dx * dy * np.array([abs(fsum(hu.flat)), abs(fsum(hv.flat))])

        max_u = np.max(np.abs(u))
        max_v = np.max(np.abs(v))
        escalas = np.array([max_u**2 / dx + max_u * max_v / dy,
                            max_u * max_v / dx + max_v**2 / dy])
        limites = 32 * eps * lx * ly * escalas
        yield nx, ny, residuos, limites


def main():
    from experiments.operadores.visualiza_conveccao import gerar_figuras

    print("Nx Ny L2_Hu L2_Hv ordem_Hu ordem_Hv")
    refinamentos = []
    for grid, numerico, exato, erros, ordens in _refinamentos():
        nx, ny = grid["nx"], grid["ny"]
        refinamentos.append((nx, ny, max(grid["dx"], grid["dy"]), erros))
        ordem_texto = "- -" if ordens is None else f"{ordens[0]:.8f} {ordens[1]:.8f}"
        print(f"{nx} {ny} {erros[0]:.9e} {erros[1]:.9e} {ordem_texto}")

    print("Nx Ny residuo_Hu residuo_Hv limite_Hu limite_Hv")
    balancos = list(conservacao())
    for nx, ny, residuos, limites in balancos:
        print(f"{nx} {ny} {residuos[0]:.9e} {residuos[1]:.9e} {limites[0]:.9e} {limites[1]:.9e}")

    # Os campos do último refinamento alimentam a comparação espacial.
    gerar_figuras(refinamentos, grid, numerico, exato, balancos)


if __name__ == "__main__":
    main()
