"""Aceite do Marco 6: reabertura, replay, exportação fiel e exclusão."""

import hashlib
import json
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from desktop.backend.comparison_manager import ComparisonManager
from desktop.backend.history_repository import HistoryRepository
from desktop.backend.simulation_manager import SimulationManager


class HistoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path("build").resolve())
        self.root = Path(self.temp.name) / "runs"
        self.exports = Path(self.temp.name) / "exports"
        self.single = SimulationManager(runs_root=self.root)
        self.comparison = ComparisonManager(runs_root=self.root)
        self.history = HistoryRepository(self.root, self.exports)

    def tearDown(self):
        for run_id in list(self.single.runs): self.single.cancel(run_id)
        for run_id in list(self.comparison.runs): self.comparison.cancel(run_id)
        self.temp.cleanup()

    def wait(self, manager, run_id):
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            result = manager.status(run_id)
            if result["status"] != "running": return result
            time.sleep(.05)
        self.fail("Execução excedeu o tempo limite.")

    def test_single_reopen_export_and_delete(self):
        run_id = self.single.start(dict(n=16, re=10, dt=.01, steps=10, stride=2))["id"]
        self.assertEqual(self.wait(self.single, run_id)["status"], "completed")
        restarted = HistoryRepository(self.root, self.exports)
        record = restarted.get_run(run_id)
        self.assertEqual((record["status"], record["frames"]), ("completed", [0, 2, 4, 6, 8, 10]))
        frame = restarted.get_frame(run_id, 10, "omega")
        self.assertEqual(frame["frame"]["step"], 10)
        self.assertAlmostEqual(frame["frame"]["time"], .1, places=12)
        exported = restarted.export_run(run_id)
        with zipfile.ZipFile(exported["path"]) as archive:
            manifest = json.loads(archive.read("export_manifest.json"))
            self.assertEqual(manifest["run"]["status"], "completed")
            for item in manifest["files"]:
                data = archive.read(item["path"])
                self.assertEqual(data, (self.root / run_id / item["path"]).read_bytes())
                self.assertEqual(item["sha256"], hashlib.sha256(data).hexdigest())
        with self.assertRaises(ValueError): restarted.delete_run(run_id)
        self.assertTrue(restarted.delete_run(run_id, confirmed=True)["deleted"])
        self.assertFalse((self.root / run_id).exists())
        with self.assertRaises(ValueError): restarted.get_run(run_id)

    def test_comparison_reopen_after_restart(self):
        run_id = self.comparison.start(dict(case="caso3_001"))["id"]
        self.assertEqual(self.wait(self.comparison, run_id)["status"], "completed")
        restarted = HistoryRepository(self.root, self.exports)
        record = restarted.get_run(run_id)
        self.assertEqual((record["type"], record["status"], record["frames"]),
                         ("comparison", "completed", [0, 1, 18, 40]))
        for field in ("u", "v", "p", "omega"):
            result = restarted.get_frame(run_id, 40, field)["comparison"]
            self.assertTrue(result["within_tolerance"], field)
            self.assertEqual(result["step"], 40)
        exported = restarted.export_run(run_id)
        with zipfile.ZipFile(exported["path"]) as archive:
            self.assertIn("comparison.json", archive.namelist())
            self.assertIn("fortran/caso.nml", archive.namelist())
            self.assertIn("fortran/saida.bin", archive.namelist())
            self.assertIn("python/payload.json", archive.namelist())
            self.assertEqual(archive.read("fortran/saida.bin"),
                             (self.root / run_id / "fortran" / "saida.bin").read_bytes())

    def test_failed_cancelled_and_interrupted_not_success(self):
        with patch("desktop.backend.simulation_manager.write_input", lambda path, fields: Path(path).touch()):
            failed_id = self.single.start(dict(n=16, re=10, dt=.01, steps=5, stride=1))["id"]
        self.assertEqual(self.wait(self.single, failed_id)["status"], "failed")
        cancelled_id = self.comparison.start(dict(case="taylor_green", n=128, re=10,
                                                   dt=.005, steps=2000, stride=50))["id"]
        self.assertEqual(self.comparison.cancel(cancelled_id)["status"], "cancelled")
        interrupted_id = "a" * 32
        interrupted = self.root / interrupted_id
        interrupted.mkdir()
        (interrupted / "metadata.json").write_text(json.dumps(dict(
            id=interrupted_id, case="Taylor–Green", status="running",
            config=dict(n=16, re=10, dt=.01, steps=5, stride=1))), encoding="utf-8")
        restarted = HistoryRepository(self.root, self.exports)
        states = {item["id"]: item["status"] for item in restarted.list_history()}
        self.assertEqual(states[failed_id], "failed")
        self.assertEqual(states[cancelled_id], "cancelled")
        self.assertEqual(states[interrupted_id], "failed")
        for run_id in (failed_id, cancelled_id, interrupted_id):
            with self.assertRaises(ValueError): restarted.get_frame(run_id, 0, "omega")
        with self.assertRaises(ValueError): restarted.delete_run("../" + failed_id, confirmed=True)

    def test_reopen_in_another_process(self):
        create = """import sys, time
from desktop.backend.simulation_manager import SimulationManager
m = SimulationManager(runs_root=sys.argv[1])
run_id = m.start(dict(n=16, re=10, dt=.01, steps=5, stride=1))['id']
for _ in range(100):
    if m.status(run_id)['status'] == 'completed': break
    time.sleep(.05)
else: raise RuntimeError('execução não concluiu')
print(run_id)
"""
        first = subprocess.run([sys.executable, "-B", "-c", create, str(self.root)],
                               capture_output=True, text=True, timeout=20, check=True)
        run_id = first.stdout.strip()
        reopen = """import sys
from desktop.backend.history_repository import HistoryRepository
h = HistoryRepository(sys.argv[1])
r = h.get_run(sys.argv[2])
assert r['status'] == 'completed' and r['frames'] == [0,1,2,3,4,5]
assert h.get_frame(sys.argv[2], 5, 'omega')['frame']['step'] == 5
print('reaberto')
"""
        second = subprocess.run([sys.executable, "-B", "-c", reopen, str(self.root), run_id],
                                capture_output=True, text=True, timeout=20, check=True)
        self.assertEqual(second.stdout.strip(), "reaberto")


if __name__ == "__main__":
    unittest.main()
