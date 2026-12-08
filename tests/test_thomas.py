import unittest

import numpy as np

from src.python.thomas import Thomas


class TestThomas(unittest.TestCase):
    def test_uma_equacao(self):
        solucao = Thomas.thomas([], [2.0], [], [6.0])
        np.testing.assert_allclose(solucao, [3.0], rtol=0, atol=1e-12)

    def test_rhs_complexo_com_pivo_subnormal(self):
        pivo = 1e-310
        rhs = np.array([1e-310 + 2e-310j])
        preparado = Thomas.prepare_thomas([], [pivo], [])
        for resultado in (Thomas.thomas([], [pivo], [], rhs), Thomas.solve_thomas(preparado, rhs)):
            np.testing.assert_allclose(resultado, [1 + 2j], rtol=0, atol=1e-12)

    def test_diagonal_complexa_rejeitada_antes_da_conversao(self):
        diagonal = np.array([np.complex128(2 + 1j)], dtype=object)
        with self.assertRaisesRegex(ValueError, "diagonais.*reais"):
            Thomas.thomas([], diagonal, [], [1.0])
        with self.assertRaisesRegex(ValueError, "diagonais.*reais"):
            Thomas.prepare_thomas([], diagonal, [])

    def test_rhs_complexo_direto_e_preparado(self):
        a = np.array([-1.0, -0.75])
        b = np.array([4.0, 5.0, 6.0])
        c = np.array([-0.5, -0.25])
        matriz = np.diag(b) + np.diag(a, k=-1) + np.diag(c, k=1)
        solucoes = (
            np.array([1 + 2j, -2 + 0.5j, 3 - 1j]),
            np.array([0.5 - 1j, 1 + 3j, -2 + 2j]),
        )
        rhs_completo = matriz @ solucoes[0]
        for rhs in (rhs_completo, rhs_completo.tolist(), rhs_completo.astype(object)):
            with self.subTest(tipo=type(rhs), dtype=getattr(rhs, "dtype", None)):
                resultado = Thomas.thomas(a, b, c, rhs)
                self.assertEqual(resultado.dtype, np.dtype(np.complex128))
                np.testing.assert_allclose(resultado, solucoes[0], rtol=0, atol=1e-12)

        diagonais_originais = [diagonal.copy() for diagonal in (a, b, c)]
        preparado = Thomas.prepare_thomas(a, b, c)
        self.assertTrue(all(not factor.flags.writeable for factor in preparado))
        for diagonal, original in zip((a, b, c), diagonais_originais):
            np.testing.assert_array_equal(diagonal, original)
            diagonal[:] = 0

        for esperado in solucoes:
            with self.subTest(esperado=esperado):
                rhs = (matriz @ esperado).astype(np.complex64)
                original = rhs.copy()
                resultado = Thomas.solve_thomas(preparado, rhs)
                erro = np.linalg.norm(resultado - esperado)
                self.assertEqual(resultado.dtype, np.dtype(np.complex128))
                self.assertLessEqual(erro, 1e-12)
                self.assertLessEqual(erro / np.linalg.norm(esperado), 1e-12)
                self.assertLessEqual(np.linalg.norm(resultado - np.linalg.solve(matriz, rhs)), 1e-12)
                self.assertLessEqual(np.linalg.norm(matriz @ resultado - rhs), 1e-12)
                np.testing.assert_array_equal(rhs, original)

    def test_rhs_inteiro_e_real_em_dupla_precisao(self):
        preparado = Thomas.prepare_thomas([], [2], [])
        for rhs in ([6], np.array([6], dtype=np.float32)):
            with self.subTest(rhs=rhs):
                resultados = (Thomas.thomas([], [2], [], rhs), Thomas.solve_thomas(preparado, rhs))
                for resultado in resultados:
                    self.assertEqual(resultado.dtype, np.dtype(np.float64))
                    np.testing.assert_allclose(resultado, [3.0], rtol=0, atol=1e-12)

    def test_preparacao_e_resolucao_invalidas(self):
        with self.assertRaisesRegex(ValueError, "pelo menos uma equação"):
            Thomas.prepare_thomas([], [], [])
        with self.assertRaisesRegex(ValueError, "Dimensões incompatíveis"):
            Thomas.prepare_thomas([], [4.0, 3.0], [1.0])
        with self.assertRaisesRegex(ValueError, "finitos"):
            Thomas.prepare_thomas([], [np.inf], [])

        preparado = Thomas.prepare_thomas([1.0], [4.0, 3.0], [1.0])
        with self.assertRaisesRegex(ValueError, "unidimensional"):
            Thomas.solve_thomas(preparado, [[1.0], [2.0]])
        with self.assertRaisesRegex(ValueError, "Dimensões incompatíveis"):
            Thomas.solve_thomas(preparado, [1.0])
        for invalido in (np.nan, np.inf):
            rhs = np.array([1 + 2j, complex(3, invalido)])
            with self.subTest(invalido=invalido):
                with self.assertRaisesRegex(ValueError, "finitos"):
                    Thomas.thomas([1.0], [4.0, 3.0], [1.0], rhs)
                with self.assertRaisesRegex(ValueError, "finitos"):
                    Thomas.solve_thomas(preparado, rhs)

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
