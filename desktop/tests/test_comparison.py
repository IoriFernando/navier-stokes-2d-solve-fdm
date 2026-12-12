"""Aceite do Marco 4 com as configurações oficiais e frames alinhados."""

import tempfile
import time
import unittest
import sys
from pathlib import Path

import numpy as np

from desktop.backend.comparison_manager import ComparisonManager


class ComparisonTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path("build").resolve())
        self.manager = ComparisonManager(runs_root=self.temp.name)

    def tearDown(self):
        for run_id in list(self.manager.runs):
            self.manager.cancel(run_id)
        self.temp.cleanup()

    def complete(self, config, timeout=45):
        run_id = self.manager.start(config)["id"]
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            status = self.manager.status(run_id)
            if status["status"] != "running":
                self.assertEqual(status["status"], "completed", status.get("error"))
                return run_id, status
            time.sleep(0.05)
        self.fail("Comparação excedeu o tempo limite.")

    def test_taylor_green_fields_and_mismatch(self):
        run_id, status = self.complete(dict(case="taylor_green", n=32, re=10, dt=.01,
                                            steps=20, stride=4))
        self.assertEqual(status["aligned_frames"], [0, 4, 8, 12, 16, 20])
        for field in ("u", "v", "p", "omega"):
            result = self.manager.frame(run_id, 20, field)
            self.assertTrue(result["within_tolerance"], (field, result["relative"]))
            self.assertAlmostEqual(result["python"]["time"], result["fortran"]["time"])
            self.assertEqual(result["python"]["x"], result["fortran"]["x"])
            self.assertEqual(result["python"]["y"], result["fortran"]["y"])
            if field == "p":
                self.assertAlmostEqual(float(np.mean(result["python"]["z"])), 0.0, places=14)
                self.assertEqual(result["pressure_reference"], "média zero")
        with self.assertRaises(ValueError):
            self.manager.frame(run_id, 3, "omega")
        path = self.manager.runs[run_id]["directory"] / "python" / "frames" / "frame_00000020.bin"
        with path.open("r+b") as stream:
            stream.seek(-8, 2)
            stream.write(np.asarray([100.0], dtype="<f8").tobytes())
        with self.assertRaisesRegex(ValueError, "Tempos ou malhas incompatíveis"):
            self.manager.frame(run_id, 20, "omega")

    def test_official_kh_and_dipoles(self):
        for case in ("caso1", "caso3_001", "caso4_001", "caso4_01"):
            with self.subTest(case=case):
                run_id, status = self.complete(dict(case=case))
                self.assertEqual(status["aligned_frames"], status["config"]["frame_steps"])
                for step in status["aligned_frames"]:
                    for field in ("u", "v", "p", "omega"):
                        result = self.manager.frame(run_id, step, field)
                        self.assertTrue(result["within_tolerance"],
                                        (case, step, field, result["relative"], result["tolerance"]))

    def test_cancel_both_processes(self):
        run_id = self.manager.start(dict(case="taylor_green", n=128, re=10,
                                         dt=.005, steps=2000, stride=50))["id"]
        status = self.manager.cancel(run_id)
        self.assertEqual(status["status"], "cancelled")
        self.assertIsNotNone(self.manager.runs[run_id]["python_process"].poll())
        self.assertIsNotNone(self.manager.fortran.runs[run_id]["process"].poll())

    def test_python_failure_is_reported(self):
        manager = ComparisonManager(runs_root=self.temp.name,
                                    python_command=[sys.executable, "-c", "raise RuntimeError('falha de teste')"])
        run_id = manager.start(dict(case="taylor_green", n=16, re=10, dt=.01,
                                    steps=20, stride=2))["id"]
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            status = manager.status(run_id)
            if status["status"] == "failed":
                break
            time.sleep(.05)
        else:
            self.fail("Falha do processo Python não foi observada.")
        self.assertIn("falha de teste", status["error"])
        manager.cancel(run_id)


if __name__ == "__main__":
    unittest.main()
