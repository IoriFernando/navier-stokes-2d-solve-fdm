import numpy as np

from src.python.thomas import Thomas


def validar_thomas_periodico():
    """Valida um sistema cíclico com solução conhecida, NumPy e resíduo."""
    a = np.array([-1.0, -1.0, -1.0, -1.0])
    b = np.array([4.0, 4.0, 4.0, 4.0])
    c = np.array([-1.0, -1.0, -1.0, -1.0])
    x_real = np.array([1.0, 2.0, 3.0, 4.0])

    matriz = np.diag(b) + np.diag(a[1:], k=-1) + np.diag(c[:-1], k=1)
    matriz[0, -1] = a[0]
    matriz[-1, 0] = c[-1]
    d = matriz @ x_real

    x_ciclico = Thomas.cyclic_thomas(a, b, c, d)
    x_numpy = np.linalg.solve(matriz, d)

    erro_absoluto = np.linalg.norm(x_ciclico - x_real)
    erro_relativo = erro_absoluto / np.linalg.norm(x_real)
    residuo = np.linalg.norm(matriz @ x_ciclico - d)
    diferenca_numpy = np.linalg.norm(x_ciclico - x_numpy)

    tolerancia = 1e-12
    metricas = (erro_absoluto, erro_relativo, residuo, diferenca_numpy)
    if not all(np.isfinite(valor) and valor <= tolerancia for valor in metricas):
        raise AssertionError("A validação do Thomas periódico falhou.")

    print("Lado direito:", d)
    print("Solução conhecida:", x_real)
    print("Solução do Thomas periódico:", x_ciclico)
    print("Solução do NumPy:", x_numpy)
    print("Norma do erro absoluto:", erro_absoluto)
    print("Erro relativo:", erro_relativo)
    print("Norma do resíduo:", residuo)
    print("Diferença Thomas periódico x NumPy:", diferenca_numpy)


if __name__ == "__main__":
    validar_thomas_periodico()
