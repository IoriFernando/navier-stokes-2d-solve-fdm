import unittest

import numpy as np

from experiments.calor.valida_calor_implicit import caso_fatorado
from src.python.adi import prepare_adi, solve_adi
from src.python.grid import create_grid
from src.python.thomas import Thomas


class TestDirectionalSystems(unittest.TestCase):
    def test_sistemas_periodicos_em_malha_retangular(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        system_x, system_y = prepare_adi(grid, 0.5)
        matrix_x = np.array([
            [3.0, -1.0, 0.0, -1.0],
            [-1.0, 3.0, -1.0, 0.0],
            [0.0, -1.0, 3.0, -1.0],
            [-1.0, 0.0, -1.0, 3.0],
        ])
        matrix_y = np.array([
            [1.5, -0.25, -0.25],
            [-0.25, 1.5, -0.25],
            [-0.25, -0.25, 1.5],
        ])

        for direction, system, matrix in (
            ("x", system_x, matrix_x),
            ("y", system_y, matrix_y),
        ):
            for column, expected in enumerate(np.eye(len(matrix))):
                with self.subTest(direction=direction, column=column):
                    rhs = matrix[:, column]
                    result = Thomas.solve_cyclic_thomas(system, rhs)

                    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)
                    self.assertLessEqual(np.linalg.norm(matrix @ result - rhs), 1e-12)

    def test_passo_temporal_invalido(self):
        grid = create_grid(2.0, 3.0, 4, 3)

        for dt in (0.0, -0.5, np.inf, np.nan):
            with self.subTest(dt=dt):
                with self.assertRaisesRegex(ValueError, "passo temporal"):
                    prepare_adi(grid, dt)

    def test_espacamento_e_coeficientes_invalidos(self):
        grid = create_grid(2.0, 3.0, 4, 3)

        for dt in (np.finfo(np.float64).max, 3.5e307):
            with self.subTest(dt=dt):
                with self.assertRaisesRegex(ValueError, "coeficientes"):
                    prepare_adi(grid, dt)
        with self.assertRaisesRegex(ValueError, "espaçamento"):
            prepare_adi(dict(grid, dx=0.0), 0.5)


    def test_difusividade_invalida(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        for kappa in (-0.5, np.inf, np.nan):
            with self.subTest(kappa=kappa):
                with self.assertRaisesRegex(ValueError, "difusividade"):
                    prepare_adi(grid, 0.5, kappa=kappa)

    def test_coeficientes_representaveis_com_produto_extremo(self):
        grid = create_grid(4e200, 3e200, 4, 3)
        prepared = prepare_adi(grid, 1e200, kappa=1e200)
        rhs = np.arange(12, dtype=float).reshape(4, 3)
        unit_grid = create_grid(4.0, 3.0, 4, 3)
        expected = solve_adi(rhs, prepare_adi(unit_grid, 1.0))

        np.testing.assert_allclose(solve_adi(rhs, prepared), expected, rtol=0, atol=1e-12)


class TestAdiSolve(unittest.TestCase):
    def test_resolucao_fatorada_e_entrada_preservada(self):
        grid, dt, matrix, expected = caso_fatorado()
        rhs = (matrix @ expected.ravel(order="F")).reshape(expected.shape, order="F")
        rhs_original = rhs.copy()

        result = solve_adi(rhs, prepare_adi(grid, dt))

        self.assertEqual(result.shape, expected.shape)
        self.assertEqual(result.dtype, np.dtype(np.float64))
        np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)
        np.testing.assert_array_equal(rhs, rhs_original)

    def test_lado_direito_invalido(self):
        prepared = prepare_adi(create_grid(2.0, 3.0, 4, 3), 0.5)

        for rhs in (np.zeros(12), np.zeros((4, 0)), np.zeros((3, 4)), np.zeros((4, 2))):
            with self.subTest(shape=rhs.shape):
                with self.assertRaises(ValueError):
                    solve_adi(rhs, prepared)

        with self.assertRaisesRegex(ValueError, "reais"):
            solve_adi(np.full((4, 3), 1j), prepared)

        for value in (np.inf, np.nan):
            rhs = np.zeros((4, 3))
            rhs[0, 0] = value
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "finitos"):
                    solve_adi(rhs, prepared)


if __name__ == "__main__":
    unittest.main()
