"""Histórico local e replay dos arquivos produzidos pelo aplicativo."""

import hashlib
import json
import os
import re
import shutil
import stat
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from src.python.grid import create_grid

from .comparison_manager import FIELDS, compare_fields
from .python_runner import read_frame
from .simulation_manager import default_runs_root
from .solver_adapter import PERIOD, frame_data, official_case, plot_named_field

ID_PATTERN = re.compile(r"[0-9a-f]{32}\Z")


def _published(directory):
    return sorted(int(path.stem.split("_")[1]) for path in directory.glob("frame_[0-9]*.ready"))


def _valid_output(path, expected, stdout):
    return (path.is_file() and path.stat().st_size == expected and stdout.is_file()
            and "stat 0" in stdout.read_text(encoding="utf-8", errors="replace").splitlines())


def _check_local_files(directory):
    """Recusa links e pontos de redirecionamento antes de exportar ou remover."""
    for base, folders, files in os.walk(directory, followlinks=False):
        for name in folders + files:
            path = Path(base) / name
            attributes = getattr(path.lstat(), "st_file_attributes", 0)
            if path.is_symlink() or attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
                raise ValueError("Link externo no diretório da execução.")


class HistoryRepository:
    def __init__(self, runs_root=None, exports_root=None):
        self.root = (Path(runs_root) if runs_root else default_runs_root()).resolve()
        self.exports = (Path(exports_root) if exports_root else self.root.parent / "exports").resolve()

    def _directory(self, run_id):
        if not isinstance(run_id, str) or not ID_PATTERN.fullmatch(run_id):
            raise ValueError("ID de execução inválido.")
        path = self.root / run_id
        if path.is_symlink() or path.resolve().parent != self.root or not path.is_dir():
            raise ValueError("Execução local não encontrada.")
        return path

    def _record(self, directory):
        comparison = directory / "comparison.json"
        payload = directory / "python" / "payload.json"
        if not comparison.is_file() and payload.is_file():
            previous = json.loads(payload.read_text(encoding="utf-8"))
            config = previous["config"]
            record = dict(schema_version=1, id=directory.name, type="comparison",
                          case=config["case"], config=config, status="running",
                          created_at=datetime.fromtimestamp(payload.stat().st_mtime, timezone.utc).isoformat(),
                          solvers=["Python", "Fortran"],
                          fortran_kind="physical" if (directory / "fortran").is_dir() else "component")
            comparison.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        path = comparison if comparison.is_file() else directory / "metadata.json"
        if not path.is_file():
            raise ValueError("Metadados de execução ausentes.")
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get("id") != directory.name or not isinstance(record.get("config"), dict):
            raise ValueError("Metadados de execução inválidos.")
        return path, record

    def _recover(self, directory, path, record):
        if record.get("status") not in ("running", "queued"):
            return record
        config = record["config"]
        n, steps = config["n"], config["steps"]
        if path.name == "comparison.json":
            fortran = directory if record["fortran_kind"] == "component" else directory / "fortran"
            expected = ((5*n*n + 13*(steps+1)) if record["fortran_kind"] == "component"
                        else (21*(steps+1) + 5*n*n*len(config["frame_steps"]))) * 8
            python_final = directory / "python" / "frames" / f"frame_{steps:08d}"
            complete = (_valid_output(fortran / "saida.bin", expected, fortran / "stdout.log")
                        and python_final.with_suffix(".ready").is_file()
                        and python_final.with_suffix(".bin").is_file()
                        and python_final.with_suffix(".bin").stat().st_size == (4*n*n+1)*8)
        else:
            expected = (5*n*n + 13*(steps+1))*8
            complete = _valid_output(directory / "saida.bin", expected, directory / "stdout.log")
        record["status"] = "completed" if complete else "failed"
        record["ended_at"] = datetime.now(timezone.utc).isoformat()
        if not complete:
            record["error"] = "Execução interrompida antes de confirmar a saída final."
        temporary = path.with_suffix(".new")
        temporary.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(path)
        return record

    def get_run(self, run_id, active_ids=()):
        directory = self._directory(run_id)
        path, record = self._record(directory)
        if run_id not in active_ids:
            record = self._recover(directory, path, record)
        config = record["config"]
        if path.name == "comparison.json":
            python_steps = _published(directory / "python" / "frames")
            if record["fortran_kind"] == "component":
                fortran_steps = _published(directory / "frames")
            else:
                fortran_steps = config["frame_steps"] if record["status"] == "completed" else []
            frames = sorted(set(python_steps) & set(fortran_steps))
            kind, solvers = "comparison", ["Python", "Fortran"]
        else:
            frames = _published(directory / "frames")
            kind, solvers = "single", ["Fortran"]
        return dict(id=run_id, type=kind, case=record["case"], status=record["status"],
                    config=config, solvers=solvers, frames=frames,
                    created_at=record.get("created_at"), ended_at=record.get("ended_at"),
                    error=record.get("error"))

    def list_history(self, active_ids=()):
        if not self.root.is_dir():
            return []
        runs = []
        for directory in self.root.iterdir():
            if not ID_PATTERN.fullmatch(directory.name) or not directory.is_dir():
                continue
            try:
                runs.append(self.get_run(directory.name, active_ids))
            except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError):
                continue
        return sorted(runs, key=lambda run: run["created_at"] or "", reverse=True)

    def get_frame(self, run_id, step, field, active_ids=()):
        run = self.get_run(run_id, active_ids)
        if run["status"] != "completed" or type(step) is not int or step not in run["frames"] or field not in FIELDS:
            raise ValueError("Replay indisponível para este estado, passo ou campo.")
        directory = self._directory(run_id)
        config = run["config"]
        n = config["n"]
        grid = (create_grid(PERIOD, PERIOD, n, n) if run["case"] in ("Taylor–Green", "taylor_green")
                else official_case(run["case"])[1])
        if run["type"] == "single":
            fields, diagnostics = frame_data(directory / "frames" / f"frame_{step:08d}.bin", n)
            return dict(type="single", frame=plot_named_field(fields[FIELDS.index(field)], grid,
                                                                field, step, float(diagnostics[1])))
        py_fields, py_time = read_frame(directory / "python" / "frames" / f"frame_{step:08d}.bin", n)
        if (directory / "comparison.json").is_file():
            record = json.loads((directory / "comparison.json").read_text(encoding="utf-8"))
        else:
            raise ValueError("Metadados de comparação ausentes.")
        if record["fortran_kind"] == "component":
            ft_fields, diag = frame_data(directory / "frames" / f"frame_{step:08d}.bin", n)
            ft_time = float(diag[1])
        else:
            data = np.fromfile(directory / "fortran" / "saida.bin", dtype="<f8")
            index = config["frame_steps"].index(step)
            offset = 21*(config["steps"]+1) + index*5*n*n
            ft_fields = [data[offset+i*n*n:offset+(i+1)*n*n].reshape((n, n), order="F") for i in range(4)]
            ft_time = float(data[21*step+1])
        return dict(type="comparison", comparison=compare_fields(config, grid, step, field,
                                                                  py_fields, py_time, ft_fields, ft_time))

    def export_run(self, run_id, active_ids=()):
        run = self.get_run(run_id, active_ids)
        if run["status"] in ("running", "queued"):
            raise ValueError("Aguarde o fim da execução antes de exportar.")
        directory = self._directory(run_id)
        _check_local_files(directory)
        files = sorted(path for path in directory.rglob("*") if path.is_file())
        manifest = dict(schema_version=1, run=run, files=[])
        self.exports.mkdir(parents=True, exist_ok=True)
        target = self.exports / f"{run_id}.zip"
        temporary = self.exports / f"{run_id}.tmp"
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                if path.is_symlink() or not path.resolve().is_relative_to(directory):
                    raise ValueError("Arquivo externo ao diretório da execução.")
                relative = path.relative_to(directory).as_posix()
                data = path.read_bytes()
                archive.writestr(relative, data)
                manifest["files"].append(dict(path=relative, bytes=len(data),
                                               sha256=hashlib.sha256(data).hexdigest()))
            archive.writestr("export_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        temporary.replace(target)
        return dict(path=str(target), files=len(files), bytes=target.stat().st_size)

    def delete_run(self, run_id, confirmed=False, active_ids=()):
        if confirmed is not True:
            raise ValueError("Confirmação explícita necessária para excluir.")
        if run_id in active_ids:
            raise ValueError("Cancele a execução antes de excluir.")
        directory = self._directory(run_id)
        if directory.resolve().parent != self.root or directory.is_symlink():
            raise ValueError("Diretório de execução inválido.")
        _check_local_files(directory)
        shutil.rmtree(directory)
        return dict(id=run_id, deleted=True)
