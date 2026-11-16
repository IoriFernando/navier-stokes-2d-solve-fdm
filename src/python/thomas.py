import numpy as np

class Thomas():
    @staticmethod
    def thomas(a, b, c, d):
        """
        Resolve um sistema linear tridiagonal pelo algoritmo de Thomas.

            Recebe: vetores das diagonais a,b e c e os valores independentes d
            Retorna: vetor x com os valores de resolução do sistema linear
        """

        # garante que o valor recebido é array e define o tipo como ponto flutuante.
        a = np.asarray(a, dtype=float)
        b = np.asarray(b, dtype=float)
        c = np.asarray(c, dtype=float)
        d = np.asarray(d, dtype=float)

        # Verificação de unidimencionalidade dos vetores
        if any(vetor.ndim != 1 for vetor in (a, b, c, d)):
            raise ValueError("As diagonais e o vetor independente devem ser unidimensionais.")

        n = len(b)
        if n == 0:
            raise ValueError("O sistema tridiagonal deve possuir pelo menos uma equação.")

        # Tolerância para evitar pivôs nulos
        tol = 1e-12

        # Verificação da lei de formação de matrizes tridimencionais
        if len(a) != n - 1 or len(c) != n - 1 or len(d) != n:
            raise ValueError("Dimensões incompatíveis para um sistema tridiagonal.")

        b_mod = b.copy()
        d_mod = d.copy()
        x = np.zeros(n, dtype=float) # Inicialização do vetor dos resultados

        # Eliminação pela frente
        for i in range(1, n):
            if abs(b_mod[i - 1]) < tol:
                raise ZeroDivisionError("Pivô nulo ou muito próximo de zero.")

            m = a[i - 1] / b_mod[i - 1]
            b_mod[i] = b[i] - m * c[i-1]
            d_mod[i] = d[i] - m * d_mod[i-1]

        if abs(b_mod[n - 1]) < tol:
            raise ZeroDivisionError("Pivô final nulo ou muito próximo de zero.")

        # Definição de Xn
        x[n - 1] = d_mod[n - 1] / b_mod[n - 1]

        # Eliminação por trás
        for i in range(n - 2, -1, -1):
            x[i] = (d_mod[i] - c[i] * x[i + 1]) / b_mod[i]

        return x

    @staticmethod
    def cyclic_thomas(a, b, c, d):
        """Resolve um sistema tridiagonal periódico por correção de posto um.

        Os vetores a, b, c e d têm n elementos; a[0] e c[-1] são os cantos.
        A decomposição requer uma matriz tridiagonal auxiliar resolúvel.
        """
        a = np.asarray(a, dtype=float)
        b = np.asarray(b, dtype=float)
        c = np.asarray(c, dtype=float)
        d = np.asarray(d, dtype=float)

        if any(vetor.ndim != 1 for vetor in (a, b, c, d)):
            raise ValueError("As diagonais e o vetor independente devem ser unidimensionais.")

        n = len(b)
        if n < 3:
            raise ValueError("O sistema tridiagonal periódico deve possuir pelo menos três equações.")
        if any(len(vetor) != n for vetor in (a, c, d)):
            raise ValueError("Dimensões incompatíveis para um sistema tridiagonal periódico.")

        b_mod = b.copy()
        b_mod[0] -= a[0]
        b_mod[-1] -= c[-1]

        v = np.zeros(n, dtype=float)
        v[0] = a[0]
        v[-1] = c[-1]

        y = Thomas.thomas(a[1:], b_mod, c[:-1], d)
        z = Thomas.thomas(a[1:], b_mod, c[:-1], v)

        denominador = 1.0 + z[0] + z[-1]
        if abs(denominador) < 1e-12:
            raise ZeroDivisionError("Denominador da correção periódica nulo ou muito próximo de zero.")

        fator = (y[0] + y[-1]) / denominador
        return y - fator * z
