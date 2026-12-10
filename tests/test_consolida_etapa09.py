"""Testes das rotinas novas da consolidação da etapa 9."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from experiments.solver.analise import consolida_etapa09 as consolidation
from experiments.solver.comum.passive_scalar_common import plot_book_figure
from src.python.grid import create_grid


class LayerVorticesTests(unittest.TestCase):
    def test_conta_cristas_periodicas_por_camada(self):
        nx, ny = 64, 32
        x = np.arange(nx)[:, None] / nx
        y = (np.arange(ny)[None, :] + 0.5) / ny
        for waves in (2, 4):
            crest = 1.5 + np.cos(2 * np.pi * waves * x)
            omega = (crest * np.exp(-((y - 0.75) / 0.05)**2)
                     - crest * np.exp(-((y - 0.25) / 0.05)**2))
            self.assertEqual(consolidation.layer_vortices(omega, 1.0), [waves, waves])


class ConvergenceOrderTests(unittest.TestCase):
    def test_ordem_somente_quando_o_passo_cai_pela_metade(self):
        validation = dict(
            spatial=[dict(nx=24, l2=4e-4), dict(nx=48, l2=1e-4), dict(nx=72, l2=5e-5)],
            temporal=[dict(dt=0.004, l2_to_fine=8e-6), dict(dt=0.002, l2_to_fine=2e-6)])
        rows = [row for row in consolidation.convergence_rows(validation)
                if row["ensaio"].startswith("Escalar")]
        orders = [row["ordem_observada"] for row in rows]
        self.assertIsNone(orders[0])
        self.assertAlmostEqual(orders[1], 2.0, places=12)
        self.assertIsNone(orders[2])  # 48 -> 72 não é refinamento por fator dois.
        self.assertIsNone(orders[3])
        self.assertAlmostEqual(orders[4], 2.0, places=12)


class BookFigureTests(unittest.TestCase):
    def test_tres_linhas_com_extremos_reais_do_escalar(self):
        grid = create_grid(1.0, 1.0, 16, 16)
        omega = [np.full((16, 16), 0.5) for _ in range(3)]
        chi = [np.linspace(-0.2, 1.1, 256).reshape(16, 16) for _ in range(3)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "figura.png"
            plot_book_figure([0.1, 0.2, 0.3], omega, chi, grid, path)
            with Image.open(path) as image:
                image.verify()
                self.assertGreater(image.size[1], image.size[0])


if __name__ == "__main__":
    unittest.main()
