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


if __name__ == "__main__":
    unittest.main()
