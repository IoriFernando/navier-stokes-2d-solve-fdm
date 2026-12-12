"""Pareamento de frames Python e Fortran nos casos validados."""

import json
import math
import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from experiments.solver.comum import passive_scalar_common as physical_cases

from .python_runner import read_frame
from .run_identity import run_identity
from .simulation_manager import SimulationManager, default_runs_root
from .solver_adapter import (PERIOD, frame_data, official_case, plot_named_field,
                             repository_data, validate_config)

EPS = np.finfo(np.float64).eps
FIELDS = ("u", "v", "p", "omega")


def compare_fields(config, grid, step, field, py_fields, py_time, ft_fields, ft_time):
    """Diferença apenas para estados compatíveis e com referência comum."""
    n = config["n"]
    if (field not in FIELDS or not math.isfinite(py_time) or not math.isfinite(ft_time) or
            abs(py_time-ft_time) > 64*EPS*max(1.0, abs(py_time), abs(ft_time)) or
            len(py_fields) != 4 or len(ft_fields) != 4 or
            any(a.shape != b.shape or a.shape != (n, n) for a, b in zip(py_fields, ft_fields))):
        raise ValueError("Tempos ou malhas incompatíveis; diferença indisponível.")
    index = FIELDS.index(field)
    python_values = py_fields[index].copy()
    fortran_values = ft_fields[index].copy()
    if field == "p":
        python_values -= np.mean(python_values)
        fortran_values -= np.mean(fortran_values)
    if not (np.isfinite(python_values).all() and np.isfinite(fortran_values).all()):
        raise ValueError("Campo com valores não finitos.")
    delta = fortran_values - python_values
    max_abs = float(np.max(np.abs(delta)))
    reference = float(np.max(np.abs(python_values)))
    relative = max_abs / reference if reference else max_abs
    if config["case"] == "taylor_green":
        tolerance = 64*max(1, step)*EPS
        source = "64·max(1, passo)·eps; testes Taylor–Green"
    else:
        calibration = repository_data(Path("experiments/fortran/resultados/calibracao_trajetoria/calibracao_trajetoria.json"))
        limit = json.loads(calibration.read_text(encoding="utf-8"))["limites_trajetoria"][config["case"]]["limite_relativo"]
        tolerance = 64*EPS if step == 0 else limit
        source = "calibração da trajetória Fortran × Python; configuração oficial"
    tolerance = float(tolerance)
    scale = dict(min=float(min(np.min(python_values), np.min(fortran_values))),
                 max=float(max(np.max(python_values), np.max(fortran_values))))
    return dict(case=config["case"], step=step, time=py_time, field=field,
                python=plot_named_field(python_values, grid, field, step, py_time),
                fortran=plot_named_field(fortran_values, grid, field, step, ft_time),
                difference=plot_named_field(delta, grid, field, step, py_time),
                scale=scale, max_abs=max_abs, relative=relative, tolerance=tolerance,
                tolerance_source=source, within_tolerance=bool(relative <= tolerance),
                pressure_reference="média zero" if field == "p" else None)


def case_binary():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "bin" / "run_case.exe"
    return Path(__file__).resolve().parents[2] / "build" / "release" / "run_case.exe"


def selected_steps(steps, stride):
    return sorted(set([0, *range(stride, steps + 1, stride), steps]))


def physical_namelist(config, grid):
    case = config["case_number"]
    params = dict(caso=case, lx=grid["lx"], ly=grid["ly"], nx=grid["nx"], ny=grid["ny"],
                  re=config["re"], pe=physical_cases.PE, dt=config["dt"],
                  n_steps=config["steps"], psi0=config["psi0"] or 0.0,
                  n_snapshots=len(config["frame_steps"]))
    if case == 1:
        source = physical_cases.case1.CONFIG
        params.update(u0=source.u0, pj=source.pj, rj=source.rj,
                      ax=source.ax, lambda_x=source.lambda_x)
    entries = [f"{key}={value:.17g}" if isinstance(value, float) else f"{key}={value}"
               for key, value in params.items()]
    entries.append("snapshot_steps=" + ",".join(map(str, config["frame_steps"])))
    return "&caso_fisico " + ", ".join(entries) + " /\n"


def terminate(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)


class ComparisonManager:
    def __init__(self, runs_root=None, component=None, physical_binary=None, python_command=None):
        self.root = (Path(runs_root) if runs_root else default_runs_root()).resolve()
        self.fortran = SimulationManager(runs_root=self.root, executable=component)
        self.physical_binary = Path(physical_binary) if physical_binary else case_binary()
        if python_command is None:
            python_command = ([sys.executable] if getattr(sys, "frozen", False)
                              else [sys.executable, str(Path(__file__).resolve().parents[1] / "main.py")])
        self.python_command = list(map(str, python_command))
        self.runs = {}

    def cases(self):
        result = [{"id": "taylor_green", "title": "Taylor–Green", "editable": True}]
        for label, title in (("caso1", "Kelvin–Helmholtz · caso 1"),
                             ("caso3_001", "Dipolo · caso 3, ψ₀=0,01"),
                             ("caso4_001", "Colisão de dipolos · caso 4, ψ₀=0,01"),
                             ("caso4_01", "Colisão de dipolos · caso 4, ψ₀=0,1 (hipótese)")):
            config, _, _ = official_case(label)
            result.append(dict(id=label, title=title, editable=False,
                               n=config["n"], re=config["re"], dt=config["dt"],
                               steps=config["steps"], frame_steps=config["frame_steps"]))
        return result

    def start(self, raw):
        if not isinstance(raw, dict):
            raise ValueError("Configuração inválida.")
        case = raw.get("case")
        if case == "taylor_green":
            config = validate_config(raw)
            config["case"] = case
            config["frame_steps"] = selected_steps(config["steps"], config["stride"])
            from src.python.grid import create_grid
            grid = create_grid(PERIOD, PERIOD, config["n"], config["n"])
            start = self.fortran.start(raw)
            run_id = start["id"]
            directory = self.fortran.runs[run_id]["directory"]
            fortran_kind = "component"
            fortran_process = None
            fortran_streams = None
            source = directory / "entrada.bin"
        else:
            config, grid, _ = official_case(case)
            run_id = uuid.uuid4().hex
            directory = self.root / run_id
            directory.mkdir(parents=True, exist_ok=False)
            physical = directory / "fortran"
            physical.mkdir()
            (physical / "caso.nml").write_text(physical_namelist(config, grid), encoding="ascii")
            (physical / "entrada.bin").touch()
            if not self.physical_binary.is_file():
                raise FileNotFoundError(f"run_case não encontrado: {self.physical_binary}")
            stdout = (physical / "stdout.log").open("w", encoding="utf-8")
            stderr = (physical / "stderr.log").open("w", encoding="utf-8")
            try:
                fortran_process = subprocess.Popen(
                    [str(self.physical_binary), "caso.nml", "entrada.bin", "saida.bin"],
                    cwd=physical, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            except Exception:
                stdout.close(); stderr.close()
                raise
            fortran_kind = "physical"
            fortran_streams = (stdout, stderr)
            source = None
        python_dir = directory / "python"
        python_dir.mkdir()
        payload = dict(config=config, input=str(source) if source else None,
                       frames=str(python_dir / "frames"))
        payload_path = python_dir / "payload.json"
        payload_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        python_out = (python_dir / "stdout.log").open("w", encoding="utf-8")
        python_err = (python_dir / "stderr.log").open("w", encoding="utf-8")
        try:
            python_process = subprocess.Popen(
                [*self.python_command, "--python-solver", str(payload_path)],
                cwd=python_dir, stdin=subprocess.DEVNULL, stdout=python_out, stderr=python_err,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        except Exception:
            python_out.close(); python_err.close()
            if fortran_kind == "component": self.fortran.cancel(run_id)
            else:
                terminate(fortran_process)
                for stream in fortran_streams: stream.close()
            raise
        self.runs[run_id] = dict(config=config, grid=grid, directory=directory,
                                 fortran_kind=fortran_kind, fortran_process=fortran_process,
                                 fortran_streams=fortran_streams, fortran_status="running",
                                 python_process=python_process, python_streams=(python_out, python_err),
                                 python_status="running", cancelled=False, record_status="running")
        record = dict(schema_version=1, id=run_id, type="comparison", case=config["case"],
                      config=config, status="running", created_at=datetime.now(timezone.utc).isoformat(),
                      solvers=["Python", "Fortran"], fortran_kind=fortran_kind,
                      provenance=run_identity(self.fortran.executable if fortran_kind == "component"
                                              else self.physical_binary))
        (directory / "comparison.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        return dict(id=run_id, status="running", config=config)

    def _run(self, run_id):
        if not isinstance(run_id, str) or run_id not in self.runs:
            raise ValueError("Comparação desconhecida nesta sessão.")
        return self.runs[run_id]

    def status(self, run_id):
        run = self._run(run_id)
        config = run["config"]
        if run["fortran_kind"] == "component":
            fs = self.fortran.status(run_id)
            fortran_status, fortran_steps = fs["status"], fs["frames"]
            fortran_error = fs.get("error", "")
        else:
            process = run["fortran_process"]
            if run["fortran_status"] == "running" and process.poll() is not None:
                for stream in run["fortran_streams"]: stream.close()
                path = run["directory"] / "fortran" / "saida.bin"
                n = config["n"]
                expected = (21*(config["steps"]+1) + 5*n*n*len(config["frame_steps"])) * 8
                stdout = (run["directory"] / "fortran" / "stdout.log").read_text(encoding="utf-8", errors="replace")
                run["fortran_status"] = ("completed" if process.returncode == 0 and "stat 0" in stdout.splitlines()
                                         and path.is_file() and path.stat().st_size == expected else "failed")
            fortran_status = run["fortran_status"]
            fortran_steps = config["frame_steps"] if fortran_status == "completed" else []
            fortran_error = (run["directory"] / "fortran" / "stderr.log").read_text(encoding="utf-8", errors="replace")[-1200:] if fortran_status == "failed" else ""
        process = run["python_process"]
        if run["python_status"] == "running" and process.poll() is not None:
            for stream in run["python_streams"]: stream.close()
            run["python_status"] = "completed" if process.returncode == 0 else "failed"
        python_status = run["python_status"]
        python_frames = run["directory"] / "python" / "frames"
        python_steps = sorted(int(path.stem.split("_")[1]) for path in python_frames.glob("frame_*.ready"))
        aligned = sorted(set(fortran_steps) & set(python_steps))
        if run["cancelled"]:
            state = "cancelled"
        elif "failed" in (fortran_status, python_status):
            state = "failed"
            if fortran_status == "running": self.fortran.cancel(run_id) if run["fortran_kind"] == "component" else terminate(run["fortran_process"])
            if python_status == "running": terminate(process)
        elif fortran_status == python_status == "completed":
            state = "completed"
        else:
            state = "running"
        result = dict(id=run_id, status=state, case=config["case"], config=config,
                      python_status=python_status, fortran_status=fortran_status,
                      python_frames=python_steps, fortran_frames=fortran_steps,
                      aligned_frames=aligned, completed_step=aligned[-1] if aligned else None,
                      total_steps=config["steps"])
        if state == "failed":
            python_error = (run["directory"] / "python" / "stderr.log").read_text(encoding="utf-8", errors="replace")[-1200:]
            result["error"] = (fortran_error + "\n" + python_error).strip() or "Um solver falhou."
        if state != run["record_status"]:
            path = run["directory"] / "comparison.json"
            record = json.loads(path.read_text(encoding="utf-8"))
            record["status"] = state
            record["ended_at"] = datetime.now(timezone.utc).isoformat()
            record["python_status"] = python_status
            record["fortran_status"] = fortran_status
            if state == "failed": record["error"] = result["error"]
            path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
            run["record_status"] = state
        return result

    def _fortran_frame(self, run, step):
        config = run["config"]
        n = config["n"]
        if run["fortran_kind"] == "component":
            path = run["directory"] / "frames" / f"frame_{step:08d}.bin"
            fields, diag = frame_data(path, n)
            return fields, float(diag[1])
        path = run["directory"] / "fortran" / "saida.bin"
        data = np.fromfile(path, dtype="<f8")
        index = config["frame_steps"].index(step)
        offset = 21*(config["steps"]+1) + index*5*n*n
        fields = [data[offset+i*n*n:offset+(i+1)*n*n].reshape((n, n), order="F") for i in range(4)]
        time = float(data[21*step+1])
        return fields, time

    def frame(self, run_id, step, field):
        run = self._run(run_id)
        status = self.status(run_id)
        if type(step) is not int or step not in status["aligned_frames"] or field not in FIELDS:
            raise ValueError("Campo ou passo ainda não alinhado.")
        config = run["config"]
        n = config["n"]
        py_path = run["directory"] / "python" / "frames" / f"frame_{step:08d}.bin"
        py_fields, py_time = read_frame(py_path, n)
        ft_fields, ft_time = self._fortran_frame(run, step)
        return compare_fields(config, run["grid"], step, field,
                              py_fields, py_time, ft_fields, ft_time)

    def cancel(self, run_id):
        run = self._run(run_id)
        current = self.status(run_id)
        if current["status"] != "running": return current
        run["cancelled"] = True
        if run["fortran_kind"] == "component": self.fortran.cancel(run_id)
        else: terminate(run["fortran_process"])
        terminate(run["python_process"])
        return self.status(run_id)
