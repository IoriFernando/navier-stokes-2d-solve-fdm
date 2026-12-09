import unittest

import numpy as np

from experiments.operadores.valida_conveccao import conservacao, convergencia
from src.python.convection import convective_terms
from src.python.grid import create_grid


def _scalar_stencil(u, v, grid):
    """Calcula o stencil ponto a ponto com índices reduzidos por módulo."""
    nx, ny = u.shape
    dx, dy = grid["dx"], grid["dy"]
    hu, hv = np.empty_like(u), np.empty_like(v)
    for i in range(nx):
        east, west = (i + 1) % nx, (i - 1) % nx
        for j in range(ny):
            north, south = (j + 1) % ny, (j - 1) % ny
            u_east = (u[i, j] + u[east, j]) / 2
            u_west = (u[west, j] + u[i, j]) / 2
            v_north = (v[i, j] + v[i, north]) / 2
            v_south = (v[i, south] + v[i, j]) / 2
            uv_corner = (u[i, south] + u[i, j]) * (v[west, j] + v[i, j]) / 4
            uv_north = (u[i, j] + u[i, north]) * (v[west, north] + v[i, north]) / 4
            uv_east = (u[east, south] + u[east, j]) * (v[i, j] + v[east, j]) / 4
            hu[i, j] = (u_west**2 - u_east**2) / dx + (uv_corner - uv_north) / dy
            hv[i, j] = (uv_corner - uv_east) / dx + (v_south**2 - v_north**2) / dy
    return hu, hv


class TestConvectiveTerms(unittest.TestCase):
    def setUp(self):
        self.grid = create_grid(2.0, 3.0, 4, 3)
        self.zero = np.zeros((4, 3))

    def test_campo_nulo(self):
        for field in convective_terms(self.zero, self.zero, self.grid):
            np.testing.assert_array_equal(field, self.zero)

    def test_campo_uniforme(self):
        u = np.full(self.zero.shape, 1.25)
        v = np.full(self.zero.shape, -0.75)
        for field in convective_terms(u, v, self.grid):
            np.testing.assert_array_equal(field, self.zero)

    def test_stencil_escalar_independente(self):
        grid = create_grid(2.3, 1.7, 7, 5)
        i, j = np.indices((7, 5), dtype=np.float64)
        u = np.sin(0.7 * i + j) + 0.4
        v = np.cos(i - 0.5 * j) - 0.3
        eps = np.finfo(np.float64).eps
        for actual, expected in zip(convective_terms(u, v, grid), _scalar_stencil(u, v, grid)):
            scale = np.max(np.abs(expected))
            np.testing.assert_allclose(actual, expected, rtol=0, atol=8 * eps * scale)

    def test_periodicidade_nas_bordas_e_no_vertice(self):
        u = self.zero.copy()
        v = self.zero.copy()
        # O fluxo misto em (0, 0) usa u a sul e v a oeste através das bordas.
        u[0, -1] = 2
        v[-1, 0] = 4
        expected_hu = self.zero.copy()
        expected_hu[1, -1] = 2
        expected_hu[-1, -1] = -2
        expected_hu[0, 0] = 2
        expected_hu[0, -1] = -2
        expected_hv = self.zero.copy()
        expected_hv[-1, 1] = 4
        expected_hv[-1, -1] = -4
        expected_hv[-1, 0] = -4
        expected_hv[0, 0] = 4

        hu, hv = convective_terms(u, v, self.grid)
        np.testing.assert_array_equal(hu, expected_hu)
        np.testing.assert_array_equal(hv, expected_hv)

    def test_conservacao_global(self):
        for nx, ny, residues, limits in conservacao():
            for component, residue, limit in zip(("Hu", "Hv"), residues, limits):
                with self.subTest(nx=nx, ny=ny, component=component):
                    self.assertLessEqual(residue, limit)

    def test_preserva_entradas_e_retorna_precisao_dupla(self):
        u = np.arange(12, dtype=np.float32).reshape(4, 3)
        v = np.arange(24, dtype=np.float64).reshape(4, 6)[:, ::2]
        u_original, v_original = u.copy(), v.copy()
        u.setflags(write=False)
        v.setflags(write=False)

        for field in convective_terms(u, v, self.grid):
            self.assertEqual(field.dtype, np.float64)
            self.assertEqual(field.shape, u.shape)
        np.testing.assert_array_equal(u, u_original)
        np.testing.assert_array_equal(v, v_original)

    def test_dimensoes_incompativeis(self):
        for shape in ((3, 4), (12,), (4, 3, 1)):
            wrong = np.zeros(shape)
            for u, v in ((wrong, self.zero), (self.zero, wrong)):
                with self.subTest(shape=shape):
                    with self.assertRaisesRegex(ValueError, "forma"):
                        convective_terms(u, v, self.grid)

        for nx, ny in ((2, 3), (4, 2), (4.0, 3), (4, 3.0)):
            with self.subTest(nx=nx, ny=ny):
                with self.assertRaisesRegex(ValueError, "Nx e Ny"):
                    convective_terms(self.zero, self.zero, dict(self.grid, nx=nx, ny=ny))

    def test_espacamentos_invalidos(self):
        for key in ("dx", "dy"):
            for value in (0.0, -0.5, np.nan, np.inf, 1 + 2j, [0.5], None):
                with self.subTest(key=key, value=value):
                    with self.assertRaisesRegex(ValueError, "espaçamentos"):
                        convective_terms(self.zero, self.zero, dict(self.grid, **{key: value}))

    def test_convergencia_espacial_de_segunda_ordem(self):
        for nx, ny, errors, orders in convergencia():
            with self.subTest(nx=nx, ny=ny):
                self.assertTrue(np.all(np.isfinite(errors)))
                self.assertTrue(np.all(errors > 0.0))
                if orders is not None:
                    for component, order in zip(("Hu", "Hv"), orders):
                        with self.subTest(component=component):
                            self.assertGreater(order, 1.9)


if __name__ == "__main__":
    unittest.main()
