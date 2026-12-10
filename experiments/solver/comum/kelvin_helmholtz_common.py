"""Infraestrutura compartilhada dos dois casos de Kelvin–Helmholtz."""

import csv
import json
import platform
from dataclasses import dataclass
from math import ceil
from pathlib import Path
from time import perf_counter

import numpy as np

from src.python.grid import create_grid
from src.python.initial_conditions import kelvin_helmholtz, project_initial_velocity
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import divergence, vorticity
from src.python.poisson_fft import prepare_poisson_fft


VORTICITY_CMAP = "jet"


@dataclass(frozen=True)
class CaseConfig:
    lx: float
    ly: float
    nx: int
    ny: int
    re: float
    cfl: float
    u0: float
    pj: float
    rj: float
    ax: float
    lambda_x: float
    interval: float
    snapshot_intervals: tuple
    snapshot_times: tuple
    snapshot_names: tuple
    animation_name: str
    snapshot_time_digits: int = 2
    animation_stride: int = 6
    initial_div_limit: float = 1e-12
    div_limit: float = 1e-10
    mean_limit: float = 1e-10
    cfl_margin: float = 1e-12
    time_limit: float = 1e-12


def prepare_case(config, nx=None, ny=None):
    """Constrói a malha e o estado inicial original e projetado."""
    nx = config.nx if nx is None else nx
    ny = config.ny if ny is None else ny
    grid = create_grid(config.lx, config.ly, nx, ny)
    poisson = prepare_poisson_fft(nx, ny, grid["dx"], grid["dy"])
    u_star, v_star = kelvin_helmholtz(
        grid, config.u0, config.pj, config.rj, config.ax, config.lambda_x,
    )
    u0, v0 = project_initial_velocity(u_star, v_star, grid, poisson)
    if np.max(np.abs(divergence(u0, v0, grid))) >= config.initial_div_limit:
        raise AssertionError("A condição inicial não satisfaz a continuidade discreta.")
    return grid, u_star, v_star, u0, v0, np.zeros_like(u0)


def choose_time_step(config, u, v, grid, steps_per_interval=None):
    """Calcula o limite inicial de CFL e um passo constante para os snapshots."""
    rate = np.max(np.abs(u)) / grid["dx"] + np.max(np.abs(v)) / grid["dy"]
    if not np.isfinite(rate) or rate <= 0:
        raise ValueError("O campo inicial deve ter taxa advectiva positiva e finita.")
    dt_cfl = config.cfl / rate
    minimum = ceil(config.interval / dt_cfl)
    if steps_per_interval is None:
        steps_per_interval = minimum
    if (isinstance(steps_per_interval, bool) or not isinstance(steps_per_interval, int)
            or steps_per_interval < minimum):
        raise ValueError("Os passos por intervalo devem respeitar o limite inicial de CFL.")
    return dt_cfl, config.interval / steps_per_interval, steps_per_interval


def measure(state, grid, dt):
    """Calcula diagnósticos escalares na localização própria de cada campo."""
    u, v = state["u"], state["v"]
    div = divergence(u, v, grid)
    omega = vorticity(u, v, grid)
    u_center = 0.5 * (u + np.roll(u, -1, axis=0))
    v_center = 0.5 * (v + np.roll(v, -1, axis=1))
    u_max, v_max = float(np.max(np.abs(u))), float(np.max(np.abs(v)))
    data = dict(
        step=state["iteracao"], time=state["tempo"], dt=dt,
        cfl=dt * (u_max / grid["dx"] + v_max / grid["dy"]),
        div_max=float(np.max(np.abs(div))), div_l2=float(np.sqrt(np.mean(div**2))),
        u_max=u_max, v_max=v_max,
        velocity_max=float(np.max(np.hypot(u_center, v_center))),
        kinetic_energy=float(0.5 * np.mean(u**2 + v**2)),
        enstrophy=float(0.5 * np.mean(omega**2)),
        u_mean=float(np.mean(u)), v_mean=float(np.mean(v)),
    )
    if not all(np.isfinite(value) for value in data.values()):
        raise FloatingPointError("Diagnóstico não finito na simulação de Kelvin–Helmholtz.")
    return data


def simulate_case(config, nx=None, ny=None, intervals=None, steps_per_interval=None):
    """Avança o solver validado e retém snapshots e quadros da animação."""
    final_interval = config.snapshot_intervals[-1]
    intervals = final_interval if intervals is None else intervals
    if isinstance(intervals, bool) or not isinstance(intervals, int) or not 1 <= intervals <= final_interval:
        raise ValueError(f"O número de intervalos deve estar entre 1 e {final_interval}.")
    grid, u_star, v_star, u0, v0, p0 = prepare_case(config, nx, ny)
    dt_cfl, dt, steps_per_interval = choose_time_step(config, u0, v0, grid,
                                                       steps_per_interval)
    state, _ = solve_navier_stokes(u0, v0, p0, grid, dt, config.re, 0)
    prepared = prepare_navier_stokes(grid, dt, config.re)
    records = []
    snapshots = {}
    animation = []
    first_step = None
    targets = {index * steps_per_interval: time
               for index, time in zip(config.snapshot_intervals, config.snapshot_times)
               if index <= intervals}
    n_steps = intervals * steps_per_interval
    for step in range(n_steps + 1):
        if step:
            state = advance_step(state, grid, dt, config.re, prepared)
        for field in ("u", "v", "p"):
            if not np.isfinite(state[field]).all():
                raise FloatingPointError(f"Campo {field} não finito.")
        if step == 1:
            first_step = {key: value.copy() if isinstance(value, np.ndarray) else value
                          for key, value in state.items()}
        data = measure(state, grid, dt)
        if data["div_max"] >= config.div_limit:
            raise AssertionError(f"Divergência acima do limite no passo {step}.")
        if records and (abs(data["u_mean"] - records[0]["u_mean"]) >= config.mean_limit
                        or abs(data["v_mean"] - records[0]["v_mean"]) >= config.mean_limit):
            raise AssertionError(f"Média das velocidades acima do limite no passo {step}.")
        records.append(data)
        if step in targets:
            if abs(data["time"] - targets[step]) >= config.time_limit:
                raise AssertionError(f"Instante de saída incorreto no passo {step}.")
            snapshots[targets[step]] = dict(
                time=data["time"], u=state["u"].copy(), v=state["v"].copy(),
                p=state["p"].copy(), omega=vorticity(state["u"], state["v"], grid),
            )
        if intervals == final_interval and (step % config.animation_stride == 0
                                            or step == n_steps):
            animation.append(dict(time=data["time"], omega=vorticity(state["u"], state["v"], grid)))
    return dict(grid=grid, original=(u_star, v_star), dt_cfl=dt_cfl, dt=dt,
                steps_per_interval=steps_per_interval, records=records, snapshots=snapshots,
                animation=animation, first_step=first_step)


def export_results(config, result, output, elapsed_seconds=None, attempts=()):
    """Grava configuração, série escalar completa e campos dos snapshots."""
    import matplotlib

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    grid = result["grid"]
    records = result["records"]
    snapshots = result["snapshots"]
    metadata = dict(
        lx=config.lx, ly=config.ly, nx=grid["nx"], ny=grid["ny"],
        dx=grid["dx"], dy=grid["dy"], re=config.re, nu=1.0 / config.re,
        cfl_reference=config.cfl, U0=config.u0, Pj=config.pj, Rj=config.rj,
        Ax=config.ax, lambda_x=config.lambda_x,
        dt_cfl=result["dt_cfl"], dt=result["dt"],
        steps_per_interval=result["steps_per_interval"], n_steps=len(records) - 1,
        t_final=records[-1]["time"], snapshot_times=list(config.snapshot_times),
        animation_start=0.0, animation_stride=config.animation_stride,
        animation_times=[item["time"] for item in result["animation"]],
        requested_times=list(snapshots), effective_times=[item["time"] for item in snapshots.values()],
        initial_divergence_limit=config.initial_div_limit,
        divergence_limit=config.div_limit, mean_limit=config.mean_limit,
        cfl_margin=config.cfl_margin, elapsed_seconds=elapsed_seconds,
        attempts=list(attempts), python_version=platform.python_version(),
        numpy_version=np.__version__, matplotlib_version=matplotlib.__version__,
    )
    with (output / "configuracao.json").open("w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=2)
        file.write("\n")
    with (output / "diagnosticos.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    np.savez_compressed(
        output / "campos.npz", x_primary=grid["x_primary"], y_primary=grid["y_primary"],
        x_secondary=grid["x_secondary"], y_secondary=grid["y_secondary"],
        times=np.array([item["time"] for item in snapshots.values()]),
        u=np.stack([item["u"] for item in snapshots.values()]),
        v=np.stack([item["v"] for item in snapshots.values()]),
        p=np.stack([item["p"] for item in snapshots.values()]),
        omega=np.stack([item["omega"] for item in snapshots.values()]),
        animation_times=np.array([item["time"] for item in result["animation"]]),
        animation_omega=np.stack([item["omega"] for item in result["animation"]])
        if result["animation"] else np.empty((0, grid["nx"], grid["ny"])),
        u_original=result["original"][0], v_original=result["original"][1],
    )


def plot_results(config, result, output):
    """Gera mapas de vorticidade e quatro séries temporais em PNG."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    output = Path(output) / "figuras"
    output.mkdir(parents=True, exist_ok=True)
    grid, snapshots, records = result["grid"], result["snapshots"], result["records"]
    x = np.r_[grid["x_primary"], grid["lx"]]
    y = np.r_[grid["y_primary"], grid["ly"]]
    limit = max(float(np.max(np.abs(item["omega"]))) for item in snapshots.values())
    levels = np.linspace(-limit, limit, 41)

    def draw(ax, item):
        omega = np.pad(item["omega"], ((0, 1), (0, 1)), mode="wrap").T
        image = ax.contourf(x, y, omega, levels=levels, cmap=VORTICITY_CMAP, extend="both")
        ax.set(xlim=(0, config.lx), ylim=(0, config.ly), xlabel="$x$", ylabel="$y$",
               title=f"Vorticidade em $t={item['time']:.{config.snapshot_time_digits}f}$")
        ax.set_aspect("equal")
        return image

    for name, item in zip(config.snapshot_names, snapshots.values()):
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        image = draw(ax, item)
        fig.colorbar(image, ax=ax, label=r"$\omega$")
        fig.savefig(output / f"vorticidade_{name}.png", dpi=300)
        plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for ax, item in zip(axes.flat, snapshots.values()):
        image = draw(ax, item)
    fig.colorbar(image, ax=axes.ravel().tolist(), label=r"$\omega$")
    fig.savefig(output / "evolucao_vorticidade.png", dpi=300)
    plt.close(fig)

    times = [record["time"] for record in records]
    for key, title, label, filename in (
        ("kinetic_energy", "Energia cinética média", r"$E$", "evolucao_energia.png"),
        ("enstrophy", "Enstrofia média", r"$Z$", "evolucao_enstrofia.png"),
        ("div_max", "Divergência máxima", r"$\|D_h\mathbf{u}\|_\infty$", "evolucao_divergencia.png"),
        ("cfl", "CFL advectivo", "CFL", "evolucao_cfl.png"),
    ):
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        ax.plot(times, [record[key] for record in records], color="#17658a")
        if key == "cfl":
            ax.axhline(config.cfl, linestyle="--", color="#a3432f", label="CFL de referência")
            ax.legend()
        if key == "div_max":
            ax.set_yscale("log")
        ax.set(xlabel="Tempo $t$", ylabel=label, title=title, xlim=(0, times[-1]))
        ax.grid(alpha=0.25)
        fig.savefig(output / filename, dpi=300)
        plt.close(fig)


def plot_animation(config, result, output):
    """Mostra a evolução da vorticidade com escala fixa em todo o tempo."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.animation import PillowWriter
    from matplotlib.colors import Normalize

    frames = result["animation"]
    if not frames or abs(frames[0]["time"]) >= config.time_limit:
        raise ValueError("A animação requer o quadro inicial em t=0.")
    if abs(frames[-1]["time"] - config.snapshot_times[-1]) >= config.time_limit:
        raise ValueError("A animação deve terminar no tempo final do caso.")
    output = Path(output) / "figuras"
    output.mkdir(parents=True, exist_ok=True)
    grid = result["grid"]
    x = np.r_[grid["x_primary"], grid["lx"]]
    y = np.r_[grid["y_primary"], grid["ly"]]
    limit = max(float(np.max(np.abs(frame["omega"]))) for frame in frames)
    levels = np.linspace(-limit, limit, 41)
    fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
    scale = plt.cm.ScalarMappable(norm=Normalize(-limit, limit), cmap=VORTICITY_CMAP)
    fig.colorbar(scale, ax=ax, label=r"$\omega$")
    path = output / config.animation_name
    with PillowWriter(fps=getattr(config, "animation_fps", 10)).saving(fig, path, dpi=150) as writer:
        for frame in frames:
            ax.clear()
            omega = np.pad(frame["omega"], ((0, 1), (0, 1)), mode="wrap").T
            ax.contourf(x, y, omega, levels=levels, cmap=VORTICITY_CMAP, extend="both")
            ax.set(xlim=(0, config.lx), ylim=(0, config.ly), xlabel="$x$", ylabel="$y$",
                   title=f"Vorticidade em $t={frame['time']:.3f}$")
            ax.set_aspect("equal")
            writer.grab_frame()
    plt.close(fig)
    return path


def run_case(config, output):
    """Executa o caso completo, repetindo a trajetória se o CFL crescer."""
    grid, _, _, u0, v0, _ = prepare_case(config)
    _, _, steps = choose_time_step(config, u0, v0, grid)
    attempts = []
    start = perf_counter()
    for _ in range(4):
        result = simulate_case(config, steps_per_interval=steps)
        cfl_max = max(item["cfl"] for item in result["records"])
        attempts.append(dict(steps_per_interval=steps, cfl_max=cfl_max))
        if cfl_max <= config.cfl * (1.0 + config.cfl_margin):
            break
        steps = max(steps + 1, ceil(steps * cfl_max / config.cfl) + 1)
    else:
        raise AssertionError("O CFL de referência foi excedido após quatro execuções.")
    elapsed = perf_counter() - start
    export_results(config, result, output, elapsed_seconds=elapsed, attempts=attempts)
    plot_results(config, result, output)
    plot_animation(config, result, output)
    return result, elapsed, attempts
