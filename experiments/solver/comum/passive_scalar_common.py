"""Execução e visualização compartilhadas dos casos físicos com escalar passivo."""

import csv
import json
from math import ceil
from pathlib import Path

import numpy as np

from experiments.solver.comum import kelvin_helmholtz_common as kh
from experiments.solver.simulacao import simula_kelvin_helmholtz_caso1 as case1
from experiments.solver.simulacao import simula_kelvin_helmholtz_caso2 as case2
from experiments.solver.simulacao import simula_vortex_dipole_caso3 as case3
from src.python.grid import create_grid
from src.python.initial_conditions import (kelvin_helmholtz_scalar, project_initial_velocity,
                                           vortex_dipole, vortex_dipole_scalar)
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import vorticity
from src.python.passive_scalar import (advance_scalar, initial_scalar_state,
                                       prepare_passive_scalar, scalar_diagnostics)


PE = 1000.0
ROOT = Path(__file__).parents[1] / "resultados"
# Rótulo: (pasta única do caso, número do caso, psi0, sufixo dos arquivos).
CASES = {
    "caso1": ("caso1_kelvin_helmholtz", 1, None, ""),
    "caso2": ("caso2_kelvin_helmholtz", 2, None, ""),
    "caso3_001": ("caso3_dipolo", 3, 0.01, "_psi001"),
    "caso3_01": ("caso3_dipolo", 3, 0.1, "_psi01"),
    "caso4_001": ("caso4_colisao", 4, 0.01, "_psi001"),
    "caso4_01": ("caso4_colisao", 4, 0.1, "_psi01"),
}
# Configuração desenhada no arranjo de cada figura do livro. Nos dipolos, a
# intensidade alternativa psi0 = 0,1 é a que corresponde às Figuras 12.7–12.8.
BOOK_FIGURES = {"caso1": "figura_12_5.png", "caso2": "figura_12_6.png",
                "caso3_01": "figura_12_7.png", "caso4_01": "figura_12_8.png"}
CASE4_TIMES = (0.0, 0.070822, 1.3456, 2.0538)


def prepare_case(label, nx=64, ny=64):
    """Retorna malha, estado hidrodinâmico inicial, escalar e parâmetros."""
    _, case, psi0, _ = CASES[label]
    if case in (1, 2):
        config = (case1 if case == 1 else case2).CONFIG
        grid, _, _, u, v, p = kh.prepare_case(config, nx, ny)
        chi = kelvin_helmholtz_scalar(grid, config.u0, config.pj, config.rj,
                                      config.ax, config.lambda_x)
        return grid, u, v, p, chi, config.re, config.cfl, config.snapshot_times
    grid = create_grid(case3.LX, case3.LY, nx, ny)
    u_star, v_star = vortex_dipole(grid, case=case, psi0=psi0)
    u, v = project_initial_velocity(u_star, v_star, grid)
    chi = vortex_dipole_scalar(grid)
    times = case3.SNAPSHOT_TIMES if case == 3 else CASE4_TIMES
    return grid, u, v, np.zeros_like(u), chi, case3.RE, case3.CFL, times


def time_schedule(label, u, v, grid, n_steps=None):
    """Escolhe passo fixo e os índices reais dos snapshots."""
    _, case, _, _ = CASES[label]
    if case in (1, 2):
        config = (case1 if case == 1 else case2).CONFIG
        _, dt, per_interval = kh.choose_time_step(config, u, v, grid, n_steps)
        count = config.snapshot_intervals[-1] * per_interval
        targets = dict(zip((i * per_interval for i in config.snapshot_intervals),
                           config.snapshot_times))
        return dt, count, targets, per_interval
    _, dt, count = case3.choose_time_step(u, v, grid, n_steps)
    times = case3.SNAPSHOT_TIMES if case == 3 else CASE4_TIMES
    return dt, count, case3.schedule_snapshots(dt, count, times), None


def four_cores(omega, grid, previous=None):
    """Localiza dois extremos locais separados para cada sinal, se identificáveis."""
    cores = {}
    for sign, name in ((1, "positive"), (-1, "negative")):
        field = sign * omega
        mask = field > 0
        for axis in (0, 1):
            mask &= field >= np.roll(field, 1, axis=axis)
            mask &= field >= np.roll(field, -1, axis=axis)
        candidates = sorted(zip(*np.nonzero(mask)), key=lambda ij: field[ij], reverse=True)
        selected = []
        for ij in candidates:
            if field[ij] < 0.1 * float(np.max(field)):
                break
            if all(np.hypot(min(abs(ij[0] - other[0]), grid["nx"] - abs(ij[0] - other[0]))
                            * grid["dx"],
                            min(abs(ij[1] - other[1]), grid["ny"] - abs(ij[1] - other[1]))
                            * grid["dy"]) > 0.1 for other in selected):
                selected.append(ij)
            if len(selected) == 2:
                break
        if len(selected) == 2 and previous is not None:
            first = (previous[f"x_{name}_1"], previous[f"y_{name}_1"])
            second = (previous[f"x_{name}_2"], previous[f"y_{name}_2"])
            if all(value is not None for value in first + second):
                def distance(index, point):
                    x, y = (grid["x_primary"][index[0]], grid["y_primary"][index[1]])
                    dx = min(abs(x - point[0]), grid["lx"] - abs(x - point[0]))
                    dy = min(abs(y - point[1]), grid["ly"] - abs(y - point[1]))
                    return np.hypot(dx, dy)
                if (distance(selected[1], first) + distance(selected[0], second)
                        < distance(selected[0], first) + distance(selected[1], second)):
                    selected.reverse()
        for number in range(2):
            key = f"{name}_{number + 1}"
            if number < len(selected):
                i, j = selected[number]
                cores[f"x_{key}"] = float(grid["x_primary"][i])
                cores[f"y_{key}"] = float(grid["y_primary"][j])
                cores[f"omega_{key}"] = float(omega[i, j])
            else:
                cores[f"x_{key}"] = None
                cores[f"y_{key}"] = None
                cores[f"omega_{key}"] = None
    return cores


def simulate_case(label, n_steps=None, nx=64, ny=64):
    """Avança Navier–Stokes e, após cada projeção, o escalar passivo."""
    grid, u0, v0, p0, chi0, re, cfl, times = prepare_case(label, nx, ny)
    dt, count, targets, per_interval = time_schedule(label, u0, v0, grid, n_steps)
    hydro, _ = solve_navier_stokes(u0, v0, p0, grid, dt, re, 0)
    hydro_prepared = prepare_navier_stokes(grid, dt, re)
    scalar_prepared = prepare_passive_scalar(grid, dt, PE)
    scalar = initial_scalar_state(chi0, u0, v0, grid)
    initial_range = (float(np.min(chi0)), float(np.max(chi0)))
    frame_steps = set(np.rint(np.linspace(0, count, min(80, count + 1))).astype(int))
    records, snapshots, frames = [], {}, []
    _, case, psi0, _ = CASES[label]
    for step in range(count + 1):
        if step:
            hydro = advance_step(hydro, grid, dt, re, hydro_prepared)
            scalar = advance_scalar(scalar, hydro["u"], hydro["v"], grid,
                                    dt, PE, scalar_prepared)
        data = kh.measure(hydro, grid, dt)
        data.update({f"chi_{key}": value for key, value in
                     scalar_diagnostics(scalar["chi"], grid, initial_range).items()})
        data["chi_mass_drift"] = data["chi_mass"] - (records[0]["chi_mass"]
                                                       if records else data["chi_mass"])
        if case == 3:
            data.update(case3.core_positions(vorticity(hydro["u"], hydro["v"], grid),
                                             grid, records[-1] if records else None))
        elif case == 4:
            data.update(four_cores(vorticity(hydro["u"], hydro["v"], grid), grid,
                                   records[-1] if records else None))
        if data["div_max"] >= 1e-10:
            raise AssertionError("Divergência acima do limite.")
        if abs(data["chi_mass_drift"]) >= 1e-10:
            raise AssertionError("Massa do escalar acima do limite.")
        records.append(data)
        if step in targets or step in frame_steps:
            omega = vorticity(hydro["u"], hydro["v"], grid)
        if step in frame_steps:
            frames.append(dict(time=data["time"], omega=omega.copy(), chi=scalar["chi"].copy()))
        if step in targets:
            snapshots[targets[step]] = dict(requested_time=targets[step], time=data["time"],
                step=step, u=hydro["u"].copy(), v=hydro["v"].copy(), p=hydro["p"].copy(),
                omega=omega.copy(), chi=scalar["chi"].copy())
    if abs(records[-1]["time"] - times[-1]) >= 1e-12:
        raise AssertionError("Tempo final incorreto.")
    return dict(label=label, grid=grid, psi0=psi0, dt=dt, n_steps=count,
                per_interval=per_interval, records=records, snapshots=snapshots,
                frames=frames, initial_range=initial_range)


def run_case(label, output=None, nx=64, ny=64):
    """Recomeça com passo menor caso o CFL cresça durante a trajetória."""
    if label not in CASES:
        raise ValueError("Caso físico desconhecido.")
    output = ROOT / CASES[label][0] if output is None else Path(output)
    extra_steps = None
    attempts = []
    for _ in range(8):
        result = simulate_case(label, extra_steps, nx, ny)
        cfl_max = max(row["cfl"] for row in result["records"])
        attempts.append(dict(n_steps=result["n_steps"], cfl_max=cfl_max))
        if cfl_max <= (case1.CFL if label == "caso1" else case2.CFL if label == "caso2"
                       else case3.CFL) * (1 + 1e-12):
            break
        extra_steps = (ceil(result["per_interval"] * cfl_max /
                            (case1.CFL if label == "caso1" else case2.CFL)) + 1
                       if result["per_interval"] is not None else
                       ceil(result["n_steps"] * cfl_max / case3.CFL) + 1)
    else:
        raise AssertionError("CFL não satisfeito em oito tentativas.")
    suffix = CASES[label][3]
    export_results(result, output, attempts, suffix)
    plot_evolution(result, output / "figuras", suffix)
    if label in BOOK_FIGURES:
        # O livro mostra os três instantes posteriores a t = 0.
        snaps = list(result["snapshots"].values())[1:]
        plot_book_figure([s["time"] for s in snaps], [s["omega"] for s in snaps],
                         [s["chi"] for s in snaps], result["grid"],
                         output / "figuras" / BOOK_FIGURES[label])
    return result


def export_results(result, output, attempts, suffix=""):
    """Grava parâmetros, diagnósticos e campos reais calculados nos snapshots."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    rows, snaps, grid = (result[key] for key in ("records", "snapshots", "grid"))
    metadata = dict(label=result["label"], psi0=result["psi0"], pe=PE,
                    re=case1.RE if result["label"] == "caso1" else case2.RE if result["label"] == "caso2" else case3.RE,
                    nx=grid["nx"], ny=grid["ny"], lx=grid["lx"], ly=grid["ly"],
                    dt=result["dt"], n_steps=result["n_steps"],
                    requested_times=list(snaps), effective_times=[s["time"] for s in snaps.values()],
                    attempts=attempts, initial_range=result["initial_range"])
    (output / f"configuracao{suffix}.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
                                                encoding="utf-8")
    with (output / f"diagnosticos{suffix}.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    np.savez_compressed(output / f"campos{suffix}.npz", requested_times=np.array(list(snaps)),
        times=np.array([s["time"] for s in snaps.values()]),
        x_primary=grid["x_primary"], y_primary=grid["y_primary"],
        x_secondary=grid["x_secondary"], y_secondary=grid["y_secondary"],
        **{key: np.stack([s[key] for s in snaps.values()])
           for key in ("u", "v", "p", "omega", "chi")})


def plot_book_figure(times, omega, chi, grid, path):
    """Desenha a figura no arranjo das Figuras 12.5–12.8 de Danaila et al.

    Uma linha por instante, vorticidade à esquerda e escalar à direita, paleta
    jet e escala própria de cada painel, como a escala automática do MATLAB. A
    vorticidade usa limites simétricos, para que o fundo verde represente zero;
    o escalar usa seus extremos reais, sem clipping.
    """
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    lx, ly, dx, dy = grid["lx"], grid["ly"], grid["dx"], grid["dy"]
    rows = len(times)
    fig, axes = plt.subplots(rows, 2, figsize=(10, 3.1 * rows) if lx > ly else (9, 3.9 * rows),
                             layout="constrained", squeeze=False)
    for row, time in enumerate(times):
        limit = float(np.max(np.abs(omega[row])))
        # Vorticidade nos vértices e escalar nos centros das células.
        panels = ((np.pad(omega[row], ((0, 1), (0, 1)), mode="wrap").T,
                   (-dx / 2, lx + dx / 2, -dy / 2, ly + dy / 2), (-limit, limit), "Vorticidade"),
                  (chi[row].T, (0, lx, 0, ly),
                   (float(np.min(chi[row])), float(np.max(chi[row]))), "Escalar"))
        for ax, (values, extent, (vmin, vmax), name) in zip(axes[row], panels):
            image = ax.imshow(values, origin="lower", extent=extent, cmap="jet",
                              vmin=vmin, vmax=vmax, interpolation="bilinear")
            ax.set(xlim=(0, lx), ylim=(0, ly), xlabel="x", ylabel="y",
                   title=f"{name}  t={time:.5g}")
            fig.colorbar(image, ax=ax, shrink=0.8)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_evolution(result, output, suffix=""):
    """Gera as séries temporais dos diagnósticos e as três animações."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.animation import PillowWriter
    from matplotlib.colors import Normalize

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    grid, frames, rows = result["grid"], result["frames"], result["records"]
    # Escala fixa ao longo de cada animação, cobrindo os extremos reais.
    omega_limit = max(float(np.max(np.abs(f["omega"]))) for f in frames)
    chi_norm = Normalize(min(0.0, min(float(np.min(f["chi"])) for f in frames)),
                         max(1.0, max(float(np.max(f["chi"])) for f in frames)))
    omega_norm = Normalize(-omega_limit, omega_limit)

    def draw(ax, field, kind, time):
        if kind == "omega":
            values = np.pad(field, ((0, 1), (0, 1)), mode="wrap").T
            bounds = (-grid["dx"] / 2, grid["lx"] + grid["dx"] / 2,
                      -grid["dy"] / 2, grid["ly"] + grid["dy"] / 2)
        else:
            values, bounds = field.T, (0, grid["lx"], 0, grid["ly"])
        ax.imshow(values, origin="lower", extent=bounds, cmap="jet",
                  norm=omega_norm if kind == "omega" else chi_norm, interpolation="bilinear")
        ax.set(xlim=(0, grid["lx"]), ylim=(0, grid["ly"]), xlabel="x", ylabel="y",
               title=f"{'Vorticidade' if kind == 'omega' else 'Escalar'}  t={time:.5g}")

    times = [row["time"] for row in rows]
    series = [(("kinetic_energy",), "evolucao_energia", "Energia"),
              (("enstrophy",), "evolucao_enstrofia", "Enstrofia"),
              (("div_max",), "evolucao_divergencia", "Divergência"),
              (("cfl",), "evolucao_cfl", "CFL"),
              (("chi_mass", "chi_variance"), "evolucao_massa_variancia", "Massa / variância"),
              (("chi_minimum", "chi_maximum"), "evolucao_extremos_escalar", "Extremos de chi")]
    if "x_dipole" in rows[0]:
        series.append((("x_dipole",), "trajetorias_vorticais", "Posição horizontal x"))
    elif "x_positive_1" in rows[0]:
        series.append((tuple(f"x_{sign}_{i}" for sign in ("positive", "negative") for i in (1, 2)),
                       "trajetorias_vorticais", "Posição horizontal x"))
    for keys, name, ylabel in series:
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        for key in keys:
            ax.plot(times, [np.nan if row[key] is None else row[key] for row in rows], label=key)
        ax.set(xlabel="Tempo t", ylabel=ylabel)
        ax.grid(alpha=0.25)
        ax.legend()
        fig.savefig(output / f"{name}{suffix}.png", dpi=200)
        plt.close(fig)
    for fields, name in (("omega", "evolucao_vorticidade"), ("chi", "evolucao_escalar_passivo"),
                         ("omega_chi", "evolucao_combinada")):
        pair = fields == "omega_chi"
        fig, axes = plt.subplots(1, 2 if pair else 1, figsize=(9 if pair else 6, 3.5),
                                 layout="constrained")
        axes = np.atleast_1d(axes)
        with PillowWriter(fps=12).saving(fig, output / f"{name}{suffix}.gif", dpi=100) as writer:
            for frame in frames:
                for ax in axes:
                    ax.clear()
                for ax, kind in zip(axes, ("omega", "chi") if pair else (fields,)):
                    draw(ax, frame[kind], kind, frame["time"])
                writer.grab_frame()
        plt.close(fig)
