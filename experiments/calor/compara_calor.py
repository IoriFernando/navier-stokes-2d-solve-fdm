"""Compara desempenho até o equilíbrio e nas varreduras preparadas do ADI."""

from functools import partial
from statistics import median
from time import perf_counter

import numpy as np

from experiments.calor.caso_periodico import autovalores, create_heat_case, error_norms
from src.python.adi import prepare_adi, solve_adi
from src.python.grid import create_grid
from src.python.heat_explicit import heat_step as explicit_step
from src.python.heat_explicit import stable_time_step
from src.python.heat_implicit import heat_step as implicit_step
from src.python.operators import laplacian
from src.python.thomas import Thomas

REPETICOES = 7


def imprimir_tempos(tempos):
    if len(tempos) != REPETICOES or not all(np.isfinite(t) and t > 0 for t in tempos):
        raise AssertionError("As medições de tempo devem ser positivas e finitas.")
    mediana = median(tempos)
    print(f"tempo_s_mediana={mediana:.9f} minimo={min(tempos):.9f} maximo={max(tempos):.9f}")
    print("amostras_s", *(f"{tempo:.9f}" for tempo in tempos))
    return mediana


def avancar_ate_residuo(avancar, u, source, grid, alvo, limite):
    """Retorna o primeiro campo que atinge o alvo e o número de avanços."""
    for passos in range(limite + 1):
        residuo = np.max(np.abs(source + laplacian(u, grid)))
        if not np.isfinite(residuo):
            raise FloatingPointError("O resíduo estacionário deve ser finito.")
        if residuo <= alvo:
            return u, passos, residuo
        if passos == limite:
            break
        u = avancar(u)
    raise RuntimeError(f"Alvo de resíduo {alvo:g} excedido após {limite} passos.")


def validar_comparacao():
    grid, initial, source, mode = create_heat_case(20, 50)
    dt_explicito = stable_time_step(grid, 1.0)
    dt_adi = 2 / 41
    alvo, limite = 1e-5, 1000

    def preparar_explicito():
        return partial(explicit_step, source=source, grid=grid, dt=dt_explicito)

    def preparar_adi():
        prepared = prepare_adi(grid, dt_adi)
        return partial(implicit_step, source=source, grid=grid, dt=dt_adi, prepared=prepared)

    metodos = (
        ("Euler_explicito", dt_explicito, 637, preparar_explicito),
        ("ADI", dt_adi, 4, preparar_adi),
    )
    amostras = {nome: [] for nome, _, _, _ in metodos}
    campos_finais = {}
    for repeticao in range(REPETICOES + 1):
        ordem = reversed(metodos) if repeticao % 2 else metodos
        for nome, _, passos_previstos, preparar in ordem:
            inicio = perf_counter()
            avancar = preparar()
            campo, passos, residuo = avancar_ate_residuo(avancar, initial, source, grid, alvo, limite)
            tempo = perf_counter() - inicio

            if passos != passos_previstos:
                raise AssertionError(f"{nome} atingiu o alvo em {passos} passos.")
            if repeticao > 0:
                amostras[nome].append(tempo)
                campos_finais[nome] = campo, passos, residuo

    eigenvalue = sum(autovalores(grid))
    discrete_steady = (5 * np.pi**2 / eigenvalue) * mode
    medianas = {}
    print(f"Nx=20 Ny=50 alvo_residuo_Linf={alvo:.0e} repeticoes={REPETICOES}")
    for nome, dt, _, _ in metodos:
        field, passos, residuo = campos_finais[nome]
        discrete_l2, discrete_max = error_norms(field, discrete_steady)
        continuous_l2, continuous_max = error_norms(field, mode)
        if not (discrete_max <= 3e-7 and continuous_l2 <= 0.005 and continuous_max <= 0.01):
            raise AssertionError(f"Os erros de {nome} excederam os limites de validação.")

        print(
            f"{nome} dt={dt:.12e} passos={passos} tempo_simulado={passos * dt:.12e} "
            f"residuo_Linf={residuo:.12e}"
        )
        print(f"erro_discreto_L2={discrete_l2:.12e} erro_discreto_Linf={discrete_max:.12e}")
        print(f"erro_continuo_L2={continuous_l2:.12e} erro_continuo_Linf={continuous_max:.12e}")
        medianas[nome] = imprimir_tempos(amostras[nome])

    print(f"razao_tempo_euler_adi={medianas['Euler_explicito'] / medianas['ADI']:.6f}")


def solve_adi_by_system(rhs, prepared):
    """Executa as duas varreduras com uma chamada de Thomas por sistema."""
    system_x, system_y = prepared
    nx, ny = rhs.shape
    intermediate = np.empty_like(rhs)
    for j in range(ny):
        intermediate[:, j] = Thomas.solve_cyclic_thomas(system_x, rhs[:, j])

    result = np.empty_like(rhs)
    for i in range(nx):
        result[i, :] = Thomas.solve_cyclic_thomas(system_y, intermediate[i, :])
    return result


def comparar_varreduras():
    rng = np.random.default_rng(186)
    methods = (solve_adi_by_system, solve_adi)
    for nx, ny in ((20, 50), (40, 100), (80, 200)):
        grid = create_grid(1.0, 2.0, nx, ny)
        dt = 50 / (1 / grid["dx"]**2 + 1 / grid["dy"]**2)
        prepared = prepare_adi(grid, dt, kappa=0.25)
        rhs = rng.standard_normal((nx, ny))
        # Faz o aquecimento e confere o mesmo sistema antes de medir.
        reference = solve_adi_by_system(rhs, prepared)
        result = solve_adi(rhs, prepared)
        error = np.max(np.abs(result - reference))
        if not np.isfinite(error) or error > 1e-12:
            raise AssertionError("As varreduras por sistema e em lote divergiram.")

        samples = {method: [] for method in methods}
        for repetition in range(REPETICOES):
            order = reversed(methods) if repetition % 2 else methods
            for method in order:
                start = perf_counter()
                method(rhs, prepared)
                samples[method].append(perf_counter() - start)

        individual = median(samples[solve_adi_by_system])
        batch = median(samples[solve_adi])
        print(f"{nx}x{ny} erro_maximo={error:.12e} razao={individual / batch:.6f}")
        print("por_sistema")
        imprimir_tempos(samples[solve_adi_by_system])
        print("em_lote")
        imprimir_tempos(samples[solve_adi])


def main():
    print("Euler explícito e ADI até o mesmo resíduo")
    validar_comparacao()
    print("\nVarreduras do ADI por sistema e em lote")
    comparar_varreduras()


if __name__ == "__main__":
    main()
