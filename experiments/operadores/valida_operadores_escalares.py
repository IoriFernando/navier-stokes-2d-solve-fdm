"""Registra os erros dos operadores escalares periódicos da etapa 3.2."""

import numpy as np

from src.python.grid import create_grid
from src.python.operators import derivative_x, derivative_y, laplacian


def main():
    operators = (derivative_x, derivative_y, laplacian)
    print("variavel operador norma E16 E32 E64 ordem_32_64")
    for variable in ("p", "u", "v"):
        errors = {operator.__name__: [] for operator in operators}
        for n in (16, 32, 64):
            grid = create_grid(1.0, 1.0, n, n)
            x, y = grid[variable]
            x = x[:, None]
            y = y[None, :]
            field = np.sin(2 * np.pi * x) * np.sin(2 * np.pi * y)
            exact = (
                2 * np.pi * np.cos(2 * np.pi * x) * np.sin(2 * np.pi * y),
                2 * np.pi * np.sin(2 * np.pi * x) * np.cos(2 * np.pi * y),
                -8 * np.pi**2 * field,
            )
            for operator, reference in zip(operators, exact):
                error = operator(field, grid) - reference
                errors[operator.__name__].append(
                    (np.sqrt(np.mean(error**2)), np.max(np.abs(error)))
                )

        for operator_name, norms in errors.items():
            for norm_index, norm_name in enumerate(("RMS", "Linf")):
                values = [pair[norm_index] for pair in norms]
                order = np.log2(values[1] / values[2])
                print(
                    f"{variable} {operator_name} {norm_name} "
                    f"{values[0]:.9e} {values[1]:.9e} {values[2]:.9e} {order:.6f}"
                )


if __name__ == "__main__":
    main()
