"""Testes independentes do rastreamento subcelular da auditoria do caso 3."""

import unittest

import numpy as np

from experiments.solver.analise import investiga_vortex_dipole_caso3 as audit
from src.python.grid import create_grid


class SubcellTrackingTests(unittest.TestCase):
    def test_parabola_periodica_recupera_extremo_proximo_da_juncao(self):
        grid = create_grid(1.0, 1.0, 16, 16)
        x = grid["x_primary"][:, None]
        y = grid["y_primary"][None, :]
        dx = (x - 0.98 + 0.5) % 1.0 - 0.5
        dy = (y - 0.5 + 0.5) % 1.0 - 0.5
        field = 2.0 - dx**2 - dy**2
        index = np.unravel_index(np.argmax(field), field.shape)
        self.assertEqual(index, (0, 8))
        offset = audit.parabolic_offset(field, index, 0)
        self.assertAlmostEqual((index[0] + offset) * grid["dx"] % 1.0, 0.98,
                               delta=1e-14)

    def test_curvatura_nula_e_deslocamento_periodico(self):
        with self.assertRaisesRegex(ValueError, "Curvatura"):
            audit.parabolic_offset(np.ones((8, 8)), (0, 0), 0)
        self.assertAlmostEqual(audit.periodic_difference(0.96875, 0.03125, 1.0),
                               0.0625)


if __name__ == "__main__":
    unittest.main()
