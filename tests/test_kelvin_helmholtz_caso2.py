"""Ensaios da simulação e da comparação do caso 2 de Kelvin–Helmholtz."""

import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

from experiments.solver.comum import kelvin_helmholtz_common as common
from experiments.solver.simulacao import simula_kelvin_helmholtz_caso1 as case1
from experiments.solver.simulacao import simula_kelvin_helmholtz_caso2 as case2
from src.python.navier_stokes import solve_navier_stokes
from src.python.operators import divergence


class TestKelvinHelmholtzCaso2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        grid, _, _, u0, v0, _ = case2.prepare_case(16, 16)
        _, _, minimum = case2.choose_time_step(u0, v0, grid)
        cls.result = case2.simulate_case(nx=16, ny=16, steps_per_interval=2 * minimum)

    def test_configuracao_e_quatro_ondas_iniciais(self):
        self.assertEqual((case2.LX, case2.LY, case2.NX, case2.NY), (2.0, 1.0, 64, 64))
        self.assertEqual((case2.RE, case2.CFL), (1000.0, 0.1))
        self.assertEqual((case2.U0, case2.PJ, case2.RJ, case2.AX, case2.LAMBDA_X),
                         (1.0, 20.0, 0.25, 0.5, 0.5))
        self.assertEqual((case2.SNAPSHOT_INTERVALS, case2.SNAPSHOT_TIMES),
                         ((0, 6, 18, 35), (0.0, 0.15, 0.45, 0.875)))
        grid, u_star, _, u0, v0, p0 = case2.prepare_case()
        self.assertEqual((grid["dx"], grid["dy"]), (0.03125, 0.015625))
        self.assertEqual(np.argmax(np.abs(np.fft.rfft(u_star[:, 32] - np.mean(u_star[:, 32])))), 4)
        self.assertAlmostEqual(np.max(np.abs(divergence(u_star, np.zeros_like(u_star), grid))),
                               6.122934894263604, delta=1e-10)
        self.assertLess(np.max(np.abs(divergence(u0, v0, grid))), case2.INITIAL_DIV_LIMIT)
        self.assertAlmostEqual(np.max(np.abs(v0)), 0.2002230661670199, delta=1e-10)
        self.assertAlmostEqual(np.mean(u0), 0.5, delta=1e-14)
        np.testing.assert_array_equal(p0, np.zeros_like(u0))

    def test_passo_constante_e_tempos_solicitados(self):
        grid, _, _, u0, v0, _ = case2.prepare_case(16, 16)
        dt_cfl, dt, minimum = case2.choose_time_step(u0, v0, grid)
        self.assertLessEqual(dt, dt_cfl)
        self.assertAlmostEqual(minimum * dt, 0.025, delta=1e-15)
        result = self.result
        self.assertEqual(len(result["records"]), 35 * result["steps_per_interval"] + 1)
        self.assertEqual(tuple(result["snapshots"]), case2.SNAPSHOT_TIMES)
        self.assertTrue(all(record["dt"] == result["dt"] for record in result["records"]))
        for requested, snapshot in result["snapshots"].items():
            self.assertAlmostEqual(snapshot["time"], requested, delta=case2.TIME_LIMIT)
            for field in ("u", "v", "p", "omega"):
                self.assertEqual(snapshot[field].shape, (16, 16))
                self.assertTrue(np.isfinite(snapshot[field]).all())

    def test_primeiro_passo_concorda_com_solver_direto(self):
        grid, _, _, u0, v0, p0 = case2.prepare_case(16, 16)
        direct, _ = solve_navier_stokes(u0, v0, p0, grid, self.result["dt"], case2.RE, 1)
        shared = self.result["first_step"]
        for field in ("u", "v", "p", "Hu_anterior", "Hv_anterior"):
            np.testing.assert_array_equal(shared[field], direct[field])
        self.assertEqual(shared["tempo"], direct["tempo"])
        self.assertEqual(shared["iteracao"], direct["iteracao"])

    def test_diagnosticos_finitos_e_limites(self):
        records = self.result["records"]
        self.assertTrue(all(np.isfinite(value) for row in records for value in row.values()))
        self.assertLess(max(row["div_max"] for row in records), case2.DIV_LIMIT)
        self.assertLessEqual(max(row["cfl"] for row in records), case2.CFL * (1 + case2.CFL_MARGIN))
        self.assertLess(max(abs(row["u_mean"] - records[0]["u_mean"]) for row in records),
                        case2.MEAN_LIMIT)
        self.assertLess(max(abs(row["v_mean"] - records[0]["v_mean"]) for row in records),
                        case2.MEAN_LIMIT)

    def test_pressao_nao_finita_falha_explicitamente(self):
        grid, _, _, u0, v0, _ = case2.prepare_case(16, 16)
        _, _, minimum = case2.choose_time_step(u0, v0, grid)
        original = common.advance_step

        def invalid_pressure(*args):
            state = original(*args)
            state["p"][0, 0] = np.nan
            return state

        with patch.object(common, "advance_step", side_effect=invalid_pressure):
            with self.assertRaisesRegex(FloatingPointError, "Campo p não finito"):
                case2.simulate_case(nx=16, ny=16, intervals=1,
                                    steps_per_interval=2 * minimum)

    def test_exportacao_e_gif(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            common.export_results(case2.CONFIG, self.result, path)
            with (path / "configuracao.json").open(encoding="utf-8") as file:
                config = json.load(file)
            self.assertEqual(config["requested_times"], list(case2.SNAPSHOT_TIMES))
            self.assertEqual(config["n_steps"], len(self.result["records"]) - 1)
            self.assertEqual(config["initial_divergence_limit"], case2.INITIAL_DIV_LIMIT)
            with np.load(path / "campos.npz") as fields:
                self.assertEqual(fields["omega"].shape, (4, 16, 16))
                self.assertEqual(fields["animation_omega"].shape[0],
                                 len(self.result["animation"]))
                self.assertAlmostEqual(fields["animation_times"][-1], case2.T_FINAL,
                                       delta=case2.TIME_LIMIT)
            gif = common.plot_animation(case2.CONFIG, self.result, path)
            with Image.open(gif) as image:
                self.assertEqual(image.n_frames, len(self.result["animation"]))
                self.assertEqual(image.format, "GIF")

    def test_comparacao_usa_tempos_comuns_sem_alterar_caso1(self):
        grid, _, _, u0, v0, _ = case1.prepare_case(16, 16)
        _, _, minimum = case1.choose_time_step(u0, v0, grid)
        first = case1.simulate_case(nx=16, ny=16, intervals=3,
                                    steps_per_interval=2 * minimum)
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source, target = base / "caso1", base / "caso2"
            case1.export_results(first, source)
            table, figure = case2.compare_cases(self.result, target, source)
            self.assertTrue(figure.is_file())
            with table.open(encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 6)
            self.assertEqual({float(row["tempo"]) for row in rows}, {0.0, 0.15, 0.45})
            self.assertEqual({row["caso"] for row in rows}, {"caso1", "caso2"})
            self.assertTrue(all(np.isfinite(float(row["enstrofia_media"])) for row in rows))


if __name__ == "__main__":
    unittest.main()
