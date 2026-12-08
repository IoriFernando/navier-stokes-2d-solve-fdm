import unittest

import numpy as np

from experiments.calor.caso_periodico import create_heat_case


class TestHeatPeriodicCase(unittest.TestCase):
    def test_forma_precisao_e_fatias_dos_campos(self):
        for nx, ny in ((4, 3), (20, 50)):
            with self.subTest(nx=nx, ny=ny):
                grid, u, source, u_exact = create_heat_case(nx, ny)

                self.assertEqual((grid["nx"], grid["ny"]), (nx, ny))
                self.assertEqual((grid["dx"], grid["dy"]), (1.0 / nx, 2.0 / ny))
                for field in (u, source, u_exact):
                    self.assertEqual(field.shape, (nx, ny))
                    self.assertEqual(field.dtype, np.dtype(np.float64))
                    self.assertTrue(np.all(np.isfinite(field)))
                    self.assertEqual([column.shape for column in field.T], [(nx,)] * ny)
                    self.assertEqual([row.shape for row in field], [(ny,)] * nx)
                np.testing.assert_array_equal(u, np.zeros((nx, ny)))
                np.testing.assert_array_equal(source, 5 * np.pi**2 * u_exact)

    def test_amostras_analiticas_nas_duas_direcoes(self):
        _, _, _, u_exact = create_heat_case(4, 3)

        np.testing.assert_allclose(
            u_exact[:, 0], [0.0, 0.5, 0.0, -0.5], rtol=0, atol=1e-14
        )
        np.testing.assert_allclose(
            u_exact[1, :], [0.5, -1.0, 0.5], rtol=0, atol=1e-14
        )


if __name__ == "__main__":
    unittest.main()
