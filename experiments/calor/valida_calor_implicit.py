"""Validação numérica do ADI no problema periódico do calor."""

import numpy as np

from experiments.calor.caso_periodico import (
    amplitude_discreta,
    autovalores,
    create_heat_case,
    error_norms,
    erro_maximo,
    verificar_ordens,
)
from src.python.adi import prepare_adi, solve_adi
from src.python.grid import create_grid
from src.python.heat_explicit import heat_step as explicit_step
from src.python.heat_explicit import stable_time_step
from src.python.heat_implicit import heat_step, solve_heat
from src.python.operators import laplacian
from src.python.thomas import Thomas


def validar_sistemas_direcionais(prepared):
    system_x, system_y = prepared

    print("direcao n beta erro_absoluto diferenca_numpy residuo")
    for direction, system, n, beta in (
        ("x", system_x, 20, 400 / 41),
        ("y", system_y, 50, 625 / 41),
    ):
        identity = np.eye(n)
        neighbors = np.roll(identity, 1, axis=1) + np.roll(identity, -1, axis=1)
        matrix = (1 + 2 * beta) * identity - beta * neighbors
        expected = np.linspace(-1.0, 1.0, n)
        rhs = matrix @ expected
        result = Thomas.solve_cyclic_thomas(system, rhs)

        error = np.linalg.norm(result - expected)
        difference_numpy = np.linalg.norm(result - np.linalg.solve(matrix, rhs))
        residual = np.linalg.norm(matrix @ result - rhs)
        metrics = (error, difference_numpy, residual)
        print(direction, n, f"{beta:.12e}", *(f"{value:.12e}" for value in metrics))

        if not all(np.isfinite(value) and value <= 1e-12 for value in metrics):
            raise AssertionError(f"O sistema em {direction} excedeu a tolerância de validação.")


def caso_fatorado():
    """Retorna a malha, o passo, a matriz de referência e o campo conhecido."""
    grid = create_grid(2.0, 3.0, 4, 3)
    matrix_x = np.array([
        [3.0, -1.0, 0.0, -1.0],
        [-1.0, 3.0, -1.0, 0.0],
        [0.0, -1.0, 3.0, -1.0],
        [-1.0, 0.0, -1.0, 3.0],
    ])
    matrix_y = np.array([
        [1.5, -0.25, -0.25],
        [-0.25, 1.5, -0.25],
        [-0.25, -0.25, 1.5],
    ])
    expected = np.array([
        [1.0, -1.0, 0.5],
        [-2.0, 0.0, -0.5],
        [0.0, 1.0, 2.0],
        [3.0, -0.5, -1.0],
    ])
    return grid, 0.5, np.kron(matrix_y, matrix_x), expected


def validar_aplicacao_adi():
    grid, dt, matrix, expected = caso_fatorado()
    exact = expected.ravel(order="F")
    rhs = matrix @ exact
    result = solve_adi(rhs.reshape(expected.shape, order="F"), prepare_adi(grid, dt))
    result = result.ravel(order="F")
    reference = np.linalg.solve(matrix, rhs)
    error = np.linalg.norm(result - exact) / np.linalg.norm(exact)
    difference_numpy = np.linalg.norm(result - reference) / np.linalg.norm(reference)
    residual = np.linalg.norm(matrix @ result - rhs) / np.linalg.norm(rhs)

    print(f"erro_relativo={error:.12e}")
    print(f"diferenca_relativa_numpy={difference_numpy:.12e}")
    print(f"residuo_relativo={residual:.12e}")
    metrics = (error, difference_numpy, residual)
    if not all(np.isfinite(value) and value <= 1e-12 for value in metrics):
        raise AssertionError("A aplicação do ADI excedeu a tolerância de validação.")


def validar_passo_calor_implicito(grid, source, mode, dt, prepared):

    print("amplitude_inicial amplitude_esperada erro_maximo")
    for amplitude in (0.0, 0.25):
        result = heat_step(amplitude * mode, source, grid, dt, prepared)
        expected = amplitude_discreta(amplitude, grid, dt)
        error = np.max(np.abs(result - expected * mode))
        print(f"{amplitude:.2f} {expected:.12e} {error:.12e}")
        if not np.isfinite(error) or error > 1e-12:
            raise AssertionError("O passo térmico excedeu a tolerância de validação.")


def validar_laco_calor_implicito(grid, initial, source, mode, dt):
    tol = 1e-6
    converged = solve_heat(initial, source, grid, dt, tol, 1000, residual_tol=1e-5)
    limited = solve_heat(initial, source, grid, dt, tol, 1, residual_tol=1e-5)

    for result in (converged, limited):
        iterations = result["iterations"]
        print(
            f"parada={result['stop_reason']} passos={iterations} "
            f"tempo_simulado={iterations * dt:.12e} epsilon={result['epsilon']:.12e}"
        )
        history = result["epsilon_history"]
        if history.shape != (iterations,) or history[-1] != result["epsilon"]:
            raise AssertionError("O histórico do incremento divergiu do número de passos.")
        print("historico_epsilon", *(f"{value:.12e}" for value in history))

    if (
        converged["stop_reason"] != "tolerance"
        or converged["iterations"] != 5
        or not converged["epsilon"] < tol
    ):
        raise AssertionError("A parada por tolerância não ocorreu como previsto.")
    if limited["stop_reason"] != "max_iter" or limited["iterations"] != 1:
        raise AssertionError("A parada por limite não ocorreu como previsto.")
    if not limited["epsilon"] >= tol:
        raise AssertionError("A norma do incremento na parada por limite é inválida.")

    eigenvalue = sum(autovalores(grid))
    discrete_steady = (5 * np.pi**2 / eigenvalue) * mode
    final_field = converged["u"]
    residual = converged["stationary_residual"]
    discrete_l2, discrete_max = error_norms(final_field, discrete_steady)
    continuous_l2, continuous_max = error_norms(final_field, mode)
    print(f"residuo_estacionario_Linf={residual:.12e}")
    print("referencia L2_normalizado Linf")
    print(f"estacionaria_discreta {discrete_l2:.12e} {discrete_max:.12e}")
    print(f"estacionaria_continua {continuous_l2:.12e} {continuous_max:.12e}")

    if not (
        residual <= 1e-5
        and discrete_max <= 1e-7
        and continuous_l2 <= 0.005
        and continuous_max <= 0.01
    ):
        raise AssertionError("Os erros ou o resíduo excederam os limites de validação.")


def fator_direcional(field, dt, spacing, axis):
    neighbors = np.roll(field, 1, axis=axis) + np.roll(field, -1, axis=axis)
    return field - (dt / 2) * (neighbors - 2 * field) / spacing**2


def verificar_fatoracao(grid, initial, source, mode):
    eigenvalue = sum(autovalores(grid))
    operator_errors, step_errors = [], []
    for dt in (0.002, 0.001, 0.0005, 0.00025):
        intermediate = fator_direcional(mode, dt, grid["dy"], axis=1)
        factored = fator_direcional(intermediate, dt, grid["dx"], axis=0)
        unfactored = mode - (dt / 2) * laplacian(mode, grid)
        operator_errors.append(erro_maximo(factored, unfactored))

        adi = heat_step(initial, source, grid, dt, prepare_adi(grid, dt))
        crank_nicolson = dt * source / (1 + dt * eigenvalue / 2)
        step_errors.append(erro_maximo(adi, crank_nicolson))
    verificar_ordens("fatoracao_operador", operator_errors, 1.99, 2.01)
    verificar_ordens("fatoracao_avanco", step_errors, 2.9, 3.05)


def verificar_estabilidade(grid, initial):
    x, y = grid["u"]
    max_error = 0.0
    for dt in (2 / 41, 1.0, 10.0):
        prepared = prepare_adi(grid, dt)
        for m, k in ((3, 0), (0, 7), (3, 7)):
            wave = np.cos(2 * np.pi * m * x[:, None]) * np.cos(np.pi * k * y[None, :])
            qx, qy = (dt * value / 2 for value in autovalores(grid, m, k))
            factor = ((1 - qx) / (1 + qx)) * ((1 - qy) / (1 + qy))
            result = heat_step(wave, initial, grid, dt, prepared)
            max_error = max(max_error, erro_maximo(result, factor * wave))
            if not np.linalg.norm(result) <= np.linalg.norm(wave) + 1e-10:
                raise AssertionError("O modo cresceu no teste de estabilidade.")
    if max_error > 1e-10:
        raise AssertionError("A amplificação observada divergiu da referência modal.")
    print(f"estabilidade erro_maximo={max_error:.12e}")


def verificar_media(grid, initial, source, dt_adi, prepared):
    dt_explicit = stable_time_step(grid, 1.0)
    offset = 0.375
    explicit_field = initial + offset
    adi_field = explicit_field.copy()
    explicit_error, adi_error = 0.0, 0.0
    for _ in range(25):
        explicit_field = explicit_step(explicit_field, source, grid, dt_explicit)
        adi_field = heat_step(adi_field, source, grid, dt_adi, prepared)
        explicit_error = max(explicit_error, abs(explicit_field.mean() - offset))
        adi_error = max(adi_error, abs(adi_field.mean() - offset))
    if max(explicit_error, adi_error) > 1e-12:
        raise AssertionError("A média do campo variou acima do limite.")
    print(f"media desvio_explicito={explicit_error:.12e} desvio_adi={adi_error:.12e}")


def main():
    grid, initial, source, mode = create_heat_case(20, 50)
    dt = 2 / 41
    prepared = prepare_adi(grid, dt)
    print("Sistemas direcionais")
    validar_sistemas_direcionais(prepared)
    print("\nAplicação do ADI")
    validar_aplicacao_adi()
    print("\nUm passo do calor implícito")
    validar_passo_calor_implicito(grid, source, mode, dt, prepared)
    print("\nLaço do calor implícito")
    validar_laco_calor_implicito(grid, initial, source, mode, dt)
    print("\nFatoração, estabilidade e conservação da média")
    verificar_fatoracao(grid, initial, source, mode)
    verificar_estabilidade(grid, initial)
    verificar_media(grid, initial, source, dt, prepared)


if __name__ == "__main__":
    main()
