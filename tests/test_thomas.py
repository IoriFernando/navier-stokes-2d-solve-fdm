import unittest

import numpy as np

from src.python.thomas import Thomas


class TestThomas(unittest.TestCase):
    def test_uma_equacao(self):
        solucao = Thomas.thomas([], [2.0], [], [6.0])
        np.testing.assert_allclose(solucao, [3.0], rtol=0, atol=1e-12)

    def test_dimensoes_incompativeis(self):
        with self.assertRaisesRegex(ValueError, "Dimensões incompatíveis"):
            Thomas.thomas([1.0, 1.0], [2.0, 2.0], [1.0], [3.0, 3.0])

    def test_pivo_inicial_nulo(self):
        with self.assertRaisesRegex(ZeroDivisionError, "Pivô nulo"):
            Thomas.thomas([1.0], [0.0, 2.0], [1.0], [1.0, 1.0])

    def test_pivo_intermediario_nulo(self):
        with self.assertRaisesRegex(ZeroDivisionError, "Pivô nulo"):
            Thomas.thomas([1.0, 1.0], [1.0, 1.0, 2.0], [1.0, 1.0], [1.0, 1.0, 1.0])

    def test_pivo_final_nulo(self):
        with self.assertRaisesRegex(ZeroDivisionError, "Pivô final nulo"):
            Thomas.thomas([1.0], [1.0, 1.0], [1.0], [1.0, 1.0])


    def test_pivo_relativo_a_escala_do_sistema(self):
        np.testing.assert_allclose(Thomas.thomas([], [1e-13], [], [1e-13]), [1.0])
        expected = np.array([1.0, -2.0])
        for scale in (1e-200, 1e-13, 1e200):
            with self.subTest(scale=scale):
                result = Thomas.thomas(
                    [-scale], [4 * scale, 3 * scale], [-scale], [6 * scale, -7 * scale]
                )
                np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)

        with self.assertRaisesRegex(ZeroDivisionError, "escala da linha"):
            Thomas.thomas([1.0], [1e-14, 2.0], [1.0], [1.0, 2.0])

    def test_entradas_nao_finitas(self):
        for index in range(4):
            with self.subTest(index=index):
                vectors = [[-1.0], [4.0, 3.0], [-1.0], [1.0, 2.0]]
                vectors[index][0] = np.nan
                with self.assertRaisesRegex(ValueError, "finitos"):
                    Thomas.thomas(*vectors)


if __name__ == "__main__":
    unittest.main()
