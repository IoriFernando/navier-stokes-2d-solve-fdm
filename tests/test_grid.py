import unittest

import numpy as np

from src.python.grid import create_grid, periodic_index


class TestGrid(unittest.TestCase):
    def test_espacamentos_e_coordenadas_sem_extremo_duplicado(self):
        grid = create_grid(2.0, 3.0, 4, 3)

        self.assertEqual((grid["nx"], grid["ny"]), (4, 3))
        self.assertEqual((grid["dx"], grid["dy"]), (0.5, 1.0))
        np.testing.assert_array_equal(grid["x_primary"], [0.0, 0.5, 1.0, 1.5])
        np.testing.assert_array_equal(grid["x_secondary"], [0.25, 0.75, 1.25, 1.75])
        np.testing.assert_array_equal(grid["y_primary"], [0.0, 1.0, 2.0])
        np.testing.assert_array_equal(grid["y_secondary"], [0.5, 1.5, 2.5])
        self.assertEqual(len(grid["x_primary"]), grid["nx"])
        self.assertEqual(len(grid["y_primary"]), grid["ny"])
        self.assertLess(grid["x_secondary"][-1], grid["lx"])
        self.assertLess(grid["y_secondary"][-1], grid["ly"])

    def test_posicoes_escalonadas(self):
        grid = create_grid(2.0, 3.0, 4, 3)

        for name, x, y in (
            ("p", grid["x_secondary"], grid["y_secondary"]),
            ("u", grid["x_primary"], grid["y_secondary"]),
            ("v", grid["x_secondary"], grid["y_primary"]),
        ):
            with self.subTest(variavel=name):
                x_field, y_field = grid[name]
                np.testing.assert_array_equal(x_field, x)
                np.testing.assert_array_equal(y_field, y)
                self.assertEqual((len(x_field), len(y_field)), (4, 3))

    def test_vizinhos_periodicos_nas_bordas_e_cantos(self):
        grid = create_grid(2.0, 3.0, 4, 3)
        nx, ny = grid["nx"], grid["ny"]

        self.assertEqual(periodic_index(-1, nx), 3)
        self.assertEqual(periodic_index(nx, nx), 0)
        self.assertEqual(periodic_index(-1, ny), 2)
        self.assertEqual(periodic_index(ny, ny), 0)
        self.assertEqual(
            (periodic_index(-1, nx), periodic_index(-1, ny)), (3, 2)
        )
        self.assertEqual(
            (periodic_index(nx, nx), periodic_index(ny, ny)), (0, 0)
        )
        self.assertEqual(periodic_index(9, nx), 1)

    def test_dimensoes_invalidas(self):
        for nx, ny in ((2, 3), (3, 2), (3.0, 3), (3, 3.0)):
            with self.subTest(nx=nx, ny=ny):
                with self.assertRaisesRegex(ValueError, "Nx e Ny"):
                    create_grid(1.0, 1.0, nx, ny)

    def test_comprimentos_invalidos(self):
        for lx, ly in ((0.0, 1.0), (-1.0, 1.0), (1.0, np.inf), (np.nan, 1.0), (1 + 2j, 1)):
            with self.subTest(lx=lx, ly=ly):
                with self.assertRaisesRegex(ValueError, "comprimentos"):
                    create_grid(lx, ly, 4, 3)

    def test_espacamento_que_arredonda_para_zero(self):
        length = float(np.finfo(np.float64).smallest_subnormal)
        with self.assertRaisesRegex(ValueError, "espaçamentos"):
            create_grid(length, 1.0, 4, 3)

    def test_indice_periodico_invalido(self):
        with self.assertRaisesRegex(ValueError, "período"):
            periodic_index(0, 2)
        with self.assertRaisesRegex(ValueError, "índice periódico"):
            periodic_index(0.5, 4)


if __name__ == "__main__":
    unittest.main()
