"""Operadores escalares em uma malha periódica de forma (Nx, Ny).

O eixo 0 representa x e o eixo 1 representa y, como em grid.py.
"""

import numpy as np

from src.python.grid import _real_field


def _scalar_field(field, grid):
    """Exige um campo 2D da malha e usa precisão dupla nos cálculos."""
    field = _real_field(field)
    if field.ndim != 2 or field.shape != (grid["nx"], grid["ny"]):
        raise ValueError("O campo escalar deve ter forma (Nx, Ny) da malha.")
    if not np.isfinite(field).all():
        raise ValueError("O campo escalar deve conter apenas valores finitos.")
    return field


def derivative_x(field, grid):
    """Calcula (f[i+1,j] - f[i-1,j]) / (2*dx) na posição de f."""
    field = _scalar_field(field, grid)
    # No eixo x, roll(-1) traz o vizinho i+1 e roll(1) traz i-1.
    # O deslocamento retorna à outra borda automaticamente.
    return (
        np.roll(field, -1, axis=0) - np.roll(field, 1, axis=0)
    ) / (2 * grid["dx"])


def derivative_y(field, grid):
    """Calcula (f[i,j+1] - f[i,j-1]) / (2*dy) na posição de f."""
    field = _scalar_field(field, grid)
    # Aqui o deslocamento ocorre no eixo 1, que corresponde à direção y.
    return (
        np.roll(field, -1, axis=1) - np.roll(field, 1, axis=1)
    ) / (2 * grid["dy"])


def laplacian(field, grid):
    """Soma as segundas derivadas em x e y no ponto do campo original."""
    field = _scalar_field(field, grid)
    # Cada segunda diferença usa o ponto central e os dois vizinhos do eixo.
    # As duas direções juntas formam o estêncil periódico de cinco pontos.
    # Dividir duas vezes evita formar um quadrado fora da faixa de float64.
    dx, dy = grid["dx"], grid["dy"]
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        second_x = (
            np.roll(field, -1, axis=0) - 2 * field + np.roll(field, 1, axis=0)
        ) / dx / dx
        second_y = (
            np.roll(field, -1, axis=1) - 2 * field + np.roll(field, 1, axis=1)
        ) / dy / dy
        return second_x + second_y


def pressure_gradient(p, grid):
    """Calcula o gradiente de p nos locais de u (x) e v (y)."""
    p = _scalar_field(p, grid)
    # A face i fica entre os centros i-1 e i; o mesmo vale em y.
    gradient_x = (p - np.roll(p, 1, axis=0)) / grid["dx"]
    gradient_y = (p - np.roll(p, 1, axis=1)) / grid["dy"]
    return gradient_x, gradient_y


def divergence(u, v, grid):
    """Calcula a divergência no centro usando velocidades nas faces."""
    u = _scalar_field(u, grid)
    v = _scalar_field(v, grid)
    # As faces i e i+1 delimitam o centro na direção x.
    difference_x = (np.roll(u, -1, axis=0) - u) / grid["dx"]
    difference_y = (np.roll(v, -1, axis=1) - v) / grid["dy"]
    return difference_x + difference_y


def vorticity(u, v, grid):
    """Calcula a vorticidade escalar nos vértices da malha."""
    u = _scalar_field(u, grid)
    v = _scalar_field(v, grid)
    # No vértice, dv/dx usa v dos dois lados; du/dy usa u abaixo e acima.
    difference_x = (v - np.roll(v, 1, axis=0)) / grid["dx"]
    difference_y = (u - np.roll(u, 1, axis=1)) / grid["dy"]
    return difference_x - difference_y
