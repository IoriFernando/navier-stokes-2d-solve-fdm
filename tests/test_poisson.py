import unittest
from unittest.mock import patch

import numpy as np

from src.python.grid import create_grid
from src.python.operators import laplacian
from src.python.poisson import prepare_poisson, solve_poisson
from src.python.thomas import Thomas


def _dense_periodic_difference(n, spacing):
    identity = np.eye(n)
    return (np.roll(identity, 1, axis=0) + np.roll(identity, -1, axis=0)
            - 2 * identity) / spacing**2


class TestPoissonPreparation(unittest.TestCase):
    def test_autovalores_do_laplaciano_periodico_em_x(self):
        for nx in (5, 6):
            with self.subTest(nx=nx):
                dx = 0.35
                prepared = prepare_poisson(nx, 4, dx, 0.6)
                dense_x = _dense_periodic_difference(nx, dx)
                modes = np.arange(nx)
                waves = np.exp(2j * np.pi * np.outer(modes, modes) / nx)

                self.assertEqual(prepared.shape, (nx, 4))
                self.assertEqual((prepared.dx, prepared.dy), (dx, 0.6))
                self.assertEqual(prepared.k.dtype, np.dtype(np.float64))
                np.testing.assert_allclose(prepared.k[0], 0.0, atol=1e-15)
                self.assertTrue(np.all(prepared.k[1:] < 0))
                np.testing.assert_allclose(prepared.k[1:], prepared.k[:0:-1], rtol=0, atol=1e-14)
                np.testing.assert_allclose(dense_x @ waves, waves * prepared.k, rtol=0, atol=1e-12)

    def test_fatoracoes_periodicas_contra_matrizes_densas(self):
        for nx, ny, dx, dy in ((5, 4, 0.25, 0.4), (6, 3, 0.4, 0.75), (7, 5, 0.6, 0.2)):
            prepared = prepare_poisson(nx, ny, dx, dy)
            identity = np.eye(ny)
            dense_y = _dense_periodic_difference(ny, dy)
            expected = (1 + 1j) * identity
            self.assertEqual(len(prepared.regular_systems), nx - 1)

            for m, system in enumerate(prepared.regular_systems, start=1):
                with self.subTest(nx=nx, ny=ny, m=m):
                    shift = 2 * (np.cos(2 * np.pi * m / nx) - 1) / dx**2
                    matrix = dense_y + shift * identity
                    rhs = matrix @ expected
                    result = Thomas.solve_cyclic_thomas_batch(system, rhs)
                    reference = np.linalg.solve(matrix, rhs)
                    np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)
                    np.testing.assert_allclose(result, reference, rtol=0, atol=1e-12)
                    residual = np.linalg.norm(matrix @ result - rhs, ord=np.inf)
                    self.assertLessEqual(residual / np.linalg.norm(rhs, ord=np.inf), 1e-12)

    def test_fatoracao_reduzida_do_modo_zero(self):
        for ny, dy in ((3, 0.75), (5, 0.4)):
            with self.subTest(ny=ny):
                prepared = prepare_poisson(6, ny, 0.4, dy)
                dense_y = _dense_periodic_difference(ny, dy)
                reduced = dense_y[1:, 1:]
                expected = (1 + 1j) * np.eye(ny - 1)
                rhs = dense_y[:, 1:] @ expected
                result = np.column_stack([
                    Thomas.solve_thomas(prepared.zero_mode_system, column)
                    for column in rhs[1:].T
                ])
                reference = np.linalg.solve(reduced, rhs[1:])
                np.testing.assert_allclose(result, expected, rtol=0, atol=1e-12)
                np.testing.assert_allclose(result, reference, rtol=0, atol=1e-12)
                # dense_y[:, 1:] inclui a equação da incógnita fixada.
                residual = np.linalg.norm(dense_y[:, 1:] @ result - rhs, ord=np.inf)
                self.assertLessEqual(residual / np.linalg.norm(rhs, ord=np.inf), 1e-12)

    def test_dimensoes_invalidas(self):
        for nx, ny in ((2, 3), (3, 2), (4.0, 3), (3, 5.0), (True, 3)):
            with self.subTest(nx=nx, ny=ny):
                with self.assertRaisesRegex(ValueError, "inteiros maiores ou iguais a 3"):
                    prepare_poisson(nx, ny, 0.2, 0.3)

    def test_espacamentos_invalidos(self):
        for value in (0.0, -0.5, np.nan, np.inf, 1 + 2j, [0.4], None):
            for dx, dy in ((value, 0.3), (0.2, value)):
                with self.subTest(dx=dx, dy=dy):
                    with self.assertRaisesRegex(ValueError, "espaçamentos"):
                        prepare_poisson(4, 3, dx, dy)

    def test_coeficientes_fora_da_faixa_da_precisao_dupla(self):
        for dx, dy in ((1e-200, 1), (1, 1e-200), (1e200, 1), (1, 1e200)):
            with self.subTest(dx=dx, dy=dy):
                with self.assertRaisesRegex(ValueError, "coeficientes de Poisson"):
                    prepare_poisson(4, 3, dx, dy)

    def test_malha_alongada_com_modos_regulares(self):
        nx, ny, dx, dy = 4, 16, 1.0, 1e-7
        grid = create_grid(nx * dx, ny * dy, nx, ny)
        prepared = prepare_poisson(nx, ny, dx, dy)
        self.assertFalse(prepared.k.flags.writeable)
        for factors, response, _ in prepared.regular_systems:
            self.assertTrue(all(not array.flags.writeable for array in (*factors, response)))
        x_mode = np.array([1.0, 1.0, -1.0, -1.0])[:, None]
        vertical_modes = (np.ones(ny), (-1.0)**np.arange(ny))
        eigenvalues = (-2.0, -2.0 - 4 / dy**2)
        for mode, eigenvalue in zip(vertical_modes, eigenvalues):
            with self.subTest(eigenvalue=eigenvalue):
                rhs = x_mode * mode
                result = solve_poisson(rhs, prepared)
                np.testing.assert_allclose(result * eigenvalue, rhs, rtol=0, atol=1e-12)
                np.testing.assert_allclose(laplacian(result, grid), rhs, rtol=0, atol=1e-12)


class TestPoissonSolve(unittest.TestCase):
    def test_rhs_nulo_em_precisao_dupla(self):
        prepared = prepare_poisson(6, 5, 0.4, 0.7)
        result = solve_poisson(np.zeros(prepared.shape, dtype=int), prepared)
        self.assertEqual(result.dtype, np.dtype(np.float64))
        np.testing.assert_allclose(result, 0.0, rtol=0, atol=1e-15)

    def test_campos_manufaturados_com_reutilizacao_da_preparacao(self):
        for nx, ny in ((15, 8), (12, 7)):
            grid = create_grid(2.3, 1.7, nx, ny)
            dx, dy = grid["dx"], grid["dy"]
            prepared = prepare_poisson(nx, ny, dx, dy)
            x, y = grid["p"]
            angle_x = 2 * np.pi * x[:, None] / grid["lx"]
            angle_y = 2 * np.pi * y / grid["ly"]
            fields = {
                "x": np.broadcast_to(np.sin(angle_x), prepared.shape),
                "xy": np.sin(angle_x) * np.cos(angle_y)
                + 0.3 * np.cos(2 * angle_x) * np.sin(angle_y),
                "misto": 2.0 + np.sin(angle_x) + 0.6 * np.sin(angle_y)
                + 0.3 * np.cos(2 * angle_x) * np.sin(angle_y),
            }
            if nx % 2 == 0:
                fields["nyquist"] = (-1.0)**np.arange(nx)[:, None] * np.cos(angle_y)

            factors = list(prepared.zero_mode_system)
            factors.extend(
                array
                for system in prepared.regular_systems
                for array in (*system[0], system[1])
            )
            copies = [array.copy() for array in factors]
            with patch.object(
                Thomas, "prepare_cyclic_thomas", side_effect=AssertionError("Refatoração")
            ), patch.object(
                Thomas, "prepare_thomas", side_effect=AssertionError("Refatoração do modo zero")
            ):
                for name, field in fields.items():
                    with self.subTest(nx=nx, ny=ny, field=name):
                        exact = field - np.mean(field)
                        rhs = laplacian(exact, grid)
                        original = rhs.copy()
                        result = solve_poisson(rhs, prepared)
                        self.assertEqual(result.shape, prepared.shape)
                        self.assertEqual(result.dtype, np.dtype(np.float64))
                        np.testing.assert_allclose(result, exact, rtol=0, atol=1e-12)
                        self.assertLessEqual(abs(np.mean(result)), 1e-12)
                        residual = np.max(np.abs(laplacian(result, grid) - original))
                        self.assertLessEqual(residual / np.max(np.abs(original)), 1e-12)
                        np.testing.assert_array_equal(rhs, original)

            for factor, original in zip(factors, copies):
                np.testing.assert_array_equal(factor, original)

    def test_resolve_solucao_que_varia_apenas_em_y(self):
        for nx, ny in ((6, 5), (5, 3)):
            grid = create_grid(2.3, 1.7, nx, ny)
            prepared = prepare_poisson(nx, ny, grid["dx"], grid["dy"])
            _, y = grid["p"]
            field = np.broadcast_to(np.sin(2 * np.pi * y / grid["ly"]), prepared.shape)
            exact = field - np.mean(field)
            rhs = laplacian(exact, grid)
            for amplitude in (1.0, 1e-100):
                with self.subTest(nx=nx, ny=ny, amplitude=amplitude):
                    result = solve_poisson(amplitude * rhs, prepared) / amplitude
                    np.testing.assert_allclose(result, exact, rtol=0, atol=1e-12)
                    self.assertLessEqual(abs(np.mean(result)), 1e-12)
                    residual = np.max(np.abs(laplacian(result, grid) - rhs))
                    self.assertLessEqual(residual / np.max(np.abs(rhs)), 1e-12)

    def test_remove_apenas_media_global_de_arredondamento(self):
        grid = create_grid(2.3, 1.7, 8, 6)
        prepared = prepare_poisson(8, 6, grid["dx"], grid["dy"])
        x_mode = (-1.0)**np.arange(8)[:, None]
        y_mode = (-1.0)**np.arange(6)
        exact = x_mode + 0.5 * y_mode
        rhs = laplacian(exact, grid)
        bias = 32 * np.finfo(np.float64).eps * np.max(np.abs(rhs))
        contaminated = rhs + bias
        original = contaminated.copy()

        result = solve_poisson(contaminated, prepared)
        np.testing.assert_allclose(result, exact, rtol=0, atol=1e-12)
        laplacian_result = laplacian(result, grid)
        corrected = original - np.mean(original)
        corrected_residual = np.max(np.abs(laplacian_result - corrected))
        original_residual = np.max(np.abs(laplacian_result - original))
        self.assertLessEqual(corrected_residual, 0.25 * bias)
        self.assertAlmostEqual(original_residual / bias, 1.0, delta=0.25)
        np.testing.assert_array_equal(contaminated, original)

    def test_rejeita_media_global_incompativel_antes_da_fft(self):
        prepared = prepare_poisson(6, 5, 0.4, 0.7)
        for amplitude in (1.0, -1e-100, np.finfo(np.float64).smallest_subnormal):
            with self.subTest(amplitude=amplitude):
                rhs = np.full(prepared.shape, amplitude)
                with patch("src.python.poisson.np.fft.fft", side_effect=AssertionError("FFT")):
                    with self.assertRaisesRegex(ValueError, "incompatível.*Média global"):
                        solve_poisson(rhs, prepared)

    def test_rejeita_parte_imaginaria_significativa_apos_ifft(self):
        prepared = prepare_poisson(6, 5, 0.4, 0.7)
        solve = Thomas.solve_cyclic_thomas

        def break_conjugate_symmetry(system, rhs):
            result = solve(system, rhs)
            if system is prepared.regular_systems[0]:
                result[0] += 1j
            return result

        with patch.object(Thomas, "solve_cyclic_thomas", side_effect=break_conjugate_symmetry):
            with self.assertRaisesRegex(FloatingPointError, "parte imaginária"):
                solve_poisson(np.zeros(prepared.shape), prepared)

    def test_rhs_e_preparacao_invalidos(self):
        prepared = prepare_poisson(6, 5, 0.4, 0.7)
        rhs = np.zeros(prepared.shape)
        with self.assertRaisesRegex(ValueError, "prepare_poisson"):
            solve_poisson(rhs, ())
        with self.assertRaisesRegex(ValueError, "forma"):
            solve_poisson(rhs.T, prepared)
        for dtype in (np.complex128, str):
            with self.subTest(dtype=dtype):
                with self.assertRaisesRegex(ValueError, "reais numéricos"):
                    solve_poisson(rhs.astype(dtype), prepared)
        for value in (np.nan, np.inf):
            with self.subTest(value=value):
                rhs[0, 0] = value
                with self.assertRaisesRegex(ValueError, "finito"):
                    solve_poisson(rhs, prepared)

    def test_detecta_estouro_da_fft_com_rhs_finito(self):
        prepared = prepare_poisson(6, 5, 0.4, 0.7)
        rhs = np.full(prepared.shape, np.finfo(np.float64).max)
        rhs[3:] *= -1
        with self.assertRaises(FloatingPointError):
            solve_poisson(rhs, prepared)


if __name__ == "__main__":
    unittest.main()
