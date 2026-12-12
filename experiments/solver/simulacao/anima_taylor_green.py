"""GIFs de Taylor–Green (vorticidade e escalar passivo) no estilo da etapa 9.

Usa a configuração da evolução validada em valida_taylor_green (malha 64²,
dt = 0,01, t até 10) com Re = 10, em que o decaimento exp(-2t/Re) é visível.
O escalar passivo é transportado pelo mesmo esquema dos casos físicos, a
partir da faixa central de 21 colunas de vortex_dipole_scalar; essa condição
inicial é uma escolha de visualização, sem referência no livro.

Os casos físicos usam Pe = 1000 em domínios de comprimento 1 (dipolos) ou 2
(Kelvin–Helmholtz), com 64 células. Aqui o domínio mede 2π: com o mesmo Pe, o
número de Péclet de malha U·Δx·Pe seria cerca de 98, contra cerca de 16 nos
casos físicos, e o esquema centrado deixaria oscilações dispersivas visíveis.
Por isso Pe = 1000/(2π), que mantém o mesmo Péclet de malha (≈ 15,6).
A escala de cores é fixa ao longo de cada animação.
"""

import json
from pathlib import Path

import numpy as np

from experiments.solver.comum.kelvin_helmholtz_common import VORTICITY_CMAP
from experiments.solver.validacao.valida_integracao import PERIODO
from experiments.solver.validacao.valida_taylor_green import solucao_analitica
from src.python.grid import create_grid
from src.python.initial_conditions import vortex_dipole_scalar
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.operators import vorticity
from src.python.passive_scalar import (advance_scalar, initial_scalar_state,
                                       prepare_passive_scalar, scalar_diagnostics)

SAIDA = Path(__file__).parents[1] / "resultados" / "taylor_green"
N, RE, DT, PASSOS, INTERVALO = 64, 10.0, 0.01, 1000, 20
PE = 1000.0 / PERIODO


def simular():
    """Retorna a malha e os quadros (tempo, ω, χ, erro máximo de ω, deriva de massa de χ)."""
    grid = create_grid(PERIODO, PERIODO, N, N)
    exata = solucao_analitica(grid, 0.0, RE)
    estado, _ = solve_navier_stokes(exata["u"], exata["v"], exata["p"], grid, DT, RE, 0)
    preparados = prepare_navier_stokes(grid, DT, RE)
    preparado_escalar = prepare_passive_scalar(grid, DT, PE)
    escalar = initial_scalar_state(vortex_dipole_scalar(grid), estado["u"], estado["v"], grid)
    massa0 = scalar_diagnostics(escalar["chi"], grid)["mass"]
    quadros = []
    for passo in range(PASSOS + 1):
        if passo:
            estado = advance_step(estado, grid, DT, RE, preparados)
            escalar = advance_scalar(escalar, estado["u"], estado["v"], grid, DT, PE, preparado_escalar)
        if passo % INTERVALO == 0:
            omega = vorticity(estado["u"], estado["v"], grid)
            erro = float(np.max(np.abs(omega - solucao_analitica(grid, estado["tempo"], RE)["omega"])))
            deriva = scalar_diagnostics(escalar["chi"], grid)["mass"] - massa0
            if abs(deriva) >= 1e-10:
                raise AssertionError("Massa do escalar acima do limite.")
            quadros.append(dict(time=estado["tempo"], omega=omega, chi=escalar["chi"].copy(),
                                erro=erro, deriva=deriva))
    return grid, quadros


def animar(grid, quadros, caminho):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.animation import PillowWriter
    from matplotlib.colors import Normalize

    x = np.r_[grid["x_primary"], grid["lx"]]
    y = np.r_[grid["y_primary"], grid["ly"]]
    limite = max(float(np.max(np.abs(q["omega"]))) for q in quadros)
    niveis = np.linspace(-limite, limite, 41)
    fig, ax = plt.subplots(figsize=(5.6, 4.5), layout="constrained")
    escala = plt.cm.ScalarMappable(norm=Normalize(-limite, limite), cmap=VORTICITY_CMAP)
    fig.colorbar(escala, ax=ax, label=r"$\omega$")
    with PillowWriter(fps=10).saving(fig, caminho, dpi=150) as writer:
        for q in quadros:
            ax.clear()
            omega = np.pad(q["omega"], ((0, 1), (0, 1)), mode="wrap").T
            ax.contourf(x, y, omega, levels=niveis, cmap=VORTICITY_CMAP, extend="both")
            ax.set(xlim=(0, grid["lx"]), ylim=(0, grid["ly"]), xlabel="$x$", ylabel="$y$",
                   title=f"Vorticidade em $t={q['time']:.3f}$")
            ax.set_aspect("equal")
            writer.grab_frame()
    plt.close(fig)


def animar_escalar(grid, quadros, caminho):
    """Mesmo desenho do escalar em passive_scalar_common.plot_evolution, com 300 dpi."""
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.animation import PillowWriter
    from matplotlib.colors import Normalize

    escala = Normalize(min(0.0, min(float(np.min(q["chi"])) for q in quadros)),
                       max(1.0, max(float(np.max(q["chi"])) for q in quadros)))
    fig, ax = plt.subplots(figsize=(4.5, 4.5), layout="constrained")
    with PillowWriter(fps=12).saving(fig, caminho, dpi=300) as writer:
        for q in quadros:
            ax.clear()
            ax.imshow(q["chi"].T, origin="lower", extent=(0, grid["lx"], 0, grid["ly"]), cmap="jet",
                      norm=escala, interpolation="bilinear")
            ax.set(xlim=(0, grid["lx"]), ylim=(0, grid["ly"]), xlabel="x", ylabel="y",
                   title=f"Escalar  t={q['time']:.5g}")
            writer.grab_frame()
    plt.close(fig)


def main():
    grid, quadros = simular()
    (SAIDA / "figuras").mkdir(parents=True, exist_ok=True)
    animar(grid, quadros, SAIDA / "figuras" / "evolucao_vorticidade.gif")
    animar_escalar(grid, quadros, SAIDA / "figuras" / "evolucao_escalar_passivo.gif")
    registro = dict(caso="Taylor–Green", nx=N, ny=N, re=RE, dt=DT, n_steps=PASSOS,
                    intervalo_quadros=INTERVALO, n_quadros=len(quadros),
                    tempo_final=quadros[-1]["time"],
                    erro_max_omega=max(q["erro"] for q in quadros),
                    omega_max_inicial=float(np.max(np.abs(quadros[0]["omega"]))),
                    omega_max_final=float(np.max(np.abs(quadros[-1]["omega"]))),
                    pe=PE, escalar_inicial="vortex_dipole_scalar (faixa central de 21 colunas)",
                    deriva_massa_escalar_max=max(abs(q["deriva"]) for q in quadros),
                    chi_min_final=float(np.min(quadros[-1]["chi"])),
                    chi_max_final=float(np.max(quadros[-1]["chi"])))
    (SAIDA / "configuracao.json").write_text(json.dumps(registro, indent=2, ensure_ascii=False),
                                             encoding="utf-8")
    print(json.dumps(registro, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
