"""Validação da projeção inicial independente do tempo."""

import unittest

import numpy as np

from src.python.grid import create_grid
from src.python.initial_conditions import kelvin_helmholtz, project_initial_velocity
from src.python.operators import divergence
from src.python.poisson_fft import prepare_poisson_fft


class TestInitialProjection(unittest.TestCase):
    def setUp(self):
        self.grid = create_grid(2.0, 1.0, 64, 64)
        self.prepared = prepare_poisson_fft(64, 64, self.grid["dx"], self.grid["dy"])

    def test_divergencia_original_igual_a_diferenca_discreta(self):
        for wavelength in (1.0, 0.5):
            with self.subTest(lambda_x=wavelength):
                u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.5, wavelength)
                expected = (np.roll(u, -1, axis=0) - u) / self.grid["dx"]
                np.testing.assert_array_equal(divergence(u, v, self.grid), expected)
                self.assertGreater(np.max(np.abs(expected)), 0.1)

    def test_divergencia_projetada_dos_dois_casos(self):
        for wavelength in (1.0, 0.5):
            with self.subTest(lambda_x=wavelength):
                u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.5, wavelength)
                u0, v0 = project_initial_velocity(u, v, self.grid, self.prepared)
                self.assertLess(np.max(np.abs(divergence(u0, v0, self.grid))), 1e-12)
                self.assertEqual(u0.dtype, np.float64)
                self.assertEqual(v0.dtype, np.float64)
                self.assertTrue(np.isfinite(u0).all() and np.isfinite(v0).all())

    def test_campo_sem_perturbacao_ja_solenoidal(self):
        u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.0, 1.0)
        u0, v0 = project_initial_velocity(u, v, self.grid)
        np.testing.assert_array_equal(u0, u)
        np.testing.assert_array_equal(v0, v)
        self.assertEqual(np.max(np.abs(divergence(u0, v0, self.grid))), 0.0)

    def test_medias_e_entradas_preservadas(self):
        u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.5, 1.0)
        original_u, original_v = u.copy(), v.copy()
        u.setflags(write=False)
        v.setflags(write=False)
        u0, v0 = project_initial_velocity(u, v, self.grid, self.prepared)
        np.testing.assert_array_equal(u, original_u)
        np.testing.assert_array_equal(v, original_v)
        self.assertFalse(np.shares_memory(u0, u))
        self.assertFalse(np.shares_memory(v0, v))
        self.assertAlmostEqual(np.mean(u0), np.mean(u), delta=2e-15)
        self.assertAlmostEqual(np.mean(v0), np.mean(v), delta=2e-15)

    def test_malha_retangular(self):
        grid = create_grid(2.0, 1.0, 48, 32)
        u, v = kelvin_helmholtz(grid, 1.0, 20.0, 0.25, 0.5, 0.5)
        u0, v0 = project_initial_velocity(u, v, grid)
        self.assertEqual(u0.shape, (48, 32))
        self.assertEqual(v0.shape, (48, 32))
        self.assertLess(np.max(np.abs(divergence(u0, v0, grid))), 1e-12)

    def test_preparacao_incompativel_e_entradas_invalidas(self):
        u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.5, 1.0)
        other = prepare_poisson_fft(64, 64, self.grid["dx"] * 2, self.grid["dy"])
        with self.assertRaisesRegex(ValueError, "incompatível"):
            project_initial_velocity(u, v, self.grid, other)
        with self.assertRaisesRegex(ValueError, "forma"):
            project_initial_velocity(u[:-1], v, self.grid, self.prepared)


if __name__ == "__main__":
    unittest.main()
