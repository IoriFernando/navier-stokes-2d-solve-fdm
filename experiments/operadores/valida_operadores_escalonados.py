"""Registra erros dos operadores escalonados periódicos da etapa 3.3."""

import numpy as np

from src.python.grid import create_grid
from src.python.operators import divergence, laplacian, pressure_gradient, vorticity


def main():
    errors = {name: [] for name in ("gradient_x", "gradient_y", "divergence", "vorticity")}
    identity_errors = []
    for n in (16, 32, 64):
        grid = create_grid(1.0, 1.0, n, n)
        x_p, y_p = grid["p"]
        x_u, y_u = grid["u"]
        x_v, y_v = grid["v"]
        x_p, y_p = x_p[:, None], y_p[None, :]
        x_u, y_u = x_u[:, None], y_u[None, :]
        x_v, y_v = x_v[:, None], y_v[None, :]
        p = np.sin(2 * np.pi * x_p) * np.sin(2 * np.pi * y_p)
        u = np.sin(2 * np.pi * x_u) * np.sin(2 * np.pi * y_u)
        v = np.sin(2 * np.pi * x_v) * np.sin(2 * np.pi * y_v)
        gradient_x, gradient_y = pressure_gradient(p, grid)
        vertex_x = grid["x_primary"][:, None]
        vertex_y = grid["y_primary"][None, :]

        exact = {
            "gradient_x": 2 * np.pi * np.cos(2 * np.pi * x_u) * np.sin(2 * np.pi * y_u),
            "gradient_y": 2 * np.pi * np.sin(2 * np.pi * x_v) * np.cos(2 * np.pi * y_v),
            "divergence": 2 * np.pi * np.cos(2 * np.pi * x_p) * np.sin(2 * np.pi * y_p)
            + 2 * np.pi * np.sin(2 * np.pi * x_p) * np.cos(2 * np.pi * y_p),
            "vorticity": 2 * np.pi * np.cos(2 * np.pi * vertex_x) * np.sin(2 * np.pi * vertex_y)
            - 2 * np.pi * np.sin(2 * np.pi * vertex_x) * np.cos(2 * np.pi * vertex_y),
        }
        results = {
            "gradient_x": gradient_x,
            "gradient_y": gradient_y,
            "divergence": divergence(u, v, grid),
            "vorticity": vorticity(u, v, grid),
        }
        for name, result in results.items():
            error = result - exact[name]
            errors[name].append((np.sqrt(np.mean(error**2)), np.max(np.abs(error))))
        identity_errors.append(
            np.max(np.abs(divergence(gradient_x, gradient_y, grid) - laplacian(p, grid)))
        )

    print("operador norma E16 E32 E64 ordem_32_64")
    for name, norms in errors.items():
        for norm_index, norm_name in enumerate(("RMS", "Linf")):
            values = [pair[norm_index] for pair in norms]
            order = np.log2(values[1] / values[2])
            print(
                f"{name} {norm_name} {values[0]:.9e} {values[1]:.9e} "
                f"{values[2]:.9e} {order:.6f}"
            )
    print("identidade_max E16 E32 E64")
    print(" ".join(f"{value:.9e}" for value in identity_errors))


if __name__ == "__main__":
    main()
