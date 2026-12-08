import unittest

import numpy as np

from src.python.grid import create_grid
from src.python.operators import (
    derivative_x,
    derivative_y,
    divergence,
    laplacian,
    pressure_gradient,
    vorticity,
)


class TestScalarOperators(unittest.TestCase):
    def test_laplaciano_com_quadrado_do_espacamento_fora_da_faixa(self):
        grid = create_grid(4e155, 4e155, 4, 4)
        field = np.broadcast_to([0.0, 1.0, 0.0, -1.0], (4, 4))
        result = laplacian(field, grid)
        np.testing.assert_allclose(result / 1e-310, -2 * field, rtol=0, atol=1e-12)

    def test_rejeita_campos_complexos_e_nao_finitos(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        for value, error in ((1 + 1j, "reais"), (np.nan, "finitos"), (np.inf, "finitos")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, error):
                    laplacian(np.full((4, 3), value), grid)

    def test_campo_constante(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        field = np.full((4, 3), 7.0)

        for operator in (derivative_x, derivative_y, laplacian):
            with self.subTest(operator=operator.__name__):
                result = operator(field, grid)
                np.testing.assert_array_equal(result, np.zeros((4, 3)))
                self.assertEqual(result.dtype, np.float64)

    def test_periodicidade_e_direcao_dos_eixos(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        field = np.zeros((4, 3))
        field[0, 0] = 1.0

        expected_x = np.zeros((4, 3))
        expected_x[3, 0] = 1.0
        expected_x[1, 0] = -1.0
        expected_y = np.zeros((4, 3))
        expected_y[0, 2] = 0.5
        expected_y[0, 1] = -0.5
        expected_laplacian = np.zeros((4, 3))
        expected_laplacian[0, 0] = -10.0
        expected_laplacian[1, 0] = expected_laplacian[3, 0] = 4.0
        expected_laplacian[0, 1] = expected_laplacian[0, 2] = 1.0

        np.testing.assert_array_equal(derivative_x(field, grid), expected_x)
        np.testing.assert_array_equal(derivative_y(field, grid), expected_y)
        np.testing.assert_array_equal(laplacian(field, grid), expected_laplacian)

    def test_convergencia_em_posicoes_escalonadas(self):
        operators = (derivative_x, derivative_y, laplacian)
        for variable in ("p", "u", "v"):
            errors = {operator.__name__: [] for operator in operators}
            for n in (16, 32, 64):
                grid = create_grid(1.0, 1.0, n, n)
                x, y = grid[variable]
                x = x[:, None]
                y = y[None, :]
                field = np.sin(2 * np.pi * x) * np.sin(2 * np.pi * y)
                exact = (
                    2 * np.pi * np.cos(2 * np.pi * x) * np.sin(2 * np.pi * y),
                    2 * np.pi * np.sin(2 * np.pi * x) * np.cos(2 * np.pi * y),
                    -8 * np.pi**2 * field,
                )
                for operator, reference in zip(operators, exact):
                    error = operator(field, grid) - reference
                    rms = np.sqrt(np.mean(error**2))
                    maximum = np.max(np.abs(error))
                    errors[operator.__name__].append((rms, maximum))

            for operator_name, norms in errors.items():
                for norm_index in (0, 1):
                    values = [pair[norm_index] for pair in norms]
                    with self.subTest(variable=variable, operator=operator_name, norm=norm_index):
                        self.assertTrue(np.all(np.isfinite(values)))
                        self.assertGreater(values[-1], 0.0)
                        self.assertTrue(values[0] > values[1] > values[2])
                        self.assertGreaterEqual(np.log2(values[1] / values[2]), 1.8)

    def test_forma_incompativel(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        for shape in ((3, 4), (4, 3, 1), (12,)):
            for operator in (derivative_x, derivative_y, laplacian):
                with self.subTest(shape=shape, operator=operator.__name__):
                    with self.assertRaisesRegex(ValueError, "forma \\(Nx, Ny\\)"):
                        operator(np.zeros(shape), grid)


class TestStaggeredOperators(unittest.TestCase):
    def test_campos_constantes(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        p = np.full((4, 3), 7.0)
        u = np.full((4, 3), 4.0)
        v = np.full((4, 3), -2.0)

        gradient_x, gradient_y = pressure_gradient(p, grid)
        for result in (gradient_x, gradient_y, divergence(u, v, grid), vorticity(u, v, grid)):
            np.testing.assert_array_equal(result, np.zeros((4, 3)))
            self.assertEqual(result.dtype, np.float64)

    def test_bordas_periodicas_e_posicoes(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        p = np.zeros((4, 3))
        p[3, 2] = 1.0
        u = np.zeros((4, 3))
        v = np.zeros((4, 3))
        u[0, 0] = 1.0
        v[0, 0] = 2.0

        expected_gradient_x = np.zeros((4, 3))
        expected_gradient_x[0, 2] = -2.0
        expected_gradient_x[3, 2] = 2.0
        expected_gradient_y = np.zeros((4, 3))
        expected_gradient_y[3, 0] = -1.0
        expected_gradient_y[3, 2] = 1.0
        gradient_x, gradient_y = pressure_gradient(p, grid)
        np.testing.assert_array_equal(gradient_x, expected_gradient_x)
        np.testing.assert_array_equal(gradient_y, expected_gradient_y)

        expected_divergence = np.zeros((4, 3))
        expected_divergence[0, 0] = -4.0
        expected_divergence[3, 0] = 2.0
        expected_divergence[0, 2] = 2.0
        np.testing.assert_array_equal(divergence(u, v, grid), expected_divergence)

        expected_vorticity = np.zeros((4, 3))
        expected_vorticity[0, 0] = 3.0
        expected_vorticity[1, 0] = -4.0
        expected_vorticity[0, 1] = 1.0
        np.testing.assert_array_equal(vorticity(u, v, grid), expected_vorticity)

    def test_convergencia_analitica_e_identidade_discreta(self):
        errors = {name: [] for name in ("gradient_x", "gradient_y", "divergence", "vorticity")}
        for n in (16, 32, 64):
            grid = create_grid(1.0, 1.0, n, n)
            x_p, y_p = grid["p"]
            x_u, y_u = grid["u"]
            x_v, y_v = grid["v"]
            x_p, y_p = x_p[:, None], y_p[None, :]
            x_u, y_u = x_u[:, None], y_u[None, :]
            x_v, y_v = x_v[:, None], y_v[None, :]
            p = np.sin(2 * np.pi * x_p) * np.sin(2 * np.pi * y_p)
            u = np.sin(2 * np.pi * x_u) * np.sin(2 * np.pi * y_u)
            v = np.sin(2 * np.pi * x_v) * np.sin(2 * np.pi * y_v)
            gradient_x, gradient_y = pressure_gradient(p, grid)
            vertex_x = grid["x_primary"][:, None]
            vertex_y = grid["y_primary"][None, :]
            expected = {
                "gradient_x": 2 * np.pi * np.cos(2 * np.pi * x_u) * np.sin(2 * np.pi * y_u),
                "gradient_y": 2 * np.pi * np.sin(2 * np.pi * x_v) * np.cos(2 * np.pi * y_v),
                "divergence": 2 * np.pi * np.cos(2 * np.pi * x_p) * np.sin(2 * np.pi * y_p)
                + 2 * np.pi * np.sin(2 * np.pi * x_p) * np.cos(2 * np.pi * y_p),
                "vorticity": 2 * np.pi * np.cos(2 * np.pi * vertex_x) * np.sin(2 * np.pi * vertex_y)
                - 2 * np.pi * np.sin(2 * np.pi * vertex_x) * np.cos(2 * np.pi * vertex_y),
            }
            results = {
                "gradient_x": gradient_x,
                "gradient_y": gradient_y,
                "divergence": divergence(u, v, grid),
                "vorticity": vorticity(u, v, grid),
            }
            for name, result in results.items():
                error = result - expected[name]
                errors[name].append((np.sqrt(np.mean(error**2)), np.max(np.abs(error))))

            identity_error = np.max(np.abs(divergence(gradient_x, gradient_y, grid) - laplacian(p, grid)))
            self.assertLessEqual(identity_error, 1e-10)

        for name, norms in errors.items():
            for norm_index in (0, 1):
                values = [pair[norm_index] for pair in norms]
                with self.subTest(operator=name, norm=norm_index):
                    self.assertTrue(np.all(np.isfinite(values)))
                    self.assertGreater(values[-1], 0.0)
                    self.assertTrue(values[0] > values[1] > values[2])
                    self.assertGreaterEqual(np.log2(values[1] / values[2]), 1.8)

    def test_identidade_discreta_em_malha_retangular(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        p = np.arange(12, dtype=np.float64).reshape(4, 3)
        gradient_x, gradient_y = pressure_gradient(p, grid)

        np.testing.assert_allclose(
            divergence(gradient_x, gradient_y, grid), laplacian(p, grid),
            rtol=0, atol=1e-12,
        )

    def test_divergencia_periodica_em_malhas_retangulares(self):
        eps = np.finfo(np.float64).eps
        for lx, ly, nx, ny in ((2.3, 1.7, 13, 9), (1.7, 3.2, 8, 15)):
            with self.subTest(nx=nx, ny=ny):
                grid = create_grid(lx, ly, nx, ny)
                dx, dy = grid["dx"], grid["dy"]
                x_u, y_u = grid["u"]
                x_v, y_v = grid["v"]
                u = 1.25 + np.sin(2 * np.pi * x_u[:, None] / lx) * np.cos(4 * np.pi * y_u / ly)
                v = -0.75 + 0.5 * np.cos(4 * np.pi * x_v[:, None] / lx) * np.sin(2 * np.pi * y_v / ly)
                i_next = (np.arange(nx) + 1) % nx
                j_next = (np.arange(ny) + 1) % ny
                expected = (u[i_next, :] - u) / dx + (v[:, j_next] - v) / dy
                result = divergence(u, v, grid)

                scale = np.max(np.abs(u)) / dx + np.max(np.abs(v)) / dy
                np.testing.assert_allclose(result, expected, rtol=0, atol=8 * eps * scale)
                # A soma telescópica é nula em aritmética exata.
                self.assertLessEqual(abs(np.sum(result)), 32 * eps * result.size * scale)

    def test_formas_incompativeis(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        valid = np.zeros((4, 3))
        invalid = np.zeros((3, 4))
        for call in (
            lambda: pressure_gradient(invalid, grid),
            lambda: divergence(invalid, valid, grid),
            lambda: divergence(valid, invalid, grid),
            lambda: vorticity(invalid, valid, grid),
            lambda: vorticity(valid, invalid, grid),
        ):
            with self.assertRaisesRegex(ValueError, "forma \\(Nx, Ny\\)"):
                call()


if __name__ == "__main__":
    unittest.main()
