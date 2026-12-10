"""Testes da integração e das saídas do dipolo de vórtices, caso 3."""

import csv
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

from experiments.solver.comum import kelvin_helmholtz_common as common
from experiments.solver.simulacao import simula_vortex_dipole_caso3 as case3
from src.python.navier_stokes import solve_navier_stokes
from src.python.operators import divergence, vorticity


class VortexDipoleCaso3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.times = (0.0, 0.075, 0.15, 0.3)
        cls.result = case3.simulate_case(nx=16, ny=16, n_steps=8,
                                         t_final=0.3, snapshot_times=cls.times)

    def test_parametros_e_condicao_inicial(self):
        self.assertEqual((case3.LX, case3.LY, case3.NX, case3.NY), (1.0, 1.0, 64, 64))
        self.assertEqual((case3.RE, case3.CFL, case3.PSI0, case3.A),
                         (1000.0, 0.4, 0.01, 0.05))
        self.assertEqual(case3.SNAPSHOT_TIMES, (0.0, 0.070822, 0.92068, 2.0538))
        grid, us, vs, u0, v0, p0 = case3.prepare_case()
        self.assertEqual((grid["dx"], grid["dy"]), (0.015625, 0.015625))
        self.assertTrue(all(field.dtype == np.float64 and field.shape == (64, 64)
                            and np.isfinite(field).all()
                            for field in (us, vs, u0, v0, p0)))
        self.assertLess(np.max(np.abs(divergence(u0, v0, grid))), case3.INITIAL_DIV_LIMIT)
        np.testing.assert_array_equal(p0, np.zeros_like(p0))
        self.assertGreater(u0[16, 32], 0)
        self.assertLess(abs(np.mean(u0) - np.mean(us)), case3.MEAN_LIMIT)
        self.assertLess(abs(np.mean(v0) - np.mean(vs)), case3.MEAN_LIMIT)
        self.assertGreater(np.max(np.abs(us - u0)), 0)

    def test_passo_constante_snapshots_e_frames_reais(self):
        result = self.result
        self.assertEqual(result["n_steps"], 8)
        self.assertEqual(len(result["records"]), 9)
        self.assertEqual(tuple(result["snapshots"]), self.times)
        self.assertTrue(all(row["dt"] == result["dt"] for row in result["records"]))
        self.assertLessEqual(result["dt"], result["dt_cfl"])
        self.assertAlmostEqual(result["records"][-1]["time"], 0.3, delta=case3.TIME_LIMIT)
        self.assertEqual([item["step"] for item in result["animation"]], list(range(9)))
        for requested, item in result["snapshots"].items():
            self.assertLessEqual(abs(item["time"] - requested), result["dt"] / 2 + case3.TIME_LIMIT)
            self.assertEqual(item["step"], round(requested / result["dt"]))
            self.assertTrue(all(item[field].shape == (16, 16) for field in ("u", "v", "p", "omega")))
            np.testing.assert_array_equal(item["omega"],
                                          vorticity(item["u"], item["v"], result["grid"]))

    def test_primeiro_passo_e_evolucao(self):
        grid, _, _, u0, v0, p0 = case3.prepare_case(16, 16)
        direct, _ = solve_navier_stokes(u0, v0, p0, grid, self.result["dt"], case3.RE, 1)
        first = self.result["first_step"]
        for key in ("u", "v", "p", "Hu_anterior", "Hv_anterior"):
            np.testing.assert_array_equal(first[key], direct[key])
        initial = self.result["snapshots"][0.0]
        final = self.result["snapshots"][0.3]
        for field in ("u", "v", "omega"):
            self.assertGreater(np.max(np.abs(final[field] - initial[field])), 1e-5)
        self.assertEqual(first["iteracao"], 1)
        self.assertEqual(self.result["records"][-1]["step"], 8)

    def test_diagnosticos_e_nucleos(self):
        records = self.result["records"]
        self.assertTrue(all(np.isfinite(value) for row in records for value in row.values()))
        self.assertLess(max(row["div_max"] for row in records), case3.DIV_LIMIT)
        self.assertLessEqual(max(row["cfl"] for row in records), case3.CFL * (1 + case3.CFL_MARGIN))
        for component in ("u", "v"):
            self.assertLess(max(abs(row[f"{component}_mean"] - records[0][f"{component}_mean"])
                                for row in records), case3.MEAN_LIMIT)
        self.assertTrue(all(row["omega_max"] > 0 > row["omega_min"] for row in records))
        for row in records:
            self.assertAlmostEqual(row["displacement_x"],
                                   row["x_dipole"] - records[0]["x_dipole"])

    def test_desenrolamento_periodico(self):
        grid = self.result["grid"]
        omega = np.zeros((16, 16))
        omega[15, 9], omega[0, 7] = 2.0, -2.0
        first = case3.core_positions(omega, grid)
        self.assertAlmostEqual(first["x_dipole_wrapped"], 0.96875)
        moved = np.zeros_like(omega)
        moved[0, 9], moved[1, 7] = 2.0, -2.0
        second = case3.core_positions(moved, grid, first)
        self.assertAlmostEqual(second["x_dipole"], 1.03125)
        self.assertAlmostEqual(second["x_dipole"] - first["x_dipole"], 0.0625)

    def test_tempos_ambiguos_e_passo_invalido(self):
        with self.assertRaisesRegex(ValueError, "distintos"):
            case3.schedule_snapshots(0.2, 2, (0.0, 0.07, 0.2, 0.4))
        grid, _, _, u0, v0, _ = case3.prepare_case(16, 16)
        with self.assertRaisesRegex(ValueError, "CFL"):
            case3.choose_time_step(u0, v0, grid, n_steps=1)

    def test_ensaio_alternativo_usa_intensidade_e_metadados_proprios(self):
        with self.assertRaisesRegex(ValueError, "saída principal"):
            case3.run_case(output=case3.OUTPUT, psi0=0.01)
        with self.assertRaisesRegex(ValueError, "diretório"):
            case3.run_case(psi0=0.05)
        original = case3.prepare_case(16, 16)
        alternative = case3.prepare_case(16, 16, psi0=0.1)
        for field in (1, 2, 3, 4):
            np.testing.assert_allclose(alternative[field], 10 * original[field],
                                       rtol=0, atol=1e-14)
        result = case3.simulate_case(nx=16, ny=16, n_steps=8, t_final=0.03,
                                     snapshot_times=(0.0, 0.0075, 0.015, 0.03), psi0=0.1)
        self.assertEqual(result["psi0"], 0.1)
        self.assertGreater(np.max(np.abs(result["snapshots"][0.03]["omega"]
                                         - result["snapshots"][0.0]["omega"])), 1e-5)
        with tempfile.TemporaryDirectory() as directory:
            case3.export_results(result, directory)
            config = json.loads((Path(directory) / "configuracao.json").read_text(encoding="utf-8"))
            self.assertEqual(config["psi0"], 0.1)
            self.assertEqual([v["psi0"] for v in config["vortices"]], [0.1, -0.1])

    def test_exportacao_figuras_e_gif(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            case3.export_results(self.result, output, elapsed_seconds=1.2,
                                 attempts=({"n_steps": 8, "cfl_max": 0.1},))
            config = json.loads((output / "configuracao.json").read_text(encoding="utf-8"))
            self.assertEqual(config["requested_times"], list(self.times))
            self.assertEqual(config["n_steps"], 8)
            with (output / "diagnosticos.csv").open(encoding="utf-8", newline="") as file:
                self.assertEqual(len(list(csv.DictReader(file))), 9)
            with (output / "trajetoria_dipolo.csv").open(encoding="utf-8", newline="") as file:
                self.assertEqual(len(list(csv.DictReader(file))), 9)
            with np.load(output / "campos.npz") as fields:
                self.assertEqual(fields["omega"].shape, (4, 16, 16))
                np.testing.assert_array_equal(fields["omega"][0],
                                              self.result["snapshots"][0.0]["omega"])
            with np.load(output / "frames_animacao.npz") as frames:
                self.assertEqual(frames["omega"].shape, (9, 16, 16))
                self.assertAlmostEqual(frames["times"][-1], 0.3)
            case3.plot_results(self.result, output)
            self.assertEqual(len(list((output / "figuras").glob("*.png"))), 12)
            animation_config = SimpleNamespace(**vars(case3.PLOT_CONFIG))
            animation_config.snapshot_times = self.times
            gif = common.plot_animation(animation_config, self.result, output)
            with Image.open(gif) as image:
                self.assertEqual(image.format, "GIF")
                self.assertEqual(image.n_frames, 9)


if __name__ == "__main__":
    unittest.main()
