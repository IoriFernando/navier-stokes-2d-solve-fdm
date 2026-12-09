"""Testes da condição inicial original de Kelvin–Helmholtz."""

import unittest

import numpy as np

from src.python.grid import create_grid
from src.python.initial_conditions import jet_perturbation, jet_profile, kelvin_helmholtz


class TestInitialConditions(unittest.TestCase):
    def setUp(self):
        self.grid = create_grid(2.0, 1.0, 64, 64)

    def test_simetria_do_perfil(self):
        y = np.linspace(0.0, 1.0, 17)
        np.testing.assert_allclose(jet_profile(y, 1.0, 1.0, 20.0, 0.25),
                                   jet_profile(1.0 - y, 1.0, 1.0, 20.0, 0.25), rtol=0, atol=0)

    def test_meia_velocidade_nos_limites_do_jato(self):
        result = jet_profile(np.array([0.25, 0.75]), 1.0, 1.0, 20.0, 0.25)
        np.testing.assert_array_equal(result, [0.5, 0.5])

    def test_perturbacao_em_pontos_analiticos(self):
        x = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
        np.testing.assert_allclose(jet_perturbation(x, 0.5, 1.0),
                                   [0.0, 0.5, 0.0, -0.5, 0.0], rtol=0, atol=2e-16)

    def test_periodicidade_das_amostras(self):
        for wavelength in (1.0, 0.5):
            with self.subTest(lambda_x=wavelength):
                x = self.grid["u"][0]
                np.testing.assert_allclose(jet_perturbation(x, 0.5, wavelength),
                                           jet_perturbation(x + self.grid["lx"], 0.5, wavelength),
                                           rtol=0, atol=3e-15)
                y = self.grid["u"][1]
                np.testing.assert_allclose(jet_profile(y[0], 1.0, 1.0, 20.0, 0.25),
                                           jet_profile(y[-1], 1.0, 1.0, 20.0, 0.25), rtol=0, atol=0)
                u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.5, wavelength)
                np.testing.assert_array_equal(u[:, 0], u[:, -1])
                np.testing.assert_array_equal(v, np.zeros_like(v))

    def test_forma_precisao_e_finitude_em_duas_malhas(self):
        for nx, ny in ((64, 64), (48, 32)):
            grid = create_grid(2.0, 1.0, nx, ny)
            with self.subTest(nx=nx, ny=ny):
                u, v = kelvin_helmholtz(grid, 1.0, 20.0, 0.25, 0.5, 1.0)
                for field in (u, v):
                    self.assertEqual(field.shape, (nx, ny))
                    self.assertEqual(field.dtype, np.float64)
                    self.assertTrue(np.isfinite(field).all())

    def test_valores_analiticos_do_campo_escalonado(self):
        u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.5, 1.0)
        x, y = self.grid["u"]
        for i, j in ((0, 16), (8, 16), (16, 32), (48, 48)):
            expected = 0.5 * (1.0 + np.tanh(10.0 * (1.0 - abs(0.5 - y[j]) / 0.25)))
            expected *= 1.0 + 0.5 * np.sin(2.0 * np.pi * x[i])
            self.assertAlmostEqual(u[i, j], expected, delta=2e-16)
            self.assertEqual(v[i, j], 0.0)

    def test_sem_perturbacao_recupera_perfil_medio(self):
        u, v = kelvin_helmholtz(self.grid, 1.0, 20.0, 0.25, 0.0, 1.0)
        profile = jet_profile(self.grid["u"][1], 1.0, 1.0, 20.0, 0.25)
        np.testing.assert_array_equal(u, np.broadcast_to(profile, u.shape))
        np.testing.assert_array_equal(v, np.zeros_like(v))

    def test_parametros_invalidos(self):
        for args in ((1.0, 20.0, 0.0, 0.5, 1.0), (1.0, 20.0, 0.25, np.nan, 1.0),
                     (1.0, 20.0, 0.25, 0.5, 0.7)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                kelvin_helmholtz(self.grid, *args)


if __name__ == "__main__":
    unittest.main()
