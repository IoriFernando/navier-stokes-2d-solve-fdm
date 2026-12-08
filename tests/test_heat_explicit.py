import unittest

import numpy as np

from src.python.grid import create_grid
from src.python.heat_explicit import heat_step, stable_time_step
from experiments.calor.valida_calor_explicit import run_simulation


class TestHeatExplicit(unittest.TestCase):
    def setUp(self):
        self.grid = create_grid(1.0, 2.0, 20, 50)
        x, y = self.grid["u"]
        self.mode = np.sin(2 * np.pi * x[:, None]) * np.cos(np.pi * y[None, :])
        self.source = 5 * np.pi**2 * self.mode

    def test_passo_temporal_do_exercicio(self):
        dt = stable_time_step(self.grid, 1.0)
        self.assertAlmostEqual(dt, 1 / 2050, delta=1e-15)
        self.assertLessEqual(
            dt * (1 / self.grid["dx"] ** 2 + 1 / self.grid["dy"] ** 2),
            0.5,
        )

    def test_passo_temporal_com_um_espacamento_muito_grande(self):
        grid = create_grid(4e155, 2.0, 4, 4)
        np.testing.assert_allclose(stable_time_step(grid, 1.0), 0.125, rtol=0, atol=1e-15)

    def test_primeiro_passo_e_entradas_preservadas(self):
        dt = stable_time_step(self.grid, 1.0)
        initial = np.zeros_like(self.source)
        initial_copy = initial.copy()
        source_copy = self.source.copy()

        result = heat_step(initial, self.source, self.grid, dt)

        self.assertEqual(result.dtype, np.float64)
        self.assertLessEqual(np.max(np.abs(result - dt * self.source)), 1e-12)
        np.testing.assert_array_equal(initial, initial_copy)
        np.testing.assert_array_equal(self.source, source_copy)

    def test_dez_passos_contra_amplitude_discreta(self):
        dt = stable_time_step(self.grid, 1.0)
        dx, dy = self.grid["dx"], self.grid["dy"]
        nx, ny = self.grid["nx"], self.grid["ny"]
        eigenvalue = 4 * np.sin(np.pi / nx) ** 2 / dx**2
        eigenvalue += 4 * np.sin(np.pi / ny) ** 2 / dy**2
        amplitude = 5 * np.pi**2 / eigenvalue * (1 - (1 - dt * eigenvalue) ** 10)
        expected = amplitude * self.mode

        result = np.zeros_like(self.mode)
        for _ in range(10):
            result = heat_step(result, self.source, self.grid, dt)

        self.assertLessEqual(np.max(np.abs(result - expected)), 1e-12)

    def test_historico_da_validacao(self):
        result = run_simulation()
        history = result["epsilon_history"]

        self.assertEqual(history.shape, (result["iterations"],))
        self.assertTrue(np.all(np.isfinite(history)))
        self.assertTrue(np.all(history > 0))
        self.assertAlmostEqual(history[-1], result["epsilon"], delta=1e-15)
        self.assertLess(result["epsilon"], 1e-6)
        self.assertAlmostEqual(result["dt"], 1 / 2050, delta=1e-15)

    def test_entradas_invalidas(self):
        for cfl in (0.0, -0.1, 1.01, np.nan, np.inf):
            with self.subTest(cfl=cfl):
                with self.assertRaises(ValueError):
                    stable_time_step(self.grid, cfl)

        valid = np.zeros_like(self.mode)
        dt = stable_time_step(self.grid, 1.0)
        invalid = np.zeros((self.grid["ny"], self.grid["nx"]))
        for field, source in ((invalid, self.source), (valid, invalid)):
            with self.subTest(shape=(field.shape, source.shape)):
                with self.assertRaisesRegex(ValueError, "forma"):
                    heat_step(field, source, self.grid, dt)

        with self.assertRaisesRegex(ValueError, "reais"):
            heat_step(valid, np.full_like(valid, 1j, dtype=np.complex128), self.grid, dt)

        for value in (np.nan, np.inf):
            invalid_field = valid.copy()
            invalid_field[0, 0] = value
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "finitos"):
                    heat_step(invalid_field, self.source, self.grid, dt)
                with self.assertRaisesRegex(ValueError, "finitos"):
                    heat_step(valid, invalid_field, self.grid, dt)

        for invalid_dt in (0.0, -dt, dt * 1.01, np.nan, np.inf):
            with self.subTest(dt=invalid_dt):
                with self.assertRaisesRegex(ValueError, "passo temporal"):
                    heat_step(valid, self.source, self.grid, invalid_dt)


if __name__ == "__main__":
    unittest.main()
