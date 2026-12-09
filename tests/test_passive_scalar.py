"""Validação isolada do transporte periódico do escalar passivo."""

import unittest

import numpy as np

from src.python.grid import create_grid
from src.python.passive_scalar import (advance_scalar, convective_flux,
                                       initial_scalar_state, prepare_passive_scalar,
                                       scalar_diagnostics)


class PassiveScalarTests(unittest.TestCase):
    def setUp(self):
        self.grid = create_grid(2.0, 1.0, 32, 24)

    @staticmethod
    def mode(grid, time=0.0, u=0.0, v=0.0, pe=1000.0):
        x, y = grid["p"]
        kx, ky = 2 * np.pi / grid["lx"], 2 * np.pi / grid["ly"]
        amplitude = np.exp(-(kx**2 + ky**2) * time / pe)
        return 0.4 + 0.2 * amplitude * np.sin(
            kx * (x[:, None] - u * time) + ky * (y[None, :] - v * time))

    @staticmethod
    def evolve(grid, dt, steps, u, v, pe=1000.0):
        velocity_u = np.full((grid["nx"], grid["ny"]), u)
        velocity_v = np.full((grid["nx"], grid["ny"]), v)
        state = initial_scalar_state(PassiveScalarTests.mode(grid), velocity_u, velocity_v, grid)
        prepared = prepare_passive_scalar(grid, dt, pe)
        for _ in range(steps):
            state = advance_scalar(state, velocity_u, velocity_v, grid, dt, pe, prepared)
        return state["chi"]

    def test_fluxo_conservativo_e_periodicidade(self):
        rng = np.random.default_rng(23)
        fields = [rng.standard_normal((32, 24)) for _ in range(3)]
        flux = convective_flux(*fields, self.grid)
        self.assertLess(abs(float(np.sum(flux))), 1e-12)
        constant = np.full((32, 24), 0.7)
        self.assertLess(np.max(np.abs(convective_flux(constant,
                        np.full_like(constant, 0.2), np.full_like(constant, -0.1),
                        self.grid))), 1e-14)

    def test_constante_e_massa(self):
        grid = self.grid
        u, v = np.full((32, 24), 0.3), np.full((32, 24), -0.2)
        state = initial_scalar_state(np.full((32, 24), 0.7), u, v, grid)
        prepared = prepare_passive_scalar(grid, 0.002, 1000.0)
        for _ in range(20):
            state = advance_scalar(state, u, v, grid, 0.002, 1000.0, prepared)
        self.assertLess(np.max(np.abs(state["chi"] - 0.7)), 1e-12)
        self.assertLess(abs(scalar_diagnostics(state["chi"], grid)["mass"] - 1.4), 1e-12)

    def test_difusao_analitica_e_refinamento_espacial(self):
        errors = []
        for nx, ny in ((24, 18), (48, 36)):
            grid = create_grid(2.0, 1.0, nx, ny)
            numerical = self.evolve(grid, 0.002, 50, 0.0, 0.0)
            exact = self.mode(grid, 0.1)
            errors.append(float(np.sqrt(np.mean((numerical - exact)**2))))
        self.assertLess(errors[1], 0.35 * errors[0])

    def test_adveccao_difusao_analitica_e_refinamento_temporal(self):
        grid = create_grid(2.0, 1.0, 64, 48)
        exact = self.mode(grid, 0.08, 0.3, -0.2)
        reference = self.evolve(grid, 0.0005, 160, 0.3, -0.2)
        errors = []
        for dt, steps in ((0.004, 20), (0.002, 40)):
            numerical = self.evolve(grid, dt, steps, 0.3, -0.2)
            errors.append(float(np.sqrt(np.mean((numerical - reference)**2))))
            self.assertTrue(np.isfinite(numerical).all())
            self.assertLess(float(np.sqrt(np.mean((numerical - exact)**2))), 3e-5)
        self.assertLess(errors[1], 0.35 * errors[0])

    def test_historico_e_diagnosticos(self):
        grid = self.grid
        chi = self.mode(grid)
        u = np.full((32, 24), 0.2)
        v = np.zeros_like(u)
        state = initial_scalar_state(chi, u, v, grid)
        flux0 = state["H_current"].copy()
        first = advance_scalar(state, u, v, grid, 0.001, 1000.0,
                               prepare_passive_scalar(grid, 0.001, 1000.0))
        np.testing.assert_array_equal(state["chi"], chi)
        np.testing.assert_array_equal(first["H_previous"], flux0)
        self.assertEqual(first["step"], 1)
        data = scalar_diagnostics(first["chi"], grid, (0.2, 0.6))
        self.assertAlmostEqual(data["mean"], 0.4, delta=1e-12)
        self.assertGreater(data["variance"], 0)

    def test_entradas_invalidas(self):
        for pe in (0, -1, np.nan, np.inf):
            with self.subTest(pe=pe), self.assertRaises(ValueError):
                prepare_passive_scalar(self.grid, 0.01, pe)
        with self.assertRaises(ValueError):
            convective_flux(np.zeros((31, 24)), np.zeros((32, 24)),
                            np.zeros((32, 24)), self.grid)


if __name__ == "__main__":
    unittest.main()
