"""Testes da condição inicial e do rastreamento de quatro núcleos."""

import unittest

import numpy as np

from experiments.solver.comum.passive_scalar_common import four_cores, prepare_case
from src.python.initial_conditions import vortex_dipole
from src.python.grid import create_grid
from src.python.operators import vorticity


class VortexDipoleCaso4Tests(unittest.TestCase):
    def test_quatro_vortices_e_escalar_inicial(self):
        grid, u, v, p, chi, _, _, _ = prepare_case("caso4_001")
        original_u, original_v = vortex_dipole(grid, 4, 0.01)
        self.assertEqual(u.shape, (64, 64))
        self.assertEqual(p.shape, (64, 64))
        self.assertEqual(chi.sum(), 21 * 64)
        self.assertGreater(np.max(np.abs(u - original_u)), 0)
        cores = four_cores(vorticity(u, v, grid), grid)
        for sign in ("positive", "negative"):
            self.assertTrue(all(cores[f"x_{sign}_{i}"] is not None for i in (1, 2)))

    def test_rastreador_registra_perda_sem_substituir_por_extremo_global(self):
        grid = create_grid(1.0, 1.0, 32, 32)
        omega = np.zeros((32, 32))
        omega[8, 16], omega[24, 16] = 1.0, -1.0
        cores = four_cores(omega, grid)
        self.assertIsNone(cores["x_positive_2"])
        self.assertIsNone(cores["x_negative_2"])


if __name__ == "__main__":
    unittest.main()
