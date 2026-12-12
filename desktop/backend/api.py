"""Ponte mínima entre o shell desktop e o executável Fortran existente."""

import subprocess
import sys
import tempfile
import threading
from pathlib import Path

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from .simulation_manager import SimulationManager
from .comparison_manager import ComparisonManager
from .history_repository import HistoryRepository
from .validation_repository import ValidationRepository
from .solver_adapter import home_cases, preview
from .about_repository import AboutRepository


def run_case_path():
    """Localiza run_case no build local ou no bundle onedir."""
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "bin" / "run_case.exe"
    return Path(__file__).resolve().parents[2] / "build" / "release" / "run_case.exe"


class Api:
    """Operações que o shell já pode comprovar sem iniciar simulações."""

    def __init__(self):
        self.simulations = SimulationManager()
        self.comparisons = ComparisonManager()
        self.history = HistoryRepository()
        self.validations = ValidationRepository()
        self.about = AboutRepository()
        self._fullscreen = False
        self._fullscreen_lock = threading.Lock()

    def _active_ids(self):
        active = []
        for run_id in list(self.simulations.runs):
            if self.simulations.status(run_id)["status"] == "running":
                active.append(run_id)
        for run_id in list(self.comparisons.runs):
            if self.comparisons.status(run_id)["status"] == "running":
                active.append(run_id)
        return active

    def get_capabilities(self):
        return {"bridge": "ready", "run_case_available": run_case_path().is_file(),
                "run_component_available": self.simulations.executable.is_file()}

    def preview_initial(self, config):
        return preview(config)

    def start_simulation(self, config):
        return self.simulations.start(config)

    def get_run_status(self, run_id):
        return self.simulations.status(run_id)

    def get_frame(self, run_id, step):
        return self.simulations.frame(run_id, step)

    def cancel_simulation(self, run_id):
        return self.simulations.cancel(run_id)

    def get_comparison_cases(self):
        return self.comparisons.cases()

    def start_comparison(self, config):
        return self.comparisons.start(config)

    def get_comparison_status(self, run_id):
        return self.comparisons.status(run_id)

    def get_comparison_frame(self, run_id, step, field):
        return self.comparisons.frame(run_id, step, field)

    def cancel_comparison(self, run_id):
        return self.comparisons.cancel(run_id)

    def list_history(self):
        return self.history.list_history(self._active_ids())

    def get_run(self, run_id):
        return self.history.get_run(run_id, self._active_ids())

    def get_history_frame(self, run_id, step, field):
        return self.history.get_frame(run_id, step, field, self._active_ids())

    def export_run(self, run_id):
        return self.history.export_run(run_id, self._active_ids())

    def delete_run(self, run_id, confirmed=False):
        return self.history.delete_run(run_id, confirmed, self._active_ids())

    def list_validations(self):
        return self.validations.list_validations()

    def get_validation(self, validation_id):
        return self.validations.get_validation(validation_id)

    def export_validation(self, validation_id):
        return self.validations.export_validation(validation_id)

    def get_home_cases(self):
        return home_cases()

    def get_about(self):
        return self.about.data(self.simulations.executable)

    def set_fullscreen(self, enabled):
        """Alterna a tela cheia da janela; não acessa execuções nem parâmetros."""
        import webview

        enabled = bool(enabled)
        if not webview.windows:
            raise RuntimeError("Janela do aplicativo indisponível.")
        with self._fullscreen_lock:
            if enabled != self._fullscreen:
                webview.windows[0].toggle_fullscreen()
                self._fullscreen = enabled
            return {"fullscreen": self._fullscreen}


def probe_fortran():
    """Executa o caso 1 por um passo para verificar o binário empacotado."""
    executable = run_case_path()
    if not executable.is_file():
        raise FileNotFoundError(f"run_case não encontrado: {executable}")

    # Parâmetros do caso 1, reduzidos à malha 16x16 e a um passo para este teste.
    namelist = (
        "&caso_fisico caso=1, lx=2.0, ly=1.0, nx=16, ny=16, "
        "re=1000.0, pe=1000.0, dt=0.001, n_steps=1, "
        "u0=1.0, pj=20.0, rj=0.25, ax=0.5, lambda_x=1.0, "
        "n_snapshots=2, snapshot_steps=0,1 /\n"
    )
    with tempfile.TemporaryDirectory() as directory:
        directory = Path(directory)
        config = directory / "caso.nml"
        source = directory / "entrada.bin"
        result = directory / "saida.bin"
        config.write_text(namelist, encoding="ascii")
        source.touch()  # O contrato de run_case exige o argumento, mas não o lê.
        process = subprocess.run(
            [str(executable), str(config), str(source), str(result)],
            cwd=directory, capture_output=True, text=True, timeout=30, check=False,
        )
        expected_bytes = (21 * 2 + 16 * 16 * 5 * 2) * 8
        actual_bytes = result.stat().st_size if result.exists() else 0
    if process.returncode != 0 or "stat 0" not in process.stdout.splitlines() or actual_bytes != expected_bytes:
        raise RuntimeError(
            f"run_case falhou: code={process.returncode}, bytes={actual_bytes}, "
            f"stdout={process.stdout.strip()}, stderr={process.stderr.strip()}"
        )
    return {"stat": 0, "bytes": actual_bytes}
