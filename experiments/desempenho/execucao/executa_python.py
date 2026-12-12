"""Processo Python medido nos benchmarks (microetapa 13.3).

Uso: python -B -X utf8 -m experiments.desempenho.execucao.executa_python <config.json> <entrada.bin> <saida.bin>

Faz no processo Python o mesmo trabalho que o executável Fortran correspondente
e imprime "tempo_solver_s T" com a mesma fronteira de medição:

- Taylor–Green (Fortran: run_component, ramo solve_navier_stokes): lê u0, v0,
  p0 gravados pelo orquestrador, cronometra `solve_navier_stokes` (preparação,
  laço e diagnósticos por passo) e grava u, v, p, Hu, Hv e os diagnósticos;
- KH e dipolo (Fortran: run_case): constrói a condição inicial
  (`psc.prepare_case`), cronometra preparação e laço de `psc.simulate_case`
  e grava registros e instantes armazenados.

O laço dos casos físicos é o de `psc.simulate_case` sem o rastreamento dos
núcleos e sem os 80 quadros de animação, que o run_case não faz. As saídas têm
o mesmo leiaute binário (float64, ordem Fortran) das saídas Fortran.

Com caso "base", só importa os módulos usados pelos casos físicos e termina:
mede o custo fixo do interpretador e das importações.
"""

import json
import sys
import time

import numpy as np


def _taylor_green(config, entrada, saida):
    from src.python.grid import create_grid
    from src.python.navier_stokes import solve_navier_stokes

    n = config["n"]
    grid = create_grid(config["lx"], config["ly"], n, n)
    campos = np.fromfile(entrada, dtype=np.float64).reshape((n, n, 3), order="F")
    u0, v0, p0 = (np.ascontiguousarray(campos[:, :, k]) for k in range(3))
    inicio = time.perf_counter()
    estado, dados = solve_navier_stokes(u0, v0, p0, grid, config["dt"], config["re"],
                                        config["n_passos"])
    tempo = time.perf_counter() - inicio
    tabela = np.array([[np.nan if valor is None else valor for valor in dado.values()]
                       for dado in dados], dtype=np.float64)
    with open(saida, "wb") as arquivo:
        for nome in ("u", "v", "p", "Hu_anterior", "Hv_anterior"):
            estado[nome].ravel(order="F").tofile(arquivo)
        tabela.tofile(arquivo)  # (passos+1, 13) em ordem C = (13, passos+1) em ordem Fortran
    return tempo


def _caso_fisico(config, saida):
    from experiments.solver.comum import kelvin_helmholtz_common as kh
    from experiments.solver.comum import passive_scalar_common as psc
    from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
    from src.python.operators import vorticity
    from src.python.passive_scalar import (advance_scalar, initial_scalar_state,
                                           prepare_passive_scalar, scalar_diagnostics)

    label, n, dt, pe = config["caso"], config["n"], config["dt"], config["pe"]
    grid, u0, v0, p0, chi0, re, _, _ = psc.prepare_case(label, n, n)
    if re != config["re"] or pe != psc.PE:
        raise AssertionError("Re ou Pe diferente do protocolo.")
    alvos = set(config["passos_armazenados"])
    inicio = time.perf_counter()
    hydro, _ = solve_navier_stokes(u0, v0, p0, grid, dt, re, 0)
    hydro_prepared = prepare_navier_stokes(grid, dt, re)
    scalar_prepared = prepare_passive_scalar(grid, dt, pe)
    scalar = initial_scalar_state(chi0, u0, v0, grid)
    initial_range = (float(np.min(chi0)), float(np.max(chi0)))
    records, snapshots = [], []
    for step in range(config["n_passos"] + 1):
        if step:
            hydro = advance_step(hydro, grid, dt, re, hydro_prepared)
            scalar = advance_scalar(scalar, hydro["u"], hydro["v"], grid, dt, pe, scalar_prepared)
        data = kh.measure(hydro, grid, dt)
        data.update({f"chi_{key}": value for key, value in
                     scalar_diagnostics(scalar["chi"], grid, initial_range).items()})
        data["chi_mass_drift"] = data["chi_mass"] - (records[0]["chi_mass"]
                                                       if records else data["chi_mass"])
        if data["div_max"] >= 1e-10:
            raise AssertionError("Divergência acima do limite.")
        if abs(data["chi_mass_drift"]) >= 1e-10:
            raise AssertionError("Massa do escalar acima do limite.")
        records.append(data)
        if step in alvos:
            omega = vorticity(hydro["u"], hydro["v"], grid)
            snapshots.append((hydro["u"].copy(), hydro["v"].copy(), hydro["p"].copy(), omega,
                              scalar["chi"].copy()))
    tempo = time.perf_counter() - inicio
    tabela = np.array([[linha[c] for c in config["colunas"]] for linha in records], dtype=np.float64)
    campos = np.stack([np.stack(s, axis=-1) for s in snapshots], axis=-1)  # (nx, ny, 5, k)
    with open(saida, "wb") as arquivo:
        tabela.tofile(arquivo)  # (passos+1, 21) em ordem C = registros(21, 0:passos) do Fortran
        campos.ravel(order="F").tofile(arquivo)
    return tempo


def main(argumentos):
    with open(argumentos[0], encoding="utf-8") as arquivo:
        config = json.load(arquivo)
    if config["caso"] == "base":
        from experiments.solver.comum import passive_scalar_common  # noqa: F401
        return
    if config["caso"] == "taylor_green":
        tempo = _taylor_green(config, argumentos[1], argumentos[2])
    else:
        tempo = _caso_fisico(config, argumentos[2])
    print(f"tempo_solver_s {tempo:.16e}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
