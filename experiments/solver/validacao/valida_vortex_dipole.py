"""Valida e registra as condições iniciais dos casos 3 e 4 do dipolo."""

import csv
import json
import platform
from pathlib import Path

import numpy as np

from src.python.grid import create_grid
from src.python.initial_conditions import project_initial_velocity, vortex_dipole, vortex_length
from src.python.operators import divergence, vorticity
from src.python.poisson_fft import prepare_poisson_fft


LX = LY = 1.0
NX = NY = 64
RE = 1000.0
CFL = 0.4
PSI0 = 0.01
A = 0.05
INITIAL_DIV_LIMIT = 1e-12
MEAN_LIMIT = 1e-10
OUTPUT = Path(__file__).parents[1] / "resultados" / "vortex_dipole_initial"

VORTICES = {
    3: ((PSI0, 0.25, 0.55), (-PSI0, 0.25, 0.45)),
    4: ((PSI0, 0.25, 0.55), (-PSI0, 0.25, 0.45),
        (-PSI0, 0.75, 0.55), (PSI0, 0.75, 0.45)),
}


def measure(u, v, grid):
    """Mede a condição inicial na localização discreta de cada campo."""
    div = divergence(u, v, grid)
    omega = vorticity(u, v, grid)
    return dict(
        div_max=float(np.max(np.abs(div))),
        div_rms=float(np.sqrt(np.mean(div**2))),
        kinetic_energy=float(0.5 * np.mean(u**2 + v**2)),
        enstrophy=float(0.5 * np.mean(omega**2)),
        u_mean=float(np.mean(u)), v_mean=float(np.mean(v)),
        u_min=float(np.min(u)), u_max=float(np.max(u)),
        v_min=float(np.min(v)), v_max=float(np.max(v)),
        omega_min=float(np.min(omega)), omega_max=float(np.max(omega)),
    )


def validate_cases():
    """Constrói, projeta e verifica os dois casos, sem integração temporal."""
    grid = create_grid(LX, LY, NX, NY)
    prepared = prepare_poisson_fft(NX, NY, grid["dx"], grid["dy"])
    results = {}
    for case in (3, 4):
        u_star, v_star = vortex_dipole(grid, case)
        original_u, original_v = u_star.copy(), v_star.copy()
        u0, v0 = project_initial_velocity(u_star, v_star, grid, prepared)
        np.testing.assert_array_equal(u_star, original_u)
        np.testing.assert_array_equal(v_star, original_v)
        original = measure(u_star, v_star, grid)
        projected = measure(u0, v0, grid)
        correction_u = float(np.max(np.abs(u0 - u_star)))
        correction_v = float(np.max(np.abs(v0 - v_star)))
        mean_delta_u = abs(projected["u_mean"] - original["u_mean"])
        mean_delta_v = abs(projected["v_mean"] - original["v_mean"])
        omega_star = vorticity(u_star, v_star, grid)
        omega0 = vorticity(u0, v0, grid)
        omega_difference = omega0 - omega_star
        if projected["div_max"] >= INITIAL_DIV_LIMIT:
            raise AssertionError(f"Divergência inicial excessiva no caso {case}.")
        if mean_delta_u >= MEAN_LIMIT or mean_delta_v >= MEAN_LIMIT:
            raise AssertionError(f"Média de velocidade alterada no caso {case}.")
        if not all(np.isfinite(field).all() and field.dtype == np.float64
                   for field in (u_star, v_star, u0, v0, omega_star, omega0)):
            raise AssertionError(f"Campo não finito ou fora de float64 no caso {case}.")
        record = dict(
            case=case, nx=NX, ny=NY, n_vortices=len(VORTICES[case]),
            lv=vortex_length(VORTICES[case][0][1], VORTICES[case][0][2], LX, LY),
            u_min_original=original["u_min"], u_max_original=original["u_max"],
            v_min_original=original["v_min"], v_max_original=original["v_max"],
            div_max_original=original["div_max"], div_max_projected=projected["div_max"],
            div_rms_original=original["div_rms"], div_rms_projected=projected["div_rms"],
            correction_u=correction_u, correction_v=correction_v,
            u_mean_original=original["u_mean"], u_mean_projected=projected["u_mean"],
            v_mean_original=original["v_mean"], v_mean_projected=projected["v_mean"],
            mean_delta_u=mean_delta_u, mean_delta_v=mean_delta_v,
            kinetic_energy_original=original["kinetic_energy"],
            kinetic_energy_projected=projected["kinetic_energy"],
            enstrophy_original=original["enstrophy"],
            enstrophy_projected=projected["enstrophy"],
            omega_min_projected=projected["omega_min"],
            omega_max_projected=projected["omega_max"],
            omega_difference_max=float(np.max(np.abs(omega_difference))),
            omega_difference_rms=float(np.sqrt(np.mean(omega_difference**2))),
            incompressible=True,
        )
        results[case] = dict(record=record, u_star=u_star, v_star=v_star,
                             u0=u0, v0=v0, omega_star=omega_star, omega0=omega0)
    return grid, results


def export_results(grid, results, output=OUTPUT):
    """Exporta parâmetros, métricas e campos completos em arquivos reproduzíveis."""
    import matplotlib

    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    metadata = dict(
        lx=LX, ly=LY, nx=NX, ny=NY, dx=grid["dx"], dy=grid["dy"],
        re=RE, nu=1.0 / RE, cfl_reference=CFL, psi0=PSI0, a=A,
        initial_divergence_limit=INITIAL_DIV_LIMIT, mean_limit=MEAN_LIMIT,
        vortices={str(case): [dict(psi0=psi0, xv=xv, yv=yv,
                                   lv=vortex_length(xv, yv, LX, LY))
                             for psi0, xv, yv in VORTICES[case]] for case in (3, 4)},
        python_version=platform.python_version(), numpy_version=np.__version__,
        matplotlib_version=matplotlib.__version__,
    )
    with (output / "configuracao.json").open("w", encoding="utf-8") as file:
        json.dump(metadata, file, ensure_ascii=False, indent=2)
        file.write("\n")
    with (output / "metricas.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[3]["record"].keys())
        writer.writeheader()
        writer.writerows(results[case]["record"] for case in (3, 4))
    for case in (3, 4):
        result = results[case]
        parameters = np.array([
            (psi0, xv, yv, vortex_length(xv, yv, LX, LY))
            for psi0, xv, yv in VORTICES[case]
        ], dtype=np.float64)
        np.savez_compressed(
            output / f"campos_caso{case}.npz",
            x_primary=grid["x_primary"], y_primary=grid["y_primary"],
            x_secondary=grid["x_secondary"], y_secondary=grid["y_secondary"],
            u_original=result["u_star"], v_original=result["v_star"],
            u_projected=result["u0"], v_projected=result["v0"],
            omega_original=result["omega_star"], omega_projected=result["omega0"],
            vortices=parameters,
        )


def plot_results(grid, results, output=OUTPUT):
    """Gera quiver nas células e vorticidade nos vértices, em t=0."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.colors import Normalize

    output = Path(output) / "figuras"
    output.mkdir(parents=True, exist_ok=True)
    x, y = grid["x_secondary"], grid["y_secondary"]
    xv, yv = grid["x_primary"], grid["y_primary"]
    for case in (3, 4):
        result = results[case]
        velocity = (("original", result["u_star"], result["v_star"]),
                    ("projetada", result["u0"], result["v0"]))
        centered = []
        for label, u, v in velocity:
            uc = 0.5 * (u + np.roll(u, -1, axis=0))
            vc = 0.5 * (v + np.roll(v, -1, axis=1))
            centered.append((label, uc, vc, np.hypot(uc, vc)))
        speed_limit = max(float(np.max(item[3])) for item in centered)
        for label, uc, vc, speed in centered:
            fig, ax = plt.subplots(figsize=(7, 6), layout="constrained")
            stride = 4
            arrows = ax.quiver(x[::stride], y[::stride],
                               uc[::stride, ::stride].T, vc[::stride, ::stride].T,
                               speed[::stride, ::stride].T, cmap="viridis",
                               norm=Normalize(0, speed_limit), angles="xy",
                               scale_units="xy", scale=2.0, pivot="middle")
            fig.colorbar(arrows, ax=ax, label="Módulo da velocidade")
            ax.set(xlim=(0, LX), ylim=(0, LY), xlabel="$x$", ylabel="$y$",
                   title=f"Caso {case}: velocidade {label} em $t=0$")
            ax.set_aspect("equal")
            fig.savefig(output / f"caso{case}_velocidade_{label}.png", dpi=300)
            plt.close(fig)

        limit = max(float(np.max(np.abs(result[key])))
                    for key in ("omega_star", "omega0"))
        levels = np.linspace(-limit, limit, 41)
        fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
        for ax, (label, omega) in zip(axes, (("Original", result["omega_star"]),
                                               ("Projetada", result["omega0"]))):
            image = ax.contourf(xv, yv, omega.T, levels=levels, cmap="jet", extend="both")
            ax.set(xlim=(0, LX), ylim=(0, LY), xlabel="$x$", ylabel="$y$",
                   title=f"Caso {case}: vorticidade {label.lower()} em $t=0$")
            ax.set_aspect("equal")
        fig.colorbar(image, ax=axes.tolist(), label=r"$\omega$")
        fig.savefig(output / f"caso{case}_vorticidade_comparacao.png", dpi=300)
        plt.close(fig)


def main():
    grid, results = validate_cases()
    export_results(grid, results)
    plot_results(grid, results)
    for case in (3, 4):
        record = results[case]["record"]
        print(f"Caso {case}: {record['n_vortices']} vórtices; "
              f"divergência original={record['div_max_original']:.6g}; "
              f"projetada={record['div_max_projected']:.6g}; "
              f"correções máximas=({record['correction_u']:.6g}, "
              f"{record['correction_v']:.6g})")
    print(f"Resultados: {OUTPUT}")


if __name__ == "__main__":
    main()
