import numpy as np

from src.python.thomas import Thomas


def validar_thomas():
    """Valida o algoritmo com solução conhecida, NumPy e resíduo."""
    a = np.array([-1.0, -1.0, -1.0])
    b = np.array([4.0, 4.0, 4.0, 4.0])
    c = np.array([-1.0, -1.0, -1.0])
    x_real = np.array([1.0, 2.0, 3.0, 4.0])

    matriz = np.diag(b) + np.diag(a, k=-1) + np.diag(c, k=1)
    d = matriz @ x_real

    x_thomas = Thomas.thomas(a, b, c, d)
    x_numpy = np.linalg.solve(matriz, d)

    erro = np.linalg.norm(x_thomas - x_real)
    residuo = np.linalg.norm(matriz @ x_thomas - d)
    diferenca = np.linalg.norm(x_thomas - x_numpy)

    tolerancia = 1e-12
    if erro > tolerancia or residuo > tolerancia or diferenca > tolerancia:
        raise AssertionError("A validação do algoritmo de Thomas falhou.")

    print("Solução conhecida:", x_real)
    print("Solução de Thomas:", x_thomas)
    print("Solução do NumPy:", x_numpy)
    print("Norma do erro:", erro)
    print("Norma do resíduo:", residuo)
    print("Diferença Thomas x NumPy:", diferenca)


if __name__ == "__main__":
    validar_thomas()
