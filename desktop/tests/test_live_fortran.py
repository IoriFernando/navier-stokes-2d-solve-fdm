"""Aceite do Marco 3: frames reais, equivalência, falha e cancelamento."""

import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from desktop.backend.simulation_manager import SimulationManager
from desktop.backend.solver_adapter import initial_fields, preview, validate_config
from experiments.solver.validacao.valida_taylor_green import solucao_analitica


class LiveFortranTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path("build").resolve())
        self.manager = SimulationManager(runs_root=self.temp.name)

    def tearDown(self):
        for run_id in list(self.manager.runs):
            self.manager.cancel(run_id)
        self.temp.cleanup()

    def wait_done(self, run_id, limit=45):
        deadline = time.monotonic() + limit
        while time.monotonic() < deadline:
            status = self.manager.status(run_id)
            if status["status"] != "running":
                return status
            time.sleep(0.05)
        self.fail("Solver excedeu o limite de tempo do teste.")

    def test_preview_and_validation(self):
        config = dict(n=32, re=10, dt=0.01, steps=20, stride=2)
        grid, u, v, p = initial_fields(config)
        reference = solucao_analitica(grid, 0, config["re"])
        for name, actual in (("u", u), ("v", v), ("p", p)):
            np.testing.assert_array_equal(actual, reference[name])
        self.assertEqual(np.shape(preview(config)["z"]), (32, 32))
        with self.assertRaises(ValueError):
            validate_config(dict(config, dt=1.0))
        with self.assertRaises(ValueError):
            validate_config(dict(config, steps=20.5))

    def test_live_and_final_equivalence(self):
        config = dict(n=64, re=10, dt=0.01, steps=500, stride=20)
        run_id = self.manager.start(config)["id"]
        saw_live = False
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            status = self.manager.status(run_id)
            if status["frames"] and status["status"] == "running":
                saw_live = True
                frame = self.manager.frame(run_id, status["frames"][-1])
                self.assertEqual(frame["step"], status["frames"][-1])
                self.assertAlmostEqual(frame["time"], frame["step"] * config["dt"], places=10)
                break
            if status["status"] != "running":
                break
            time.sleep(0.01)
        self.assertTrue(saw_live, "Nenhum snapshot publicado antes do término.")
        status = self.wait_done(run_id)
        self.assertEqual(status["status"], "completed", status.get("error"))
        self.assertEqual(status["frames"][0], 0)
        self.assertEqual(status["frames"][-1], config["steps"])

        # Mesmo executável, mesma entrada, instrumentação desativada por padrão.
        run = self.manager.runs[run_id]
        directory = run["directory"]
        plain = directory / "plain.nml"
        plain.write_text((directory / "componente.nml").read_text(encoding="ascii")
                         .replace(", snapshot_stride=20, snapshot_dir='frames'", ""), encoding="ascii")
        import subprocess
        process = subprocess.run([str(self.manager.executable), plain.name, "entrada.bin", "plain.bin"],
                                 cwd=directory, capture_output=True, text=True, timeout=45, check=False)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("stat 0", process.stdout.splitlines())
        streamed = np.fromfile(directory / "saida.bin", dtype="<f8")
        baseline = np.fromfile(directory / "plain.bin", dtype="<f8")
        tolerance = 64 * config["steps"] * np.finfo(float).eps
        np.testing.assert_allclose(streamed, baseline, rtol=tolerance, atol=tolerance)

    def test_process_failure(self):
        config = dict(n=16, re=10, dt=0.01, steps=5, stride=1)
        with patch("desktop.backend.simulation_manager.write_input", lambda path, fields: Path(path).touch()):
            run_id = self.manager.start(config)["id"]
        status = self.wait_done(run_id)
        self.assertEqual(status["status"], "failed")
        self.assertTrue(status["error"])

    def test_cancel(self):
        config = dict(n=128, re=10, dt=0.005, steps=2000, stride=50)
        run_id = self.manager.start(config)["id"]
        status = self.manager.cancel(run_id)
        self.assertEqual(status["status"], "cancelled")
        self.assertIsNotNone(self.manager.runs[run_id]["process"].poll())


if __name__ == "__main__":
    unittest.main()
