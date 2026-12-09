"""Simulação reproduzível da propagação do dipolo de vórtices (caso 3)."""

import csv
import json
import platform
from math import ceil
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

import numpy as np

from experiments.solver.comum import kelvin_helmholtz_common as common
from src.python.grid import create_grid
from src.python.initial_conditions import project_initial_velocity, vortex_dipole, vortex_length
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import divergence, vorticity
from src.python.poisson_fft import prepare_poisson_fft


LX = LY = 1.0
NX = NY = 64
RE, CFL = 1000.0, 0.4
PSI0, A = 0.01, 0.05
T_FINAL = 2.0538
SNAPSHOT_TIMES = (0.0, 0.070822, 0.92068, T_FINAL)
SNAPSHOT_NAMES = ("t000", "t0070822", "t092068", "t20538")
INITIAL_DIV_LIMIT = 1e-12
DIV_LIMIT = 1e-10
MEAN_LIMIT = 1e-10
CFL_MARGIN = 1e-12
TIME_LIMIT = 1e-12
OUTPUT = Path(__file__).parents[1] / "resultados" / "vortex_dipole_caso3_psi01"

# As rotinas genéricas de figuras dos casos anteriores leem apenas estes campos.
PLOT_CONFIG = SimpleNamespace(
    lx=LX, ly=LY, cfl=CFL, snapshot_names=SNAPSHOT_NAMES,
    snapshot_time_digits=6, snapshot_times=SNAPSHOT_TIMES,
    animation_name="propagacao_dipolo_caso3.gif", animation_fps=12,
    time_limit=TIME_LIMIT,
)


def prepare_case(nx=NX, ny=NY, psi0=PSI0):
    """Constrói e projeta a condição inicial, preservando a amostragem original."""
    grid = create_grid(LX, LY, nx, ny)
    u_star, v_star = vortex_dipole(grid, case=3, psi0=psi0)
    poisson = prepare_poisson_fft(nx, ny, grid["dx"], grid["dy"])
    u0, v0 = project_initial_velocity(u_star, v_star, grid, poisson)
    p0 = np.zeros_like(u0)
    if any(field.shape != (nx, ny) or field.dtype != np.float64
           or not np.isfinite(field).all()
           for field in (u_star, v_star, u0, v0, p0)):
        raise AssertionError("Condição inicial inválida.")
    if np.max(np.abs(divergence(u0, v0, grid))) >= INITIAL_DIV_LIMIT:
        raise AssertionError("A condição inicial não satisfaz a continuidade discreta.")
    if (abs(np.mean(u0) - np.mean(u_star)) >= MEAN_LIMIT
            or abs(np.mean(v0) - np.mean(v_star)) >= MEAN_LIMIT):
        raise AssertionError("A projeção alterou as médias da velocidade.")
    return grid, u_star, v_star, u0, v0, p0


def choose_time_step(u, v, grid, n_steps=None, t_final=T_FINAL):
    """Escolhe passo constante até t_final a partir do CFL inicial."""
    rate = np.max(np.abs(u)) / grid["dx"] + np.max(np.abs(v)) / grid["dy"]
    if not np.isfinite(rate) or rate <= 0 or not np.isfinite(t_final) or t_final <= 0:
        raise ValueError("A taxa advectiva e o tempo final devem ser positivos e finitos.")
    dt_cfl = CFL / rate
    minimum = ceil(t_final / dt_cfl)
    if n_steps is None:
        n_steps = minimum
    if isinstance(n_steps, bool) or not isinstance(n_steps, int) or n_steps < minimum:
        raise ValueError("O número de passos deve respeitar o CFL inicial.")
    return dt_cfl, t_final / n_steps, n_steps


def schedule_snapshots(dt, n_steps, requested=SNAPSHOT_TIMES):
    """Associa tempos de referência aos estados efetivamente calculados."""
    steps = [round(time / dt) for time in requested]
    if (len(set(steps)) != len(steps) or steps[0] != 0 or steps[-1] != n_steps
            or any(step < 0 or step > n_steps for step in steps)):
        raise ValueError("Os snapshots não correspondem a passos distintos da trajetória.")
    for time, step in zip(requested, steps):
        limit = TIME_LIMIT if step in (0, n_steps) else dt / 2 + TIME_LIMIT
        if abs(step * dt - time) > limit:
            raise ValueError("Snapshot fora da tolerância temporal.")
    return dict(zip(steps, requested))


def core_positions(omega, grid, previous=None):
    """Localiza os extremos e desenrola temporalmente o centro periódico."""
    positive = np.unravel_index(np.argmax(omega), omega.shape)
    negative = np.unravel_index(np.argmin(omega), omega.shape)
    xp, yp = float(grid["x_primary"][positive[0]]), float(grid["y_primary"][positive[1]])
    xn, yn = float(grid["x_primary"][negative[0]]), float(grid["y_primary"][negative[1]])
    def center(a, b, length):
        return (a + ((b - a + length / 2) % length - length / 2) / 2) % length
    xw, yw = center(xp, xn, grid["lx"]), center(yp, yn, grid["ly"])
    if previous is None:
        x, y = xw, yw
    else:
        x = previous["x_dipole"] + ((xw - previous["x_dipole_wrapped"]
                                     + grid["lx"] / 2) % grid["lx"] - grid["lx"] / 2)
        y = previous["y_dipole"] + ((yw - previous["y_dipole_wrapped"]
                                     + grid["ly"] / 2) % grid["ly"] - grid["ly"] / 2)
    return dict(x_positive=xp, y_positive=yp, x_negative=xn, y_negative=yn,
                x_dipole=x, y_dipole=y, x_dipole_wrapped=xw, y_dipole_wrapped=yw,
                omega_max=float(omega[positive]), omega_min=float(omega[negative]))


def simulate_case(nx=NX, ny=NY, n_steps=None, t_final=T_FINAL,
                  snapshot_times=SNAPSHOT_TIMES, psi0=PSI0):
    """Executa uma tentativa completa sem alterar o passo durante o AB2."""
    grid, u_star, v_star, u0, v0, p0 = prepare_case(nx, ny, psi0)
    dt_cfl, dt, n_steps = choose_time_step(u0, v0, grid, n_steps, t_final)
    targets = schedule_snapshots(dt, n_steps, snapshot_times)
    frame_steps = set(np.unique(np.rint(np.linspace(0, n_steps, min(80, n_steps + 1)))
                                .astype(int)))
    state, _ = solve_navier_stokes(u0, v0, p0, grid, dt, RE, 0)
    prepared = prepare_navier_stokes(grid, dt, RE)
    records, snapshots, animation = [], {}, []
    first_step = None
    for step in range(n_steps + 1):
        if step:
            state = advance_step(state, grid, dt, RE, prepared)
        for field in ("u", "v", "p"):
            if not np.isfinite(state[field]).all():
                raise FloatingPointError(f"Campo {field} não finito no passo {step}.")
        if step == 1:
            first_step = {key: value.copy() if isinstance(value, np.ndarray) else value
                          for key, value in state.items()}
        omega = vorticity(state["u"], state["v"], grid)
        data = common.measure(state, grid, dt)
        data.update(core_positions(omega, grid, records[-1] if records else None))
        data["displacement_x"] = data["x_dipole"] - (records[0]["x_dipole"]
                                                        if records else data["x_dipole"])
        if data["div_max"] >= DIV_LIMIT:
            raise AssertionError(f"Divergência acima do limite no passo {step}.")
        if records and (abs(data["u_mean"] - records[0]["u_mean"]) >= MEAN_LIMIT
                        or abs(data["v_mean"] - records[0]["v_mean"]) >= MEAN_LIMIT):
            raise AssertionError(f"Médias de velocidade acima do limite no passo {step}.")
        records.append(data)
        if step in targets:
            snapshots[targets[step]] = dict(
                requested_time=targets[step], time=data["time"], step=step,
                u=state["u"].copy(), v=state["v"].copy(), p=state["p"].copy(),
                omega=omega.copy(),
                **{key: data[key] for key in ("x_positive", "y_positive", "x_negative",
                                              "y_negative", "x_dipole", "y_dipole",
                                              "omega_max", "omega_min", "div_max")},
            )
        if step in frame_steps:
            animation.append(dict(step=step, time=data["time"], omega=omega.copy()))
    if abs(records[-1]["time"] - t_final) >= TIME_LIMIT:
        raise AssertionError("Tempo final incorreto.")
    return dict(grid=grid, psi0=psi0, original=(u_star, v_star), dt_cfl=dt_cfl, dt=dt,
                n_steps=n_steps, records=records, snapshots=snapshots,
                animation=animation, first_step=first_step)


def export_results(result, output=OUTPUT, elapsed_seconds=None, attempts=()):
    """Grava parâmetros, diagnósticos, trajetória e somente os campos selecionados."""
    import matplotlib

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    grid, records, snapshots = result["grid"], result["records"], result["snapshots"]
    psi0 = result["psi0"]
    metadata = dict(
        lx=LX, ly=LY, nx=grid["nx"], ny=grid["ny"], dx=grid["dx"], dy=grid["dy"],
        re=RE, nu=1 / RE, cfl_reference=CFL, psi0=psi0, a=A,
        vortices=[dict(psi0=sign * psi0, xv=0.25, yv=y,
                       lv=vortex_length(0.25, y, LX, LY))
                  for sign, y in ((1, 0.55), (-1, 0.45))],
        dt_cfl=result["dt_cfl"], dt=result["dt"], n_steps=result["n_steps"],
        t_final=records[-1]["time"], attempts=list(attempts),
        requested_times=list(snapshots),
        effective_times=[item["time"] for item in snapshots.values()],
        snapshot_steps=[item["step"] for item in snapshots.values()],
        animation_times=[item["time"] for item in result["animation"]],
        displacement_x=records[-1]["displacement_x"],
        translation_velocity=records[-1]["displacement_x"] / records[-1]["time"],
        initial_divergence_limit=INITIAL_DIV_LIMIT, divergence_limit=DIV_LIMIT,
        mean_limit=MEAN_LIMIT, cfl_margin=CFL_MARGIN, time_limit=TIME_LIMIT,
        elapsed_seconds=elapsed_seconds, python_version=platform.python_version(),
        numpy_version=np.__version__, matplotlib_version=matplotlib.__version__,
    )
    with (output / "configuracao.json").open("w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=2)
        file.write("\n")
    with (output / "diagnosticos.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    trajectory_keys = ("step", "time", "x_positive", "y_positive", "x_negative",
                       "y_negative", "x_dipole", "y_dipole", "x_dipole_wrapped",
                       "y_dipole_wrapped", "displacement_x", "omega_max", "omega_min")
    with (output / "trajetoria_dipolo.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=trajectory_keys)
        writer.writeheader()
        writer.writerows({key: row[key] for key in trajectory_keys} for row in records)
    np.savez_compressed(
        output / "campos.npz", x_primary=grid["x_primary"], y_primary=grid["y_primary"],
        x_secondary=grid["x_secondary"], y_secondary=grid["y_secondary"],
        requested_times=np.array(list(snapshots)),
        times=np.array([item["time"] for item in snapshots.values()]),
        steps=np.array([item["step"] for item in snapshots.values()]),
        x_positive=np.array([item["x_positive"] for item in snapshots.values()]),
        y_positive=np.array([item["y_positive"] for item in snapshots.values()]),
        x_negative=np.array([item["x_negative"] for item in snapshots.values()]),
        y_negative=np.array([item["y_negative"] for item in snapshots.values()]),
        x_dipole=np.array([item["x_dipole"] for item in snapshots.values()]),
        y_dipole=np.array([item["y_dipole"] for item in snapshots.values()]),
        u=np.stack([item["u"] for item in snapshots.values()]),
        v=np.stack([item["v"] for item in snapshots.values()]),
        p=np.stack([item["p"] for item in snapshots.values()]),
        omega=np.stack([item["omega"] for item in snapshots.values()]),
        u_original=result["original"][0], v_original=result["original"][1],
    )
    np.savez_compressed(output / "frames_animacao.npz",
                        steps=np.array([item["step"] for item in result["animation"]]),
                        times=np.array([item["time"] for item in result["animation"]]),
                        omega=np.stack([item["omega"] for item in result["animation"]]))


def plot_results(result, output=OUTPUT):
    """Reutiliza mapas e séries comuns; acrescenta velocidades e trajetória."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.colors import Normalize

    common.plot_results(PLOT_CONFIG, result, output)
    folder = Path(output) / "figuras"
    grid = result["grid"]
    x, y = grid["x_secondary"], grid["y_secondary"]
    snapshots = list(result["snapshots"].values())
    centered = []
    for item in (snapshots[0], snapshots[-1]):
        u, v = item["u"], item["v"]
        uc = 0.5 * (u + np.roll(u, -1, axis=0))
        vc = 0.5 * (v + np.roll(v, -1, axis=1))
        centered.append((item["time"], uc, vc, np.hypot(uc, vc)))
    speed_limit = max(float(np.max(item[3])) for item in centered)
    for name, (time, uc, vc, speed) in zip(("inicial", "final"), centered):
        fig, ax = plt.subplots(figsize=(7, 6), layout="constrained")
        stride = 4
        arrows = ax.quiver(x[::stride], y[::stride], uc[::stride, ::stride].T,
                           vc[::stride, ::stride].T, speed[::stride, ::stride].T,
                           cmap="viridis", norm=Normalize(0, speed_limit),
                           angles="xy", scale_units="xy", scale=2, pivot="middle")
        fig.colorbar(arrows, ax=ax, label="Módulo da velocidade")
        ax.set(xlim=(0, LX), ylim=(0, LY), xlabel="$x$", ylabel="$y$",
               title=f"Velocidade em $t={time:.6f}$")
        ax.set_aspect("equal")
        fig.savefig(folder / f"velocidade_{name}.png", dpi=300)
        plt.close(fig)
    records = result["records"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    for ax, coordinate, label in ((axes[0], "x", "horizontal"),
                                  (axes[1], "y", "vertical")):
        times = [row["time"] for row in records]
        ax.plot(times, [row[f"{coordinate}_positive"] for row in records],
                label="Núcleo positivo")
        ax.plot(times, [row[f"{coordinate}_negative"] for row in records],
                label="Núcleo negativo")
        ax.plot(times, [row[f"{coordinate}_dipole"] for row in records],
                label="Centro desenrolado", linewidth=2)
        ax.set(xlabel="Tempo $t$", ylabel=coordinate, title=f"Posição {label}")
        ax.grid(alpha=0.25)
        ax.legend()
    fig.savefig(folder / "trajetoria_dipolo.png", dpi=300)
    plt.close(fig)


def run_case(output=None, psi0=0.1):
    """Repete toda a trajetória quando o CFL ultrapassa o valor de referência."""
    if output is None:
        if psi0 != 0.1:
            raise ValueError("Informe um diretório de saída para outra intensidade.")
        output = OUTPUT
    if Path(output).resolve() == OUTPUT.resolve() and psi0 != 0.1:
        raise ValueError("Somente psi0=0,1 pode usar a saída principal.")
    grid, _, _, u0, v0, _ = prepare_case(psi0=psi0)
    _, _, n_steps = choose_time_step(u0, v0, grid)
    attempts = []
    start = perf_counter()
    for _ in range(8):
        result = simulate_case(n_steps=n_steps, psi0=psi0)
        cfl_max = max(row["cfl"] for row in result["records"])
        attempts.append(dict(n_steps=n_steps, cfl_max=cfl_max))
        if cfl_max <= CFL * (1 + CFL_MARGIN):
            break
        n_steps = max(n_steps + 1, ceil(n_steps * cfl_max / CFL) + 1)
    else:
        raise AssertionError("O CFL permaneceu acima do limite após oito tentativas.")
    elapsed = perf_counter() - start
    export_results(result, output, elapsed, attempts)
    plot_results(result, output)
    common.plot_animation(PLOT_CONFIG, result, output)
    return result, elapsed, attempts


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--psi0", type=float, default=0.1)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output is None and args.psi0 != 0.1:
        parser.error("Informe --output para outra intensidade.")
    output = args.output or OUTPUT
    result, elapsed, attempts = run_case(output=output, psi0=args.psi0)
    rows = result["records"]
    print(f"Caso 3: {result['n_steps']} passos, dt={result['dt']:.9g}, "
          f"CFL máximo={max(row['cfl'] for row in rows):.9g}, "
          f"deslocamento x={rows[-1]['displacement_x']:.9g}, "
          f"tentativas={len(attempts)}, tempo={elapsed:.3f}s")
    print(f"Resultados: {output}")


if __name__ == "__main__":
    main()
