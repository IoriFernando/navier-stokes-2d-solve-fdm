"""Testes das condições iniciais do escalar nos centros de células."""

import unittest

import numpy as np

from src.python.grid import create_grid
from src.python.initial_conditions import (jet_profile, jet_perturbation,
                                           kelvin_helmholtz_scalar, vortex_dipole_scalar)


class PassiveScalarInitialTests(unittest.TestCase):
    def test_kh_amostrado_no_centro(self):
        grid = create_grid(2.0, 1.0, 64, 64)
        chi = kelvin_helmholtz_scalar(grid, 1.0, 20.0, 0.25, 0.5, 1.0)
        x, y = grid["p"]
        expected = (1 + jet_perturbation(x, 0.5, 1.0)[:, None]) * jet_profile(
            y, 1.0, 1.0, 20.0, 0.25)[None, :]
        np.testing.assert_array_equal(chi, expected)
        self.assertEqual(chi.shape, (64, 64))

    def test_dipolo_tem_21_colunas_centralizadas(self):
        for nx, ny in ((64, 64), (32, 48)):
            chi = vortex_dipole_scalar(create_grid(1.0, 1.0, nx, ny))
            indices = np.flatnonzero(chi[:, 0])
            np.testing.assert_array_equal(indices, np.arange(nx // 2 - 11, nx // 2 + 10))
            self.assertTrue(np.all(chi[indices] == 1))
            self.assertEqual(np.sum(chi), 21 * ny)

    def test_malha_pequena_rejeitada(self):
        with self.assertRaises(ValueError):
            vortex_dipole_scalar(create_grid(1.0, 1.0, 20, 24))


if __name__ == "__main__":
    unittest.main()
