"""Ciclo de vida de uma execução Taylor–Green Fortran por processo separado."""

import json
import os
import re
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .solver_adapter import frame_data, initial_fields, plot_field, validate_config, write_input
from .run_identity import run_identity


def component_path():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "bin" / "run_component.exe"
    return Path(__file__).resolve().parents[2] / "build" / "release" / "run_component.exe"


def default_runs_root():
    local = os.environ.get("LOCALAPPDATA")
    return (Path(local) if local else Path.home() / "AppData" / "Local") / "NS-Sim" / "runs"


class SimulationManager:
    def __init__(self, runs_root=None, executable=None):
        self.runs_root = (Path(runs_root) if runs_root else default_runs_root()).resolve()
        self.executable = Path(executable) if executable else component_path()
        self.runs = {}

    def start(self, raw):
        config = validate_config(raw)
        if not self.executable.is_file():
            raise FileNotFoundError(f"run_component não encontrado: {self.executable}")
        run_id = uuid.uuid4().hex
        directory = self.runs_root / run_id
        directory.mkdir(parents=True, exist_ok=False)
        frames = directory / "frames"
        frames.mkdir()
        grid, u, v, p = initial_fields(config)
        write_input(directory / "entrada.bin", (u, v, p))
        n = config["n"]
        nml = (f"&componente nome='solve_navier_stokes', lx={2*3.141592653589793:.17g}, "
               f"ly={2*3.141592653589793:.17g}, nx={n}, ny={n}, "
               f"dt={config['dt']:.17g}, re={config['re']:.17g}, "
               f"n_steps={config['steps']}, snapshot_stride={config['stride']}, "
               f"snapshot_dir='frames' /\n")
        (directory / "componente.nml").write_text(nml, encoding="ascii")
        metadata = dict(id=run_id, case="Taylor–Green", solver="Fortran", config=config,
                        precision="real64", shape=[n, n], status="queued",
                        created_at=datetime.now(timezone.utc).isoformat(),
                        provenance=run_identity(self.executable),
                        files=dict(input="entrada.bin", output="saida.bin", frames="frames"))
        (directory / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        stdout = (directory / "stdout.log").open("w", encoding="utf-8")
        stderr = (directory / "stderr.log").open("w", encoding="utf-8")
        try:
            process = subprocess.Popen(
                [str(self.executable), "componente.nml", "entrada.bin", "saida.bin"],
                cwd=directory, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        except Exception:
            stdout.close()
            stderr.close()
            metadata["status"] = "failed"
            (directory / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
            raise
        self.runs[run_id] = dict(directory=directory, process=process, stdout=stdout,
                                 stderr=stderr, config=config, grid=grid, status="running")
        metadata["status"] = "running"
        metadata["pid"] = process.pid
        (directory / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        return dict(id=run_id, status="running")

    def _run(self, run_id):
        if not isinstance(run_id, str) or not re.fullmatch(r"[0-9a-f]{32}", run_id) or run_id not in self.runs:
            raise ValueError("Execução desconhecida nesta sessão.")
        return self.runs[run_id]

    def status(self, run_id):
        run = self._run(run_id)
        process = run["process"]
        if run["status"] == "running" and process.poll() is not None:
            for key in ("stdout", "stderr"):
                run[key].close()
            n = run["config"]["n"]
            expected = (5*n*n + 13*(run["config"]["steps"] + 1)) * 8
            output = run["directory"] / "saida.bin"
            stdout_text = (run["directory"] / "stdout.log").read_text(encoding="utf-8", errors="replace")
            run["status"] = ("completed" if process.returncode == 0 and "stat 0" in stdout_text.splitlines()
                             and output.is_file() and output.stat().st_size == expected else "failed")
            metadata_path = run["directory"] / "metadata.json"
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            metadata["status"] = run["status"]
            metadata["ended_at"] = datetime.now(timezone.utc).isoformat()
            metadata["returncode"] = process.returncode
            metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        steps = sorted(int(path.stem.split("_")[1]) for path in (run["directory"] / "frames").glob("frame_*.ready"))
        result = dict(id=run_id, status=run["status"], completed_step=steps[-1] if steps else None,
                      total_steps=run["config"]["steps"], frames=steps,
                      progress=steps[-1] / run["config"]["steps"] if steps else None)
        if run["status"] == "failed":
            logs = ((run["directory"] / "stderr.log").read_text(encoding="utf-8", errors="replace")
                    + (run["directory"] / "stdout.log").read_text(encoding="utf-8", errors="replace"))
            result["error"] = logs[-1200:] or "O processo Fortran falhou."
        return result

    def frame(self, run_id, step):
        run = self._run(run_id)
        if not isinstance(step, int) or step < 0 or step > run["config"]["steps"]:
            raise ValueError("Passo inválido.")
        path = run["directory"] / "frames" / f"frame_{step:08d}"
        if not path.with_suffix(".ready").is_file():
            raise ValueError("Snapshot ainda não publicado.")
        fields, diagnostics = frame_data(path.with_suffix(".bin"), run["config"]["n"])
        return plot_field(fields[3], run["grid"], step, diagnostics[1])

    def cancel(self, run_id):
        run = self._run(run_id)
        self.status(run_id)
        if run["status"] != "running":
            return self.status(run_id)
        process = run["process"]
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)
        for key in ("stdout", "stderr"):
            run[key].close()
        run["status"] = "cancelled"
        metadata_path = run["directory"] / "metadata.json"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        metadata["status"] = "cancelled"
        metadata["ended_at"] = datetime.now(timezone.utc).isoformat()
        metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        return self.status(run_id)
