"""Validação de uma matriz cíclica preparada com dois lados direitos."""

import numpy as np

from src.python.thomas import Thomas


def validar_thomas_periodico_preparado():
    a = [-0.25, -1.0, -0.75, -0.5]
    b = [4.0, 5.0, 4.5, 6.0]
    c = [-0.5, -0.75, -1.0, -0.5]
    matriz = np.array([
        [4.0, -0.5, 0.0, -0.25],
        [-1.0, 5.0, -0.75, 0.0],
        [0.0, -0.75, 4.5, -1.0],
        [-0.5, 0.0, -0.5, 6.0],
    ])
    solucoes = ([1.0, 2.0, 3.0, 4.0], [-1.0, 0.5, 2.0, -3.0])
    preparado = Thomas.prepare_cyclic_thomas(a, b, c)

    print("caso erro_absoluto erro_relativo diferenca_numpy residuo")
    for caso, x_real in enumerate(solucoes, start=1):
        d = matriz @ x_real
        x = Thomas.solve_cyclic_thomas(preparado, d)
        erro = np.linalg.norm(x - x_real)
        relativo = erro / np.linalg.norm(x_real)
        diferenca_numpy = np.linalg.norm(x - np.linalg.solve(matriz, d))
        residuo = np.linalg.norm(matriz @ x - d)
        metricas = (erro, relativo, diferenca_numpy, residuo)
        print(caso, *(f"{valor:.12e}" for valor in metricas))

        if not all(np.isfinite(valor) and valor <= 1e-12 for valor in metricas):
            raise AssertionError(f"O caso {caso} excedeu a tolerância de validação.")


if __name__ == "__main__":
    validar_thomas_periodico_preparado()
