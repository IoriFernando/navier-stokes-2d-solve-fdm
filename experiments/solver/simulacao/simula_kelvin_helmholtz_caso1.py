"""Simulação reproduzível do caso 1 de Kelvin–Helmholtz."""

from pathlib import Path

from experiments.solver.comum import kelvin_helmholtz_common as common


LX, LY = 2.0, 1.0
NX, NY = 64, 64
RE, CFL = 1000.0, 0.2
U0, PJ, RJ, AX, LAMBDA_X = 1.0, 20.0, 0.25, 0.5, 1.0
INTERVAL = 0.15
SNAPSHOT_INTERVALS = (0, 1, 3, 7)
SNAPSHOT_TIMES = (0.0, 0.15, 0.45, 1.05)
ANIMATION_START = 0.0
ANIMATION_STRIDE = 6
INITIAL_DIV_LIMIT = 1e-12
DIV_LIMIT = 1e-10
MEAN_LIMIT = 1e-10
CFL_MARGIN = 1e-12
TIME_LIMIT = 1e-12
OUTPUT = Path(__file__).parents[1] / "resultados" / "kelvin_helmholtz_caso1"

CONFIG = common.CaseConfig(
    lx=LX, ly=LY, nx=NX, ny=NY, re=RE, cfl=CFL,
    u0=U0, pj=PJ, rj=RJ, ax=AX, lambda_x=LAMBDA_X,
    interval=INTERVAL, snapshot_intervals=SNAPSHOT_INTERVALS,
    snapshot_times=SNAPSHOT_TIMES, snapshot_names=("t000", "t015", "t045", "t105"),
    animation_name="vorticidade_t000_t105.gif", animation_stride=ANIMATION_STRIDE,
    initial_div_limit=INITIAL_DIV_LIMIT, div_limit=DIV_LIMIT,
    mean_limit=MEAN_LIMIT, cfl_margin=CFL_MARGIN, time_limit=TIME_LIMIT,
)


def prepare_case(nx=NX, ny=NY):
    """Constrói a malha e o estado inicial original e projetado."""
    return common.prepare_case(CONFIG, nx, ny)


def choose_time_step(u, v, grid, steps_per_interval=None):
    """Calcula o limite inicial de CFL e um passo constante."""
    return common.choose_time_step(CONFIG, u, v, grid, steps_per_interval)


def measure(estado, grid, dt):
    """Calcula os diagnósticos escalares do estado."""
    return common.measure(estado, grid, dt)


def simulate_case(nx=NX, ny=NY, intervals=7, steps_per_interval=None):
    """Executa o caso 1 até o intervalo solicitado."""
    return common.simulate_case(CONFIG, nx, ny, intervals, steps_per_interval)


def export_results(result, output=OUTPUT, elapsed_seconds=None, attempts=()):
    """Grava a configuração, os diagnósticos e os campos do caso 1."""
    return common.export_results(CONFIG, result, output, elapsed_seconds, attempts)


def plot_results(result, output=OUTPUT):
    """Gera os mapas de vorticidade e as séries do caso 1."""
    return common.plot_results(CONFIG, result, output)


def plot_animation(result, output=OUTPUT):
    """Gera a animação de vorticidade do caso 1."""
    return common.plot_animation(CONFIG, result, output)


def main():
    """Executa o caso completo, ajustando o passo entre tentativas se necessário."""
    result, elapsed, attempts = common.run_case(CONFIG, OUTPUT)
    print(f"Passos: {len(result['records']) - 1}; dt: {result['dt']:.12g}; "
          f"CFL máximo: {attempts[-1]['cfl_max']:.12g}; tempo de simulação: {elapsed:.3f} s")
    print(f"Resultados: {OUTPUT}")


if __name__ == "__main__":
    main()
