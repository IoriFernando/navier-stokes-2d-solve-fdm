import unittest
from unittest.mock import patch

import numpy as np

from src.python.grid import create_grid
from src.python.operators import laplacian
from src.python.poisson_fft import prepare_poisson_fft, solve_poisson_fft


class TestPoissonFFTPreparation(unittest.TestCase):
    def test_autovalores_periodicos_nos_dois_eixos(self):
        nx, ny, dx, dy = 7, 4, 0.3, 0.75
        prepared = prepare_poisson_fft(nx, ny, dx, dy)
        kx = 2 * (np.cos(2 * np.pi * np.arange(nx) / nx) - 1) / dx**2
        ky = 2 * (np.cos(2 * np.pi * np.arange(ny) / ny) - 1) / dy**2
        eigenvalues = prepared.eigenvalues
        self.assertFalse(eigenvalues.flags.writeable)

        self.assertEqual(prepared.shape, (nx, ny))
        self.assertEqual((prepared.dx, prepared.dy), (dx, dy))
        self.assertEqual(eigenvalues.dtype, np.dtype(np.float64))
        np.testing.assert_allclose(eigenvalues, kx[:, None] + ky[None, :], rtol=0, atol=1e-12)
        np.testing.assert_allclose(eigenvalues[0, 0], 0.0, rtol=0, atol=1e-15)
        self.assertTrue(np.all(eigenvalues[1:, :] < 0.0))
        self.assertTrue(np.all(eigenvalues[0, 1:] < 0.0))

    def test_parametros_de_malha_invalidos(self):
        for nx, ny in ((2, 4), (4, 2), (3.5, 4)):
            with self.subTest(nx=nx, ny=ny):
                with self.assertRaisesRegex(ValueError, "inteiros maiores ou iguais a 3"):
                    prepare_poisson_fft(nx, ny, 0.3, 0.5)
        for dx, dy in ((0.0, 0.5), (0.3, -0.5), (np.inf, 0.5), (0.3, 1j), (0.3, [0.5])):
            with self.subTest(dx=dx, dy=dy):
                with self.assertRaisesRegex(ValueError, "espaçamentos"):
                    prepare_poisson_fft(4, 3, dx, dy)
        for dx, dy in ((1e-200, 0.5), (0.3, 1e200)):
            with self.subTest(dx=dx, dy=dy):
                with self.assertRaisesRegex(ValueError, "autovalores"):
                    prepare_poisson_fft(4, 3, dx, dy)


class TestPoissonFFTSolve(unittest.TestCase):
    def test_campos_manufaturados_em_malhas_retangulares(self):
        for nx, ny in ((11, 8), (8, 13)):
            grid = create_grid(2.3, 1.7, nx, ny)
            prepared = prepare_poisson_fft(nx, ny, grid["dx"], grid["dy"])
            eigenvalues = prepared.eigenvalues.copy()
            x, y = grid["p"]
            x_mode = np.sin(2 * np.pi * x[:, None] / grid["lx"])
            y_mode = np.cos(2 * np.pi * y / grid["ly"])
            fields = {
                "nulo": np.zeros(prepared.shape),
                "x": np.broadcast_to(x_mode, prepared.shape),
                "y": np.broadcast_to(y_mode, prepared.shape),
                "xy": x_mode * y_mode,
                "misto": 2.0 + x_mode + 0.5 * y_mode + x_mode * y_mode,
            }
            for name, field in fields.items():
                with self.subTest(nx=nx, ny=ny, field=name):
                    exact = field - np.mean(field)
                    rhs = laplacian(field, grid)
                    original = rhs.copy()
                    result = solve_poisson_fft(rhs, prepared)
                    self.assertEqual(result.shape, prepared.shape)
                    self.assertEqual(result.dtype, np.dtype(np.float64))
                    np.testing.assert_allclose(result, exact, rtol=0, atol=1e-12)
                    self.assertLessEqual(abs(np.mean(result)), 1e-12)
                    residual = np.max(np.abs(laplacian(result, grid) - rhs))
                    self.assertLessEqual(residual, 1e-12 * np.max(np.abs(rhs)))
                    np.testing.assert_array_equal(rhs, original)
            np.testing.assert_array_equal(prepared.eigenvalues, eigenvalues)

    def test_comparacao_com_sistema_denso_de_media_nula(self):
        nx, ny, dx, dy = 4, 3, 0.35, 0.7
        prepared = prepare_poisson_fft(nx, ny, dx, dy)
        ix, iy = np.eye(nx), np.eye(ny)
        dxx = (np.roll(ix, 1, axis=0) + np.roll(ix, -1, axis=0) - 2 * ix) / dx**2
        dyy = (np.roll(iy, 1, axis=0) + np.roll(iy, -1, axis=0) - 2 * iy) / dy**2
        matrix = np.kron(dxx, iy) + np.kron(ix, dyy)
        rhs = 2 * np.arange(nx * ny) - (nx * ny - 1)
        system = matrix.copy()
        constrained_rhs = rhs.copy()
        system[0] = 1.0
        constrained_rhs[0] = 0.0
        reference = np.linalg.solve(system, constrained_rhs)

        result = solve_poisson_fft(rhs.reshape(nx, ny), prepared).ravel()
        np.testing.assert_allclose(result, reference, rtol=0, atol=1e-12)
        np.testing.assert_allclose(matrix @ result, rhs, rtol=0, atol=1e-12)

    def test_remove_media_residual_sem_perder_os_modos_em_x_e_y(self):
        grid = create_grid(2.0, 1.5, 8, 6)
        prepared = prepare_poisson_fft(8, 6, grid["dx"], grid["dy"])
        exact = (-1.0)**np.arange(8)[:, None] + 0.5 * (-1.0)**np.arange(6)
        rhs = laplacian(exact, grid)
        bias = 32 * np.finfo(np.float64).eps * np.max(np.abs(rhs))
        rhs = rhs + bias
        original = rhs.copy()

        result = solve_poisson_fft(rhs, prepared)
        result_rhs = laplacian(result, grid)
        effective_rhs = original - np.mean(original)
        np.testing.assert_allclose(result, exact, rtol=0, atol=1e-12)
        self.assertLessEqual(np.max(np.abs(result_rhs - effective_rhs)), 0.25 * bias)
        self.assertAlmostEqual(np.max(np.abs(result_rhs - original)) / bias, 1.0, delta=0.25)
        np.testing.assert_array_equal(rhs, original)

    def test_rejeita_media_incompativel_antes_da_fft2(self):
        prepared = prepare_poisson_fft(4, 5, 0.3, 0.5)
        for value in (1.0, -1e-100, np.finfo(np.float64).smallest_subnormal):
            with self.subTest(value=value):
                rhs = np.full(prepared.shape, value)
                with patch("src.python.poisson_fft.np.fft.fft2", side_effect=AssertionError("FFT2")):
                    with self.assertRaisesRegex(ValueError, "incompatível.*Média global"):
                        solve_poisson_fft(rhs, prepared)

    def test_autovalores_subnormais_com_solucao_representavel(self):
        prepared = prepare_poisson_fft(4, 4, 1e155, 1e155)
        exact = np.broadcast_to([0.0, 1.0, 0.0, -1.0], prepared.shape)
        result = solve_poisson_fft(-2e-310 * exact, prepared)
        np.testing.assert_allclose(result, exact, rtol=0, atol=1e-12)

    def test_rejeita_parte_imaginaria_significativa(self):
        prepared = prepare_poisson_fft(4, 5, 0.3, 0.5)
        ifft2 = np.fft.ifft2

        def break_conjugate_symmetry(spectrum):
            spectrum[0, 1] += 1j
            return ifft2(spectrum)

        with patch("src.python.poisson_fft.np.fft.ifft2", side_effect=break_conjugate_symmetry):
            with self.assertRaisesRegex(FloatingPointError, "parte imaginária"):
                solve_poisson_fft(np.zeros(prepared.shape), prepared)

    def test_rhs_e_preparacao_invalidos(self):
        prepared = prepare_poisson_fft(4, 5, 0.3, 0.5)
        rhs = np.zeros(prepared.shape)
        with self.assertRaisesRegex(ValueError, "prepare_poisson_fft"):
            solve_poisson_fft(rhs, ())
        with self.assertRaisesRegex(ValueError, "forma"):
            solve_poisson_fft(rhs.T, prepared)
        with self.assertRaisesRegex(ValueError, "reais numéricos"):
            solve_poisson_fft(rhs.astype(np.complex128), prepared)
        for value in (np.nan, np.inf):
            with self.subTest(value=value):
                rhs[0, 0] = value
                with self.assertRaisesRegex(ValueError, "finito"):
                    solve_poisson_fft(rhs, prepared)

    def test_detecta_estouro_da_fft2_com_rhs_finito(self):
        prepared = prepare_poisson_fft(4, 5, 0.3, 0.5)
        rhs = np.full(prepared.shape, np.finfo(np.float64).max)
        rhs[2:] *= -1
        with self.assertRaises(FloatingPointError):
            solve_poisson_fft(rhs, prepared)


if __name__ == "__main__":
    unittest.main()
