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

        # Verificação da lei de formação de matrizes tridimencionais
        if len(a) != n - 1 or len(c) != n - 1 or len(d) != n:
            raise ValueError("Dimensões incompatíveis para um sistema tridiagonal.")
        if not all(np.isfinite(vector).all() for vector in (a, b, c, d)):
            raise ValueError("As diagonais e o vetor independente devem ser finitos.")

        factors = Thomas._factor_tridiagonal(a, b.copy(), c)
        return Thomas._solve_tridiagonal(factors, d)

    @staticmethod
    def _factor_tridiagonal(a, b_mod, c):
        """Calcula os multiplicadores e atualiza a cópia da diagonal principal."""
        n = len(b_mod)
        # A escala de cada linha precede a eliminação e acompanha a escala
        # do sistema original, inclusive quando seus coeficientes são pequenos.
        row_scale = np.abs(b_mod)
        row_scale[1:] = np.maximum(row_scale[1:], np.abs(a))
        row_scale[:-1] = np.maximum(row_scale[:-1], np.abs(c))
        pivot_limit = 1e-12 * row_scale
        multipliers = np.empty(n - 1, dtype=float)
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            for i in range(1, n):
                if abs(b_mod[i - 1]) <= pivot_limit[i - 1]:
                    raise ZeroDivisionError("Pivô nulo ou pequeno para a escala da linha.")

                multipliers[i - 1] = a[i - 1] / b_mod[i - 1]
                b_mod[i] -= multipliers[i - 1] * c[i - 1]

        if abs(b_mod[-1]) <= pivot_limit[-1]:
            raise ZeroDivisionError("Pivô final nulo ou pequeno para a escala da linha.")

        return multipliers, b_mod, c

    @staticmethod
    def _solve_tridiagonal(factors, d):
        """Aplica as recorrências ao longo do primeiro eixo de d."""
        multipliers, pivots, c = factors
        x = d.copy()
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            for i in range(1, len(x)):
                x[i] -= multipliers[i - 1] * x[i - 1]

            x[-1] /= pivots[-1]
            for i in range(len(x) - 2, -1, -1):
                x[i] = (x[i] - c[i] * x[i + 1]) / pivots[i]

        return x

    @staticmethod
    def cyclic_thomas(a, b, c, d):
        """Resolve um sistema tridiagonal periódico por correção de posto um.

        Os vetores a, b, c e d têm n elementos; a[0] e c[-1] são os cantos.
        A decomposição requer uma matriz tridiagonal auxiliar resolúvel.
        """
        a, b, c, d = Thomas._cyclic_arrays(a, b, c, d)
        prepared = Thomas._prepare_cyclic_thomas(a, b, c)
        return Thomas._solve_prepared_cyclic(prepared, d)

    @staticmethod
    def prepare_cyclic_thomas(a, b, c):
        """Prepara uma matriz cíclica para resolver vários lados direitos.

        As três diagonais têm n elementos; a[0] e c[-1] são os cantos.
        O resultado corresponde à matriz no momento da preparação.
        """
        a, b, c = Thomas._cyclic_arrays(a, b, c)
        return Thomas._prepare_cyclic_thomas(a, b, c)

    @staticmethod
    def _cyclic_arrays(a, b, c, *right_hand_sides):
        vectors = tuple(
            np.asarray(vector, dtype=float) for vector in (a, b, c, *right_hand_sides)
        )
        if any(vector.ndim != 1 for vector in vectors):
            raise ValueError("As diagonais e o vetor independente devem ser unidimensionais.")

        n = len(vectors[1])
        if n < 3:
            raise ValueError("O sistema tridiagonal periódico deve possuir pelo menos três equações.")
        if any(len(vector) != n for vector in vectors):
            raise ValueError("Dimensões incompatíveis para um sistema tridiagonal periódico.")
        if not all(np.isfinite(vector).all() for vector in vectors):
            raise ValueError("As diagonais e o vetor independente devem ser finitos.")
        return vectors

    @staticmethod
    def _prepare_cyclic_thomas(a, b, c):
        b_mod = b.copy()
        with np.errstate(over="raise", invalid="raise"):
            b_mod[0] -= a[0]
            b_mod[-1] -= c[-1]

        v = np.zeros(len(b), dtype=float)
        v[0] = a[0]
        v[-1] = c[-1]

        factors = Thomas._factor_tridiagonal(a[1:], b_mod, c[:-1].copy())
        z = Thomas._solve_tridiagonal(factors, v)

        with np.errstate(over="raise", invalid="raise"):
            denominador = 1.0 + z[0] + z[-1]
        if abs(denominador) < 1e-12:
            raise ZeroDivisionError("Denominador da correção periódica nulo ou muito próximo de zero.")

        return factors, z, denominador

    @staticmethod
    def solve_cyclic_thomas(prepared, d):
        """Resolve a matriz preparada para um lado direito unidimensional."""
        d = np.asarray(d, dtype=float)
        if d.ndim != 1:
            raise ValueError("O vetor independente deve ser unidimensional.")
        if len(d) != len(prepared[1]):
            raise ValueError("Dimensões incompatíveis para um sistema tridiagonal periódico.")
        if not np.isfinite(d).all():
            raise ValueError("O vetor independente deve conter apenas valores finitos.")
        return Thomas._solve_prepared_cyclic(prepared, d)

    @staticmethod
    def solve_cyclic_thomas_batch(prepared, rhs):
        """Resolve um lote de lados direitos (n, m), um por coluna."""
        rhs = np.asarray(rhs, dtype=float)
        if rhs.ndim != 2 or rhs.shape[0] != len(prepared[1]) or rhs.shape[1] == 0:
            raise ValueError("O lote deve ter forma (n, m), com m positivo.")
        if not np.isfinite(rhs).all():
            raise ValueError("Os lados direitos devem conter apenas valores finitos.")
        return Thomas._solve_prepared_cyclic(prepared, rhs)

    @staticmethod
    def _solve_prepared_cyclic(prepared, d):
        factors, z, denominador = prepared
        y = Thomas._solve_tridiagonal(factors, d)
        if d.ndim == 2:
            z = z[:, None]
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            fator = (y[0] + y[-1]) / denominador
            return y - fator * z
