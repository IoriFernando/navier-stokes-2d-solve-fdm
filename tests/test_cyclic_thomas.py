import unittest

import numpy as np

from src.python.thomas import Thomas


class TestCyclicThomas(unittest.TestCase):
    def test_lote_complexo_com_coeficientes_subnormais(self):
        escala = 1e-310
        vizinhos = np.full(3, -escala)
        diagonal = np.full(3, 4 * escala)
        preparado = Thomas.prepare_cyclic_thomas(vizinhos, diagonal, vizinhos)
        matriz = np.full((3, 3), -1.0)
        np.fill_diagonal(matriz, 4.0)
        esperado = np.array([[1 + 2j, 2 - 1j], [-2 + 1j, 3j], [2 + 4j, 0.5 - 1j]])
        rhs = escala * (matriz @ esperado)
        resultado = Thomas.solve_cyclic_thomas_batch(preparado, rhs)
        np.testing.assert_allclose(resultado, esperado, rtol=0, atol=1e-12)

    def test_diagonal_complexa_rejeitada_antes_da_conversao(self):
        vizinhos = np.ones(3)
        diagonal = np.full(3, 4 + 1j)
        with self.assertRaisesRegex(ValueError, "diagonais.*reais"):
            Thomas.cyclic_thomas(vizinhos, diagonal, vizinhos, [1.0] * 3)
        with self.assertRaisesRegex(ValueError, "diagonais.*reais"):
            Thomas.prepare_cyclic_thomas(vizinhos, diagonal, vizinhos)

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

    def test_rhs_complexo_direto_preparado_e_em_lote(self):
        a = np.array([-0.25, -1.0, -0.75])
        b = np.array([4.0, 5.0, 6.0])
        c = np.array([-0.5, -0.25, -1.0])
        matriz = np.diag(b) + np.diag(a[1:], k=-1) + np.diag(c[:-1], k=1)
        matriz[0, -1], matriz[-1, 0] = a[0], c[-1]
        esperado = np.array([[1 + 2j, -2 + 1j], [2 - 1j, 0.5 + 2j], [3 + 0.5j, 4 - 3j]])
        rhs = (matriz @ esperado).astype(np.complex64)
        original = rhs.copy()
        preparado = Thomas.prepare_cyclic_thomas(a, b, c)
        fatores, correcao, _ = preparado
        coeficientes = (*fatores, correcao)
        self.assertTrue(all(not coeficiente.flags.writeable for coeficiente in coeficientes))
        copias = [coeficiente.copy() for coeficiente in coeficientes]
        direto = np.column_stack([
            Thomas.cyclic_thomas(a, b, c, coluna.tolist()) for coluna in rhs.T
        ])
        individual = np.column_stack([
            Thomas.solve_cyclic_thomas(preparado, coluna) for coluna in rhs.T
        ])
        lote = Thomas.solve_cyclic_thomas_batch(preparado, rhs)
        referencia = np.linalg.solve(matriz, rhs)

        for metodo, resultado in (("direto", direto), ("individual", individual), ("lote", lote)):
            with self.subTest(metodo=metodo):
                erro = np.linalg.norm(resultado - esperado, axis=0)
                self.assertEqual(resultado.dtype, np.dtype(np.complex128))
                self.assertLessEqual(np.max(erro), 1e-12)
                self.assertLessEqual(np.max(erro / np.linalg.norm(esperado, axis=0)), 1e-12)
                self.assertLessEqual(np.max(np.linalg.norm(resultado - referencia, axis=0)), 1e-12)
                self.assertLessEqual(np.max(np.linalg.norm(matriz @ resultado - rhs, axis=0)), 1e-12)
        np.testing.assert_array_equal(rhs, original)
        for coeficiente, copia in zip(coeficientes, copias):
            np.testing.assert_array_equal(coeficiente, copia)

    def test_parte_imaginaria_nao_finita(self):
        a = c = [-1.0] * 3
        b = [4.0] * 3
        preparado = Thomas.prepare_cyclic_thomas(a, b, c)
        for invalido in (np.nan, np.inf):
            rhs = np.array([1 + 2j, complex(2, invalido), 3 - 1j])
            with self.subTest(invalido=invalido):
                with self.assertRaisesRegex(ValueError, "finitos"):
                    Thomas.cyclic_thomas(a, b, c, rhs)
                with self.assertRaisesRegex(ValueError, "finitos"):
                    Thomas.solve_cyclic_thomas(preparado, rhs)
                with self.assertRaisesRegex(ValueError, "finitos"):
                    Thomas.solve_cyclic_thomas_batch(preparado, rhs[:, None])

    def test_preparacao_reutilizada_com_dois_lados_direitos(self):
        a = np.array([-0.25, -1.0, -0.75])
        b = np.array([4.0, 5.0, 6.0])
        c = np.array([-0.5, -0.25, -1.0])
        matriz = np.array([
            [4.0, -0.5, -0.25],
            [-1.0, 5.0, -0.25],
            [-1.0, -0.75, 6.0],
        ])
        diagonais_originais = [diagonal.copy() for diagonal in (a, b, c)]
        prepared = Thomas.prepare_cyclic_thomas(a, b, c)

        for diagonal, original in zip((a, b, c), diagonais_originais):
            np.testing.assert_array_equal(diagonal, original)
            diagonal[:] = 0

        for x_real in (np.array([1.0, 2.0, 3.0]), np.array([-2.0, 0.5, 4.0])):
            with self.subTest(x_real=x_real):
                d = matriz @ x_real
                d_original = d.copy()
                x_ciclico = Thomas.solve_cyclic_thomas(prepared, d)
                x_numpy = np.linalg.solve(matriz, d_original)

                erro = np.linalg.norm(x_ciclico - x_real)
                self.assertLessEqual(erro, 1e-12)
                self.assertLessEqual(erro / np.linalg.norm(x_real), 1e-12)
                self.assertLessEqual(np.linalg.norm(x_ciclico - x_numpy), 1e-12)
                self.assertLessEqual(np.linalg.norm(matriz @ x_ciclico - d_original), 1e-12)
                np.testing.assert_array_equal(d, d_original)

    def test_preparacao_e_resolucao_com_dimensoes_invalidas(self):
        with self.assertRaisesRegex(ValueError, "Dimensões incompatíveis"):
            Thomas.prepare_cyclic_thomas([-1.0] * 3, [4.0] * 3, [-1.0] * 2)

        prepared = Thomas.prepare_cyclic_thomas([-1.0] * 3, [4.0] * 3, [-1.0] * 3)
        with self.assertRaisesRegex(ValueError, "unidimensional"):
            Thomas.solve_cyclic_thomas(prepared, [[1.0], [2.0], [3.0]])
        with self.assertRaisesRegex(ValueError, "Dimensões incompatíveis"):
            Thomas.solve_cyclic_thomas(prepared, [1.0, 2.0])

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


    def test_lote_em_escala_pequena_com_cantos_distintos(self):
        scale = 1e-160
        a = scale * np.array([-0.25, -1.0, -0.75])
        b = scale * np.array([4.0, 5.0, 6.0])
        c = scale * np.array([-0.5, -0.25, -1.0])
        matrix = np.diag(b) + np.diag(a[1:], -1) + np.diag(c[:-1], 1)
        matrix[0, -1], matrix[-1, 0] = a[0], c[-1]
        expected = np.array([[1.0, -2.0], [2.0, 0.5], [3.0, 4.0]])
        storage = np.zeros((3, 4))
        rhs = storage[:, ::2]
        rhs[:] = matrix @ expected
        original = rhs.copy()
        prepared = Thomas.prepare_cyclic_thomas(a, b, c)

        result = Thomas.solve_cyclic_thomas_batch(prepared, rhs)

        np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)
        np.testing.assert_allclose(result, np.linalg.solve(matrix, rhs), rtol=0, atol=1e-12)
        np.testing.assert_array_equal(rhs, original)

    def test_dados_nao_finitos_e_lote_invalido(self):
        a = [-1.0] * 3
        b = [4.0] * 3
        with self.assertRaisesRegex(ValueError, "finitos"):
            Thomas.prepare_cyclic_thomas(a, b, [-1.0, -1.0, np.inf])
        with self.assertRaisesRegex(ValueError, "finitos"):
            Thomas.cyclic_thomas(a, b, a, [0.0, np.nan, 0.0])
        prepared = Thomas.prepare_cyclic_thomas(a, b, a)
        with self.assertRaisesRegex(ValueError, "finitos"):
            Thomas.solve_cyclic_thomas(prepared, [0.0, np.nan, 0.0])
        with self.assertRaisesRegex(ValueError, "finitos"):
            Thomas.solve_cyclic_thomas_batch(prepared, [[0.0], [np.nan], [0.0]])
        with self.assertRaisesRegex(ValueError, "forma"):
            Thomas.solve_cyclic_thomas_batch(prepared, np.zeros((3, 0)))


if __name__ == "__main__":
    unittest.main()
