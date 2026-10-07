import numpy as np


def thomas(a, b, c, d, tol=1e-12):
    """Resolve um sistema linear tridiagonal pelo algoritmo de Thomas."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    c = np.asarray(c, dtype=float)
    d = np.asarray(d, dtype=float)

    if any(vetor.ndim != 1 for vetor in (a, b, c, d)):
        raise ValueError("As diagonais e o vetor independente devem ser unidimensionais.")

    n = len(b)
    if n == 0:
        raise ValueError("O sistema tridiagonal deve possuir pelo menos uma equação.")

    if tol <= 0:
        raise ValueError("A tolerância deve ser positiva.")

    if len(a) != n - 1 or len(c) != n - 1 or len(d) != n:
        raise ValueError("Dimensões incompatíveis para um sistema tridiagonal.")

    b_mod = b.copy()
    d_mod = d.copy()
    x = np.zeros(n, dtype=float)

    for i in range(1, n):
        if abs(b_mod[i - 1]) < tol:
            raise ZeroDivisionError("Pivô nulo ou muito próximo de zero.")

        m = a[i - 1] / b_mod[i - 1]
        b_mod[i] = b[i] - m * c[i-1]
        d_mod[i] = d[i] - m * d_mod[i-1]

    if abs(b_mod[n - 1]) < tol:
        raise ZeroDivisionError("Pivô final nulo ou muito próximo de zero.")

    x[n - 1] = d_mod[n - 1] / b_mod[n - 1]

    for i in range(n - 2, -1, -1):
        x[i] = (d_mod[i] - c[i] * x[i + 1]) / b_mod[i]

    return x
