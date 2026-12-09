"""Testes das condições iniciais dos dipolos de vórtices."""

import unittest

import numpy as np

from src.python.grid import create_grid
from src.python.initial_conditions import (
    project_initial_velocity, superpose_vortices, vortex_dipole, vortex_length,
    vortex_streamfunction, vortex_velocity,
)
from src.python.operators import divergence, vorticity
from src.python.poisson_fft import prepare_poisson_fft


CASE3 = (
    {"psi0": 0.01, "xv": 0.25, "yv": 0.55},
    {"psi0": -0.01, "xv": 0.25, "yv": 0.45},
)
CASE4 = CASE3 + (
    {"psi0": -0.01, "xv": 0.75, "yv": 0.55},
    {"psi0": 0.01, "xv": 0.75, "yv": 0.45},
)


class TestVortexAnalytic(unittest.TestCase):
    def test_escala_dos_quatro_centros(self):
        for vortex in CASE4:
            with self.subTest(vortex=vortex):
                self.assertAlmostEqual(vortex_length(vortex["xv"], vortex["yv"], 1.0, 1.0),
                                       0.14142135623730953, delta=2e-17)

    def test_escala_rejeita_centros_e_dominio_invalidos(self):
        for args in ((0.0, 0.5, 1.0, 1.0), (1.0, 0.5, 1.0, 1.0),
                     (0.5, np.inf, 1.0, 1.0), (0.5, 0.5, 0.0, 1.0),
                     (0.5, 0.5, 1.0, np.nan)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                vortex_length(*args)

    def test_funcao_corrente_centro_raio_simetria_e_sinal(self):
        lv = 0.2
        self.assertAlmostEqual(vortex_streamfunction(0.4, 0.6, 0.01, 0.4, 0.6, lv),
                               0.01, delta=0.0)
        for x, y in ((0.4 + lv, 0.6), (0.4 - lv, 0.6),
                     (0.4, 0.6 + lv), (0.4, 0.6 - lv)):
            self.assertAlmostEqual(vortex_streamfunction(x, y, 0.01, 0.4, 0.6, lv),
                                   0.01 / np.e, delta=2e-18)
        x = np.array([0.3, 0.4, 0.5])
        positive = vortex_streamfunction(x, 0.6, 0.01, 0.4, 0.6, lv)
        negative = vortex_streamfunction(x, 0.6, -0.01, 0.4, 0.6, lv)
        np.testing.assert_allclose(positive, positive[::-1], atol=2e-17, rtol=0)
        np.testing.assert_array_equal(negative, -positive)

    def test_velocidade_analitica_e_sentido_de_rotacao(self):
        lv = 0.2
        u, v = vortex_velocity(0.4, 0.6, 0.01, 0.4, 0.6, lv)
        self.assertEqual((u, v), (0.0, 0.0))
        u, v = vortex_velocity(0.5, 0.6, 0.01, 0.4, 0.6, lv)
        self.assertAlmostEqual(u, 0.0, delta=0.0)
        self.assertAlmostEqual(v, 0.05 * np.exp(-0.25), delta=2e-17)
        self.assertGreater(v, 0.0)
        u_top, v_top = vortex_velocity(0.4, 0.7, 0.01, 0.4, 0.6, lv)
        self.assertLess(u_top, 0.0)
        self.assertAlmostEqual(v_top, 0.0, delta=0.0)
        u_negative, v_negative = vortex_velocity(0.5, 0.6, -0.01, 0.4, 0.6, lv)
        np.testing.assert_allclose((u_negative, v_negative), (-u, -v), rtol=0, atol=0)

    def test_funcoes_analiticas_rejeitam_valores_invalidos(self):
        for args in ((np.nan, 0.5, 0.01, 0.4, 0.6, 0.2),
                     (0.5, 0.5, np.inf, 0.4, 0.6, 0.2),
                     (0.5, 0.5, 0.01, 0.4, 0.6, 0.0),
                     (0.5 + 1j, 0.5, 0.01, 0.4, 0.6, 0.2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                vortex_streamfunction(*args)
            with self.subTest(args=args), self.assertRaises(ValueError):
                vortex_velocity(*args)


class TestVortexGrid(unittest.TestCase):
    def setUp(self):
        self.grid = create_grid(1.0, 1.0, 64, 64)

    def independent_sum(self, grid, vortices):
        xu, yu = grid["u"]
        xv_grid, yv_grid = grid["v"]
        u = np.zeros((grid["nx"], grid["ny"]), dtype=np.float64)
        v = np.zeros_like(u)
        for vortex in vortices:
            lv = vortex_length(vortex["xv"], vortex["yv"], grid["lx"], grid["ly"])
            u += vortex_velocity(xu[:, None], yu[None, :], vortex["psi0"],
                                 vortex["xv"], vortex["yv"], lv)[0]
            v += vortex_velocity(xv_grid[:, None], yv_grid[None, :], vortex["psi0"],
                                 vortex["xv"], vortex["yv"], lv)[1]
        return u, v

    def test_superposicao_independente_e_configuracoes(self):
        for case, vortices in ((3, CASE3), (4, CASE4)):
            with self.subTest(case=case):
                expected = self.independent_sum(self.grid, vortices)
                actual = superpose_vortices(self.grid, vortices)
                configured = vortex_dipole(self.grid, case)
                for field, reference, field_case in zip(actual, expected, configured):
                    np.testing.assert_array_equal(field, reference)
                    np.testing.assert_array_equal(field_case, reference)

    def test_intensidade_nula(self):
        u, v = superpose_vortices(self.grid, ({"psi0": 0.0, "xv": 0.5, "yv": 0.5},))
        np.testing.assert_array_equal(u, np.zeros((64, 64)))
        np.testing.assert_array_equal(v, np.zeros((64, 64)))

    def test_faces_escalonadas_forma_precisao_e_finitude(self):
        for nx, ny in ((64, 64), (48, 32)):
            grid = create_grid(1.0, 1.0, nx, ny)
            with self.subTest(shape=(nx, ny)):
                u, v = superpose_vortices(grid, (CASE3[0],))
                for field in (u, v):
                    self.assertEqual(field.shape, (nx, ny))
                    self.assertEqual(field.dtype, np.float64)
                    self.assertTrue(np.isfinite(field).all())
                i, j = 7, 9
                lv = vortex_length(0.25, 0.55, 1.0, 1.0)
                xu, yu = grid["u"]
                xv_grid, yv_grid = grid["v"]
                expected_u = vortex_velocity(xu[i], yu[j], 0.01, 0.25, 0.55, lv)[0]
                expected_v = vortex_velocity(xv_grid[i], yv_grid[j], 0.01, 0.25, 0.55, lv)[1]
                self.assertEqual(u[i, j], expected_u)
                self.assertEqual(v[i, j], expected_v)

    def test_vorticidade_interior_melhora_com_refinamento(self):
        errors = []
        for n in (32, 64):
            grid = create_grid(1.0, 1.0, n, n)
            vortex = {"psi0": 0.01, "xv": 0.5, "yv": 0.5}
            u, v = superpose_vortices(grid, (vortex,))
            lv = vortex_length(0.5, 0.5, 1.0, 1.0)
            x, y = grid["x_primary"][:, None], grid["y_primary"][None, :]
            r2 = (x - 0.5) ** 2 + (y - 0.5) ** 2
            psi = vortex_streamfunction(x, y, 0.01, 0.5, 0.5, lv)
            exact = 4.0 * psi / lv**2 * (1.0 - r2 / lv**2)
            interior = (np.abs(x - 0.5) <= 0.25) & (np.abs(y - 0.5) <= 0.25)
            errors.append(float(np.sqrt(np.mean((vorticity(u, v, grid)[interior]
                                                  - exact[interior]) ** 2))))
        self.assertGreater(errors[0], 0.0)
        self.assertLess(errors[1], 0.5 * errors[0])

    def test_projecao_dos_casos_preserva_entrada_e_medias(self):
        prepared = prepare_poisson_fft(64, 64, self.grid["dx"], self.grid["dy"])
        for case in (3, 4):
            with self.subTest(case=case):
                u, v = vortex_dipole(self.grid, case)
                original_u, original_v = u.copy(), v.copy()
                self.assertGreater(float(np.max(np.abs(divergence(u, v, self.grid)))), 0.0)
                u.setflags(write=False)
                v.setflags(write=False)
                u0, v0 = project_initial_velocity(u, v, self.grid, prepared)
                self.assertLess(float(np.max(np.abs(divergence(u0, v0, self.grid)))), 1e-12)
                np.testing.assert_array_equal(u, original_u)
                np.testing.assert_array_equal(v, original_v)
                for projected, original in ((u0, u), (v0, v)):
                    self.assertEqual(projected.shape, original.shape)
                    self.assertEqual(projected.dtype, np.float64)
                    self.assertTrue(np.isfinite(projected).all())
                    self.assertFalse(np.shares_memory(projected, original))
                    self.assertLess(abs(float(np.mean(projected) - np.mean(original))), 1e-10)

    def test_direcao_induzida_e_simetria(self):
        u3, v3 = vortex_dipole(self.grid, 3)
        u4, v4 = vortex_dipole(self.grid, 4)
        j = int(np.argmin(np.abs(self.grid["u"][1] - 0.5)))
        i_left = int(np.argmin(np.abs(self.grid["u"][0] - 0.25)))
        i_right = int(np.argmin(np.abs(self.grid["u"][0] - 0.75)))
        self.assertGreater(u3[i_left, j], 0.0)
        self.assertGreater(u4[i_left, j], 0.0)
        self.assertLess(u4[i_right, j], 0.0)
        np.testing.assert_allclose(u3, u3[:, ::-1], rtol=0, atol=2e-16)
        reflected_y = (-np.arange(self.grid["ny"])) % self.grid["ny"]
        np.testing.assert_allclose(v3[:, 1:], -v3[:, reflected_y[1:]],
                                   rtol=0, atol=2e-16)
        reflected_x = (-np.arange(self.grid["nx"])) % self.grid["nx"]
        np.testing.assert_allclose(u4[1:, :], -u4[reflected_x[1:], :],
                                   rtol=0, atol=2e-16)

    def test_intensidade_parametrizada_preserva_padrao_e_escala_inicial(self):
        for case in (3, 4):
            with self.subTest(case=case):
                u0, v0 = vortex_dipole(self.grid, case)
                u_default, v_default = vortex_dipole(self.grid, case, psi0=0.01)
                u_alt, v_alt = vortex_dipole(self.grid, case, psi0=0.1)
                np.testing.assert_array_equal(u0, u_default)
                np.testing.assert_array_equal(v0, v_default)
                np.testing.assert_allclose(u_alt, 10 * u0, rtol=0, atol=1e-14)
                np.testing.assert_allclose(v_alt, 10 * v0, rtol=0, atol=1e-14)

    def test_entradas_invalidas(self):
        for vortices in ((), None, ({"psi0": 0.01, "xv": 0.5},),
                         ({"psi0": np.nan, "xv": 0.5, "yv": 0.5},),
                         ({"psi0": 0.01, "xv": 1.0, "yv": 0.5},)):
            with self.subTest(vortices=vortices), self.assertRaises(ValueError):
                superpose_vortices(self.grid, vortices)
        for case in (2, 5, True, 3.0):
            with self.subTest(case=case), self.assertRaises(ValueError):
                vortex_dipole(self.grid, case)
        with self.assertRaises(ValueError):
            vortex_dipole(create_grid(2.0, 1.0, 64, 64), 3)
        for psi0 in (0, -0.1, np.nan, np.inf, "0.1"):
            with self.subTest(psi0=psi0), self.assertRaises(ValueError):
                vortex_dipole(self.grid, 3, psi0=psi0)
        malformed = dict(self.grid, u=(self.grid["u"][0][:-1], self.grid["u"][1]))
        with self.assertRaises(ValueError):
            superpose_vortices(malformed, CASE3)


if __name__ == "__main__":
    unittest.main()
