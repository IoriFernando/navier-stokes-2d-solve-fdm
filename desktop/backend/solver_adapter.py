"""Entrada Taylor–Green e leitura de snapshots do run_component."""

import base64
import math
import json
import sys
from pathlib import Path

import numpy as np

from src.python.grid import create_grid
from src.python.operators import vorticity
from experiments.solver.validacao.valida_taylor_green import solucao_analitica
from experiments.solver.comum import passive_scalar_common as physical_cases

PERIOD = 2 * math.pi
DIAGNOSTICS_COUNT = 13
PHYSICAL_CASES = ("caso1", "caso3_001", "caso4_001", "caso4_01")


def repository_data(relative):
    root = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[2]
    return root / relative


def official_case(label):
    """Configuração e instantes oficiais dos casos físicos suportados."""
    if label not in PHYSICAL_CASES:
        raise ValueError("Caso físico não suportado pela comparação.")
    folder, number, psi0, suffix = physical_cases.CASES[label]
    path = repository_data(Path("experiments/solver/resultados") / folder / f"configuracao{suffix}.json")
    source = json.loads(path.read_text(encoding="utf-8"))
    grid, u, v, p, _, re, _, _ = physical_cases.prepare_case(label)
    dt, steps, targets, _ = physical_cases.time_schedule(label, u, v, grid,
                                                         source["n_steps"] if number in (3, 4) else
                                                         source["n_steps"] // 7)
    if dt != source["dt"] or steps != source["n_steps"]:
        raise ValueError("Configuração oficial incompatível com o código atual.")
    frame_steps = sorted(targets)
    config = dict(case=label, n=grid["nx"], re=re, dt=dt, steps=steps,
                  frame_steps=frame_steps, psi0=psi0, case_number=number)
    return config, grid, (u, v, p)


def validate_config(raw):
    """Aceita apenas o caso pequeno suportado pela interface."""
    if not isinstance(raw, dict):
        raise ValueError("Configuração inválida.")
    try:
        n = raw["n"]
        re = float(raw["re"])
        dt = float(raw["dt"])
        steps = raw["steps"]
        stride = raw["stride"]
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Parâmetros numéricos inválidos.") from exc
    if any(type(value) is not int for value in (n, steps, stride)):
        raise ValueError("Malha, passos e intervalo devem ser inteiros.")
    if n not in (16, 32, 64, 128) or re not in (10.0, 100.0):
        raise ValueError("Use malha 16, 32, 64 ou 128 e Re 10 ou 100.")
    if not (math.isfinite(dt) and 0 < dt <= 0.01 and 1 <= steps <= 2000):
        raise ValueError("Use 0 < dt ≤ 0,01 e 1 a 2000 passos.")
    if not (1 <= stride <= steps and 1 + math.ceil(steps / stride) <= 120):
        raise ValueError("O intervalo de snapshots deve produzir no máximo 120 frames.")
    if dt * (2 * n / PERIOD) > 0.25:
        raise ValueError("CFL inicial acima do limite 0,25.")
    return dict(n=n, re=re, dt=dt, steps=steps, stride=stride)


def initial_fields(config):
    """Amostragem validada de solucao_analitica(t=0), na malha nativa."""
    grid = create_grid(PERIOD, PERIOD, config["n"], config["n"])
    fields = solucao_analitica(grid, 0, config["re"])
    return grid, fields["u"], fields["v"], fields["p"]


def write_input(path, fields):
    with Path(path).open("wb") as stream:
        for field in fields:
            stream.write(np.asarray(field, dtype="<f8", order="F").tobytes(order="F"))


def frame_data(path, n):
    data = np.fromfile(path, dtype="<f8")
    expected = 4 * n * n + DIAGNOSTICS_COUNT
    if data.size != expected:
        raise ValueError(f"Snapshot incompleto: {data.size} de {expected} valores.")
    fields = [data[i*n*n:(i+1)*n*n].reshape((n, n), order="F") for i in range(4)]
    return fields, data[4*n*n:]


def plot_field(omega, grid, step, time):
    return plot_named_field(omega, grid, "omega", step, time)


def plot_named_field(values, grid, name, step, time):
    if name not in ("u", "v", "p", "omega"):
        raise ValueError("Campo indisponível.")
    x, y = grid[name] if name != "omega" else (grid["x_primary"], grid["y_primary"])
    return dict(field=name, x=x.tolist(), y=y.tolist(), z=values.T.tolist(),
                step=step, time=float(time), orientation="z[y][x]", units="adimensional")


def preview(config):
    config = validate_config(config)
    grid, u, v, _ = initial_fields(config)
    return plot_field(vorticity(u, v, grid), grid, 0, 0.0)


def home_cases():
    """Miniaturas reais da tela Início: condição analítica e evidências registradas."""
    grid, u, v, _ = initial_fields(dict(n=64, re=10.0))
    cases = [dict(id="taylor_green", target="live", title="Taylor–Green",
                  facts=["Solução analítica", "malha 64²", "t = 0"],
                  source="Condição inicial analítica (solucao_analitica); sem GIF gerado",
                  frame=plot_field(vorticity(u, v, grid), grid, 0, 0.0), animation=None)]
    # GIFs de uma simulação real (anima_taylor_green): escalar passivo, depois vorticidade;
    # sem eles, fica a condição inicial.
    folder = repository_data(Path("experiments/solver/resultados/taylor_green/figuras"))
    gif = next((path for path in (folder / f"evolucao_{name}.gif" for name in ("escalar_passivo", "vorticidade"))
                if path.is_file()), None)
    if gif is not None:
        cases[0].update(facts=["Re = 10", "malha 64²", "t até 10"],
                        source=f"GIF registrado: taylor_green/figuras/{gif.name}",
                        animation="data:image/gif;base64," + base64.b64encode(gif.read_bytes()).decode("ascii"))
    for label, title, extra in (("caso1", "Kelvin–Helmholtz", None),
                                ("caso4_01", "Colisão de dipolos", "ψ₀ = 0,1 (hipótese)")):
        folder, _, _, suffix = physical_cases.CASES[label]
        base = repository_data(Path("experiments/solver/resultados") / folder)
        config = json.loads((base / f"configuracao{suffix}.json").read_text(encoding="utf-8"))
        facts = [f"Re = {config['re']:g}", f"malha {config['nx']}×{config['ny']}"] + ([extra] if extra else [])
        case = dict(id=label, target="compare", title=title, facts=facts,
                    source=f"Evidência registrada: {folder}/campos{suffix}.npz", frame=None, animation=None)
        # GIF do escalar passivo χ gerado na etapa 9 (melhor leitura visual do escoamento);
        # sem ele, o de vorticidade; sem ambos, a miniatura do .npz.
        gif = next((path for path in (base / "figuras" / f"evolucao_{name}{suffix}.gif"
                                      for name in ("escalar_passivo", "vorticidade")) if path.is_file()), None)
        if gif is not None:
            case["animation"] = "data:image/gif;base64," + base64.b64encode(gif.read_bytes()).decode("ascii")
            case["source"] = f"GIF registrado: {folder}/figuras/{gif.name}"
        path = base / f"campos{suffix}.npz"
        if path.is_file():
            with np.load(path) as data:
                time = float(data["times"][-1])
                case["frame"] = dict(field="omega", x=data["x_primary"].tolist(), y=data["y_primary"].tolist(),
                                     z=data["omega"][-1].T.tolist(), step=int(config["n_steps"]), time=time,
                                     orientation="z[y][x]", units="adimensional")
            label = "t até" if case["animation"] else "t ="
            case["facts"].append(f"{label} {time:.4g}".replace(".", ","))
        cases.append(case)
    return cases
