"""Audita a propagação do caso 3 sem alterar o solver ou os ensaios anteriores."""

import csv
import json
from pathlib import Path

import numpy as np

from experiments.solver.simulacao import simula_vortex_dipole_caso3 as case3
from src.python.adi import solve_adi
from src.python.convection import convective_terms
from src.python.initial_conditions import project_initial_velocity, vortex_length, vortex_velocity
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import laplacian, vorticity
from src.python.poisson_fft import prepare_poisson_fft


OUTPUT = Path(__file__).parents[1] / "resultados" / "caso3_dipolo"


def parabolic_offset(field, index, axis):
    """Deslocamento em células do extremo por parábola nos três nós periódicos."""
    indices = list(index)
    n = field.shape[axis]
    indices[axis] = (index[axis] - 1) % n
    left = float(field[tuple(indices)])
    indices[axis] = (index[axis] + 1) % n
    right = float(field[tuple(indices)])
    center = float(field[index])
    curvature = left - 2 * center + right
    if curvature == 0:
        raise ValueError("Curvatura local nula: o ajuste subcelular é indefinido.")
    offset = 0.5 * (left - right) / curvature
    if not np.isfinite(offset) or abs(offset) > 0.5 + 1e-12:
        raise ValueError("O extremo parabólico saiu da vizinhança local.")
    return offset


def subcell_cores(omega, grid):
    """Estima os dois extremos nos vértices com resolução subcelular."""
    positions = {}
    for name, index in (("positive", np.unravel_index(np.argmax(omega), omega.shape)),
                        ("negative", np.unravel_index(np.argmin(omega), omega.shape))):
        positions[f"x_{name}_discrete"] = float(grid["x_primary"][index[0]])
        positions[f"y_{name}_discrete"] = float(grid["y_primary"][index[1]])
        positions[f"x_{name}_subcell"] = (
            (index[0] + parabolic_offset(omega, index, 0)) * grid["dx"] % grid["lx"]
        )
        positions[f"y_{name}_subcell"] = (
            (index[1] + parabolic_offset(omega, index, 1)) * grid["dy"] % grid["ly"]
        )
    xp, xn = positions["x_positive_subcell"], positions["x_negative_subcell"]
    yp, yn = positions["y_positive_subcell"], positions["y_negative_subcell"]
    positions["x_dipole_subcell"] = (xp + periodic_difference(xp, xn, grid["lx"]) / 2) % grid["lx"]
    positions["y_dipole_subcell"] = (yp + periodic_difference(yp, yn, grid["ly"]) / 2) % grid["ly"]
    return positions


def periodic_difference(start, end, length):
    """Distância orientada mais curta no intervalo periódico."""
    return (end - start + length / 2) % length - length / 2


def initial_audit():
    """Compara a fórmula analítica, amostragem original e projeção inicial."""
    grid, us, vs, u0, v0, _ = case3.prepare_case()
    lv = vortex_length(0.25, 0.55, grid["lx"], grid["ly"])
    u_mid = sum(float(vortex_velocity(0.25, 0.5, sign * case3.PSI0,
                                      0.25, y, lv)[0])
                for sign, y in ((1, 0.55), (-1, 0.45)))
    expected = 4 * case3.A * case3.PSI0 / lv**2 * np.exp(-case3.A**2 / lv**2)
    omega_star = vorticity(us, vs, grid)
    omega0 = vorticity(u0, v0, grid)
    positive = np.unravel_index(np.argmax(omega0), omega0.shape)
    negative = np.unravel_index(np.argmin(omega0), omega0.shape)
    core_data = {}
    for name, (i, j) in (("positive", positive), ("negative", negative)):
        core_data[f"y_{name}_peak"] = float(grid["y_primary"][j])
        core_data[f"u_{name}_peak"] = float(0.5 * (u0[i, j - 1] + u0[i, j]))
    return dict(
        u_mid_analytic=u_mid, u_mid_formula=float(expected),
        u_original_max=float(np.max(np.abs(us))),
        v_original_max=float(np.max(np.abs(vs))),
        u_projected_max=float(np.max(np.abs(u0))),
        v_projected_max=float(np.max(np.abs(v0))),
        omega_original_max=float(np.max(omega_star)),
        omega_original_min=float(np.min(omega_star)),
        omega_projected_max=float(np.max(omega0)),
        omega_projected_min=float(np.min(omega0)),
        kinetic_energy_original=float(0.5 * np.mean(us**2 + vs**2)),
        kinetic_energy_projected=float(0.5 * np.mean(u0**2 + v0**2)),
        enstrophy_original=float(0.5 * np.mean(omega_star**2)),
        enstrophy_projected=float(0.5 * np.mean(omega0**2)),
        projection_u_max=float(np.max(np.abs(u0 - us))),
        projection_v_max=float(np.max(np.abs(v0 - vs))),
        omega_projection_max=float(np.max(np.abs(omega0 - omega_star))),
        omega_projection_rms=float(np.sqrt(np.mean((omega0 - omega_star)**2))),
        re=case3.RE, nu=1 / case3.RE, lv=float(lv),
        **core_data,
    )


def step_audit(result):
    """Confere termos ativos, preparação viscosa e histórico dos dois primeiros passos."""
    grid, dt = result["grid"], result["dt"]
    _, _, _, u0, v0, p0 = case3.prepare_case(grid["nx"], grid["ny"])
    hu0, hv0 = convective_terms(u0, v0, grid)
    first = result["first_step"]
    np.testing.assert_allclose(first["Hu_anterior"], hu0, rtol=0, atol=0)
    np.testing.assert_allclose(first["Hv_anterior"], hv0, rtol=0, atol=0)
    prepared = prepare_navier_stokes(grid, dt, case3.RE)
    second = advance_step(first, grid, dt, case3.RE, prepared)
    hu1, hv1 = convective_terms(first["u"], first["v"], grid)
    np.testing.assert_allclose(second["Hu_anterior"], hu1, rtol=0, atol=0)
    np.testing.assert_allclose(second["Hv_anterior"], hv1, rtol=0, atol=0)
    direct, _ = solve_navier_stokes(u0, v0, p0, grid, dt, case3.RE, 2)
    for key in ("u", "v", "p", "Hu_anterior", "Hv_anterior"):
        np.testing.assert_allclose(second[key], direct[key], rtol=0, atol=0)
    poisson = prepare_poisson_fft(grid["nx"], grid["ny"], grid["dx"], grid["dy"])
    hu_sol, hv_sol = project_initial_velocity(hu0, hv0, grid, poisson)
    beta_measured = {}
    for direction, axis in (("x", 0), ("y", 1)):
        n = grid["nx"] if axis == 0 else grid["ny"]
        wave = np.sin(2 * np.pi * np.arange(n) / n)
        mode = np.broadcast_to(wave[:, None] if axis == 0 else wave[None, :],
                               (grid["nx"], grid["ny"]))
        response = solve_adi(mode, prepared[0])
        gain = float(np.sum(mode * response) / np.sum(mode**2))
        residual = float(np.max(np.abs(response - gain * mode)))
        if residual >= 1e-12:
            raise AssertionError("O modo de Fourier não é autovetor do ADI preparado.")
        beta_measured[direction] = (1 / gain - 1) / (4 * np.sin(np.pi / n)**2)
    if any(abs(row["time"] - row["step"] * dt) >= case3.TIME_LIMIT
           for row in result["records"]):
        raise AssertionError("O tempo acumulado não corresponde aos passos.")
    return dict(
        dt=dt, time_first=first["tempo"], time_second=second["tempo"],
        first_iteration=first["iteracao"], second_iteration=second["iteracao"],
        convective_u_max=float(np.max(np.abs(hu0))),
        convective_v_max=float(np.max(np.abs(hv0))),
        solenoidal_convective_u_max=float(np.max(np.abs(hu_sol))),
        solenoidal_convective_v_max=float(np.max(np.abs(hv_sol))),
        viscous_u_max=float(np.max(np.abs(laplacian(u0, grid) / case3.RE))),
        viscous_v_max=float(np.max(np.abs(laplacian(v0, grid) / case3.RE))),
        adi_kappa=prepared[0].kappa,
        expected_adi_beta_x=dt / (2 * case3.RE * grid["dx"]**2),
        expected_adi_beta_y=dt / (2 * case3.RE * grid["dy"]**2),
        measured_adi_beta_x=beta_measured["x"],
        measured_adi_beta_y=beta_measured["y"],
        history_changed_after_first=bool(np.max(np.abs(hu1 - hu0)) > 0
                                         or np.max(np.abs(hv1 - hv0)) > 0),
    )


def trajectory_rows(result, label):
    """Retém tempos efetivos e extremos discretos e subcelulares dos snapshots."""
    grid = result["grid"]
    records = result["records"]
    rows = []
    for requested, item in result["snapshots"].items():
        data = subcell_cores(item["omega"], grid)
        record = records[item["step"]]
        rows.append(dict(run=label, nx=grid["nx"], n_steps=result["n_steps"],
                         requested_time=requested, effective_time=item["time"],
                         step=item["step"], dt=result["dt"],
                         x_dipole_discrete=record["x_dipole"],
                         omega_max=record["omega_max"], omega_min=record["omega_min"],
                         **data))
    for row in rows:
        for method in ("discrete", "subcell"):
            for core in ("positive", "negative", "dipole"):
                key = f"x_{core}_{method}"
                row[f"displacement_{core}_{method}"] = periodic_difference(
                    rows[0][key], row[key], grid["lx"]
                )
    return rows


def run_audit(output=OUTPUT):
    """Executa as três configurações e grava somente resultados próprios da auditoria."""
    initial = initial_audit()
    trajectories = []
    runs = []
    for label, nx, n_steps in (("64_original", 64, 40), ("64_half_dt", 64, 80),
                               ("128_cfl", 128, 81)):
        result = case3.simulate_case(nx=nx, ny=nx, n_steps=n_steps)
        rows = trajectory_rows(result, label)
        trajectories.extend(rows)
        records = result["records"]
        runs.append(dict(label=label, nx=nx, n_steps=n_steps, dt=result["dt"],
                         cfl_max=max(row["cfl"] for row in records),
                         div_max=max(row["div_max"] for row in records),
                         energy_initial=records[0]["kinetic_energy"],
                         energy_final=records[-1]["kinetic_energy"],
                         enstrophy_initial=records[0]["enstrophy"],
                         enstrophy_final=records[-1]["enstrophy"],
                         x_discrete_initial=rows[0]["x_dipole_discrete"],
                         x_discrete_final=rows[-1]["x_dipole_discrete"],
                         x_subcell_initial=rows[0]["x_dipole_subcell"],
                         x_subcell_final=rows[-1]["x_dipole_subcell"],
                         displacement_discrete=rows[-1]["displacement_dipole_discrete"],
                         displacement_subcell=rows[-1]["displacement_dipole_subcell"],
                         translation_velocity_subcell=(
                             rows[-1]["displacement_dipole_subcell"] / records[-1]["time"]
                         )))
        if label == "64_original":
            temporal = step_audit(result)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with (output / "investigacao_auditoria.json").open("w", encoding="utf-8") as file:
        json.dump(dict(initial=initial, temporal=temporal, runs=runs), file,
                  ensure_ascii=False, indent=2)
        file.write("\n")
    with (output / "investigacao_trajetorias.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=trajectories[0].keys())
        writer.writeheader()
        writer.writerows(trajectories)
    return initial, temporal, runs, trajectories


def compare_saved_cases(alternative=case3.OUTPUT):
    """Compara a saída alternativa com o caso publicado calculado em memória."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from experiments.solver.comum.kelvin_helmholtz_common import VORTICITY_CMAP

    alternative = Path(alternative)
    published = case3.simulate_case()
    grid = published["grid"]
    published_fields = dict(
        requested_times=np.array(list(published["snapshots"])),
        times=np.array([item["time"] for item in published["snapshots"].values()]),
        omega=np.stack([item["omega"] for item in published["snapshots"].values()]),
        x_primary=grid["x_primary"], y_primary=grid["y_primary"],
    )
    published_config = dict(psi0=case3.PSI0, nx=grid["nx"], ny=grid["ny"],
                            dx=grid["dx"], dy=grid["dy"], lx=grid["lx"], ly=grid["ly"])
    configs = [published_config,
               json.loads((alternative / "configuracao.json").read_text(encoding="utf-8"))]
    if [config["psi0"] for config in configs] != [case3.PSI0, 0.1]:
        raise ValueError("Os ensaios devem conter psi0=0,01 e psi0=0,1, nessa ordem.")
    with (alternative / "trajetoria_dipolo.csv").open(encoding="utf-8", newline="") as file:
        alternative_trajectory = [{key: float(value) for key, value in row.items()}
                                  for row in csv.DictReader(file)]
    trajectories = [published["records"], alternative_trajectory]
    with np.load(alternative / "campos.npz") as data:
        alternative_fields = {key: data[key].copy() for key in
                              ("requested_times", "times", "omega", "x_primary", "y_primary")}
    fields = [published_fields, alternative_fields]
    for data in fields:
        np.testing.assert_allclose(data["requested_times"], case3.SNAPSHOT_TIMES, rtol=0, atol=0)
    figure_data = json.loads((OUTPUT / "investigacao_intensidade.json")
                             .read_text(encoding="utf-8"))["figure_12_7"]
    output = alternative / "figuras"
    output.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    for config, rows, data in zip(configs, trajectories, fields):
        label = rf"$\psi_0=\pm{config['psi0']:g}$"
        line, = ax.plot([row["time"] for row in rows],
                        [row["x_dipole"] for row in rows], label=label)
        grid = dict(nx=config["nx"], ny=config["ny"], dx=config["dx"], dy=config["dy"],
                    lx=config["lx"], ly=config["ly"], x_primary=data["x_primary"],
                    y_primary=data["y_primary"])
        x_subcell = [subcell_cores(omega, grid)["x_dipole_subcell"]
                     for omega in data["omega"]]
        ax.scatter(data["times"], x_subcell, color=line.get_color(), marker="o",
                   s=28, label=label + " (subcélula)")
    if figure_data:
        ax.scatter([item["time"] for item in figure_data],
                   [item["x_dipole"] for item in figure_data], color="black", marker="x",
                   s=55, label="Figura 12.7 (centroide de pixels)")
    ax.set(xlabel="Tempo $t$", ylabel="Centro horizontal do dipolo $x$",
           title="Propagação do dipolo: intensidades publicada e alternativa",
           xlim=(0, 1.02 * case3.T_FINAL))
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    fig.savefig(output / "comparacao_trajetorias.png", dpi=300)
    plt.close(fig)

    absolute_limit = max(float(np.max(np.abs(data["omega"]))) for data in fields)
    for normalized, filename in ((False, "comparacao_vorticidade_absoluta.png"),
                                 (True, "comparacao_vorticidade_normalizada.png")):
        fig, axes = plt.subplots(4, 2, figsize=(9, 15), layout="constrained")
        for col, (config, data) in enumerate(zip(configs, fields)):
            initial_limit = float(np.max(np.abs(data["omega"][0])))
            for row, omega in enumerate(data["omega"]):
                field = omega / initial_limit if normalized else omega
                limit = 1.0 if normalized else absolute_limit
                x = np.r_[data["x_primary"], config["lx"]]
                y = np.r_[data["y_primary"], config["ly"]]
                image = axes[row, col].contourf(
                    x, y, np.pad(field, ((0, 1), (0, 1)), mode="wrap").T,
                    levels=np.linspace(-limit, limit, 41), cmap=VORTICITY_CMAP, extend="both")
                axes[row, col].set(xlim=(0, config["lx"]), ylim=(0, config["ly"]),
                                   xlabel="$x$", ylabel="$y$",
                                   title=(rf"$\psi_0=\pm{config['psi0']:g}$, "
                                          rf"$t={data['times'][row]:.6f}$"))
                axes[row, col].set_aspect("equal")
        fig.colorbar(image, ax=axes.ravel().tolist(),
                     label=r"$\omega/\max|\omega(0)|$" if normalized else r"$\omega$")
        fig.savefig(output / filename, dpi=300)
        plt.close(fig)

    comparison = []
    for index, requested in enumerate(case3.SNAPSHOT_TIMES):
        row = dict(requested_time=requested)
        for label, config, data, trajectory in zip(("published", "alternative"), configs,
                                                    fields, trajectories):
            grid = dict(nx=config["nx"], ny=config["ny"], dx=config["dx"], dy=config["dy"],
                        lx=config["lx"], ly=config["ly"], x_primary=data["x_primary"],
                        y_primary=data["y_primary"])
            core = subcell_cores(data["omega"][index], grid)
            nearest = min(trajectory, key=lambda item: abs(item["time"] - data["times"][index]))
            row[label] = dict(effective_time=float(data["times"][index]),
                              x_dipole_discrete=nearest["x_dipole"],
                              x_dipole_subcell=core["x_dipole_subcell"],
                              omega_min=float(np.min(data["omega"][index])),
                              omega_max=float(np.max(data["omega"][index])))
        comparison.append(row)
    summary = dict(snapshots=comparison,
                   displacement_figure=float(figure_data[-1]["x_dipole"]
                                             - figure_data[0]["x_dipole"]),
                   displacement_published=float(comparison[-1]["published"]["x_dipole_subcell"]
                                                - comparison[1]["published"]["x_dipole_subcell"]),
                   displacement_alternative=float(comparison[-1]["alternative"]["x_dipole_subcell"]
                                                  - comparison[1]["alternative"]["x_dipole_subcell"]))
    with (alternative / "comparacao_casos.json").open("w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=2)
        file.write("\n")
    return summary


def main():
    initial, temporal, runs, _ = run_audit()
    print(f"Velocidade analítica no ponto médio: {initial['u_mid_analytic']:.12g}")
    print(f"Convecção solenoidal horizontal máxima: "
          f"{temporal['solenoidal_convective_u_max']:.12g}")
    for run in runs:
        print(f"{run['label']}: deslocamento discreto={run['displacement_discrete']:.9g}; "
              f"subcelular={run['displacement_subcell']:.9g}")
    print(f"Resultados: {OUTPUT}")


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--compare"]:
        print(json.dumps(compare_saved_cases(), ensure_ascii=False, indent=2))
    else:
        main()
