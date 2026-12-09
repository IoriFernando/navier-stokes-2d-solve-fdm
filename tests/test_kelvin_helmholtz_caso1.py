"""Ensaios curtos da simulação do caso 1 de Kelvin–Helmholtz."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from experiments.solver.simulacao import simula_kelvin_helmholtz_caso1 as kh
from src.python.navier_stokes import solve_navier_stokes
from src.python.operators import divergence, vorticity


class TestKelvinHelmholtzCaso1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        grid, _, _, u0, v0, _ = kh.prepare_case(16, 16)
        _, _, minimum = kh.choose_time_step(u0, v0, grid)
        cls.result = kh.simulate_case(nx=16, ny=16, intervals=3,
                                      steps_per_interval=minimum + 1)

    def test_configuracao_do_caso_1(self):
        self.assertEqual((kh.LX, kh.LY, kh.NX, kh.NY), (2.0, 1.0, 64, 64))
        self.assertEqual((kh.RE, kh.CFL), (1000.0, 0.2))
        self.assertEqual((kh.U0, kh.PJ, kh.RJ, kh.AX, kh.LAMBDA_X),
                         (1.0, 20.0, 0.25, 0.5, 1.0))
        self.assertEqual(kh.SNAPSHOT_INTERVALS, (0, 1, 3, 7))

    def test_inicializacao_solenoidal_e_pressao_nula(self):
        grid, u_star, v_star, u0, v0, p0 = kh.prepare_case(16, 16)
        self.assertEqual((grid["dx"], grid["dy"]), (0.125, 0.0625))
        self.assertLess(np.max(np.abs(divergence(u0, v0, grid))), 1e-12)
        self.assertAlmostEqual(np.mean(u0), 0.5, delta=1e-14)
        self.assertAlmostEqual(np.mean(v0), 0.0, delta=1e-14)
        np.testing.assert_array_equal(p0, np.zeros_like(u0))
        self.assertGreater(np.max(np.abs(u0 - u_star)), 0.01)
        np.testing.assert_array_equal(v_star, np.zeros_like(v_star))

    def test_passo_constante_respeita_cfl_inicial(self):
        grid, _, _, u0, v0, _ = kh.prepare_case(16, 16)
        dt_cfl, dt, count = kh.choose_time_step(u0, v0, grid)
        self.assertGreater(dt_cfl, 0)
        self.assertGreater(dt, 0)
        self.assertLessEqual(dt, dt_cfl)
        self.assertAlmostEqual(count * dt, 0.15, delta=1e-15)

    def test_primeiro_passo_concorda_com_solver(self):
        grid, _, _, u0, v0, p0 = kh.prepare_case(16, 16)
        _, dt, _ = kh.choose_time_step(u0, v0, grid)
        state, data = solve_navier_stokes(u0, v0, p0, grid, dt, kh.RE, 1)
        self.assertEqual(len(data), 2)
        self.assertEqual(state["iteracao"], 1)
        self.assertIsNotNone(state["Hu_anterior"])
        self.assertIsNotNone(state["Hv_anterior"])
        self.assertGreater(np.max(np.abs(state["u"] - u0)), 0)
        self.assertLess(np.max(np.abs(divergence(state["u"], state["v"], grid))), kh.DIV_LIMIT)

    def test_multiplos_passos_finitos_e_medias_conservadas(self):
        data = self.result["records"]
        self.assertEqual(len(data), 3 * self.result["steps_per_interval"] + 1)
        self.assertEqual([record["step"] for record in data], list(range(len(data))))
        self.assertTrue(all(np.isfinite(value) for record in data for value in record.values()))
        self.assertLess(max(record["div_max"] for record in data), kh.DIV_LIMIT)
        self.assertLess(max(record["cfl"] for record in data), kh.CFL * (1 + kh.CFL_MARGIN))
        self.assertLess(max(abs(record["u_mean"] - data[0]["u_mean"]) for record in data), kh.MEAN_LIMIT)
        self.assertLess(max(abs(record["v_mean"] - data[0]["v_mean"]) for record in data), kh.MEAN_LIMIT)
        self.assertGreater(abs(data[-1]["enstrophy"] - data[0]["enstrophy"]), 1e-5)

    def test_vorticidade_nos_vertices(self):
        grid = self.result["grid"]
        item = self.result["snapshots"][0.45]
        omega = vorticity(item["u"], item["v"], grid)
        expected = ((item["v"] - np.roll(item["v"], 1, axis=0)) / grid["dx"]
                    - (item["u"] - np.roll(item["u"], 1, axis=1)) / grid["dy"])
        np.testing.assert_array_equal(omega, expected)
        np.testing.assert_array_equal(item["omega"], expected)
        self.assertEqual(omega.shape, (16, 16))

    def test_snapshots_nos_tempos_pedidos(self):
        self.assertEqual(tuple(self.result["snapshots"]), (0.0, 0.15, 0.45))
        for requested, item in self.result["snapshots"].items():
            self.assertAlmostEqual(item["time"], requested, delta=kh.TIME_LIMIT)
            for field in ("u", "v", "p", "omega"):
                self.assertEqual(item[field].shape, (16, 16))
                self.assertEqual(item[field].dtype, np.float64)
                self.assertTrue(np.isfinite(item[field]).all())

    def test_exportacao_csv_json_e_npz(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            kh.export_results(self.result, path, elapsed_seconds=1.25)
            with (path / "configuracao.json").open(encoding="utf-8") as file:
                config = json.load(file)
            self.assertEqual(config["n_steps"], len(self.result["records"]) - 1)
            self.assertEqual(config["requested_times"], [0.0, 0.15, 0.45])
            with (path / "diagnosticos.csv").open(encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), len(self.result["records"]))
            self.assertEqual(int(rows[-1]["step"]), config["n_steps"])
            with np.load(path / "campos.npz") as fields:
                np.testing.assert_allclose(fields["times"], [0.0, 0.15, 0.45], rtol=0,
                                           atol=kh.TIME_LIMIT)
                self.assertEqual(fields["u"].shape, (3, 16, 16))
                self.assertEqual(fields["omega"].shape, (3, 16, 16))
                np.testing.assert_array_equal(fields["u_original"], self.result["original"][0])

    def test_figuras_exportadas(self):
        with tempfile.TemporaryDirectory() as directory:
            kh.plot_results(self.result, directory)
            figures = list((Path(directory) / "figuras").glob("*.png"))
            self.assertEqual(len(figures), 8)
            self.assertTrue(all(path.stat().st_size > 0 for path in figures))

    def test_gif_vai_de_0_a_1_05_com_quadros_calculados(self):
        grid, _, _, u0, v0, _ = kh.prepare_case(16, 16)
        _, _, minimum = kh.choose_time_step(u0, v0, grid)
        steps = 2 * minimum
        result = kh.simulate_case(nx=16, ny=16, steps_per_interval=steps)
        frames = result["animation"]
        sampled_steps = list(range(0, 7 * steps + 1, kh.ANIMATION_STRIDE))
        if sampled_steps[-1] != 7 * steps:
            sampled_steps.append(7 * steps)
        self.assertEqual(len(frames), len(sampled_steps))
        self.assertAlmostEqual(frames[0]["time"], 0.0, delta=kh.TIME_LIMIT)
        self.assertAlmostEqual(frames[-1]["time"], 1.05, delta=kh.TIME_LIMIT)
        np.testing.assert_allclose([frame["time"] for frame in frames],
                                   np.array(sampled_steps) * result["dt"], rtol=0,
                                   atol=kh.TIME_LIMIT)
        self.assertTrue(all(frame["omega"].shape == (16, 16) for frame in frames))
        spatial_correlation = np.corrcoef(frames[0]["omega"].ravel(),
                                          frames[-1]["omega"].ravel())[0, 1]
        self.assertLess(spatial_correlation, 0.9)
        with tempfile.TemporaryDirectory() as directory:
            path = kh.plot_animation(result, directory)
            self.assertEqual(path.name, "vorticidade_t000_t105.gif")
            with Image.open(path) as gif:
                self.assertEqual(gif.n_frames, len(frames))
                self.assertEqual(gif.format, "GIF")
            kh.export_results(result, directory)
            with np.load(Path(directory) / "campos.npz") as fields:
                self.assertEqual(fields["animation_omega"].shape, (len(frames), 16, 16))
                np.testing.assert_allclose(fields["animation_times"],
                                           [frame["time"] for frame in frames], rtol=0, atol=0)


if __name__ == "__main__":
    unittest.main()
