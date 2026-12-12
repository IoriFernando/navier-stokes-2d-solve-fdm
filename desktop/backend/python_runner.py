"""Processo Python que publica estados do solver validado, sem alterar o núcleo."""

import json
from pathlib import Path

import numpy as np

from src.python.grid import create_grid
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import vorticity

from .solver_adapter import PERIOD, official_case


def run(payload_path):
    payload = json.loads(Path(payload_path).read_text(encoding="utf-8"))
    config = payload["config"]
    frames = Path(payload["frames"])
    frames.mkdir(parents=True, exist_ok=True)
    n = config["n"]
    if config["case"] == "taylor_green":
        grid = create_grid(PERIOD, PERIOD, n, n)
        raw = np.fromfile(payload["input"], dtype="<f8")
        if raw.size != 3*n*n:
            raise ValueError("Entrada Python incompleta.")
        u, v, p = (raw[i*n*n:(i+1)*n*n].reshape((n, n), order="F") for i in range(3))
    else:
        expected, grid, (u, v, p) = official_case(config["case"])
        if any(config[key] != expected[key] for key in ("n", "re", "dt", "steps", "frame_steps")):
            raise ValueError("Configuração física divergente da oficial.")
    state, _ = solve_navier_stokes(u, v, p, grid, config["dt"], config["re"], 0)
    prepared = prepare_navier_stokes(grid, config["dt"], config["re"])
    selected = set(config["frame_steps"])
    for step in range(config["steps"] + 1):
        if step:
            state = advance_step(state, grid, config["dt"], config["re"], prepared)
        if step not in selected:
            continue
        path = frames / f"frame_{step:08d}"
        with path.with_suffix(".bin").open("wb") as stream:
            for field in (state["u"], state["v"], state["p"],
                          vorticity(state["u"], state["v"], grid)):
                stream.write(np.asarray(field, dtype="<f8").tobytes(order="F"))
            stream.write(np.asarray([state["tempo"]], dtype="<f8").tobytes())
        path.with_suffix(".ready").touch()


def read_frame(path, n):
    data = np.fromfile(path, dtype="<f8")
    if data.size != 4*n*n + 1:
        raise ValueError("Frame Python incompleto.")
    fields = [data[i*n*n:(i+1)*n*n].reshape((n, n), order="F") for i in range(4)]
    return fields, float(data[-1])
