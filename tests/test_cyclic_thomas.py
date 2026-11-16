import unittest

import numpy as np

from src.python.thomas import Thomas


class TestCyclicThomas(unittest.TestCase):
    def test_solucao_conhecida_numpy_e_residuo(self):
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
        tolerancia = 1e-12

        self.assertLessEqual(np.linalg.norm(x_ciclico - x_real), tolerancia)
        self.assertLessEqual(
            np.linalg.norm(x_ciclico - x_real) / np.linalg.norm(x_real), tolerancia
        )
        self.assertLessEqual(np.linalg.norm(x_ciclico - x_numpy), tolerancia)
        self.assertLessEqual(np.linalg.norm(matriz @ x_ciclico - d), tolerancia)

    def test_tres_equacoes_com_cantos_diferentes(self):
        a = np.array([-0.25, -1.0, -1.0])
        b = np.array([4.0, 4.0, 4.0])
        c = np.array([-1.0, -1.0, -0.5])
        matriz = np.array([
            [4.0, -1.0, -0.25],
            [-1.0, 4.0, -1.0],
            [-0.5, -1.0, 4.0],
        ])
        x_real = np.array([1.0, 2.0, 3.0])

        x_ciclico = Thomas.cyclic_thomas(a, b, c, matriz @ x_real)

        np.testing.assert_allclose(x_ciclico, x_real, rtol=0, atol=1e-12)

    def test_dimensao_minima(self):
        with self.assertRaisesRegex(ValueError, "pelo menos três equações"):
            Thomas.cyclic_thomas([1.0, 1.0], [2.0, 2.0], [1.0, 1.0], [3.0, 3.0])

    def test_dimensoes_incompativeis(self):
        with self.assertRaisesRegex(ValueError, "Dimensões incompatíveis"):
            Thomas.cyclic_thomas([-1.0, -1.0], [4.0] * 3, [-1.0] * 3, [1.0] * 3)

    def test_denominador_nulo(self):
        with self.assertRaisesRegex(ZeroDivisionError, "Denominador da correção"):
            Thomas.cyclic_thomas([-1.0] * 3, [2.0] * 3, [-1.0] * 3, [0.0] * 3)

    def test_pivo_nulo_na_matriz_auxiliar(self):
        with self.assertRaisesRegex(ZeroDivisionError, "Pivô nulo"):
            Thomas.cyclic_thomas([4.0, -1.0, -1.0], [4.0] * 3, [-1.0] * 3, [1.0] * 3)


if __name__ == "__main__":
    unittest.main()
