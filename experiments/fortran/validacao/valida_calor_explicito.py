"""Validação cruzada do calor explícito: Python × Fortran (microetapa 10.6).

Caso do Exercício 12.2 (experiments/calor/valida_calor_explicit.py): malha
20x50 em [0,1)x[0,2), u0 = 0, fonte 5 pi^2 sin(2 pi x) cos(pi y), dt no limite
estável (cfl = 1). A entrada binária é a mesma nos dois códigos. Critério 1
da 10.1: ||F-P||_inf <= 64 eps max|P| após 1, 10, 100 passos e no equilíbrio
(número de passos do Python); a igualdade bit a bit também é registrada.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_calor_explicito
"""

import json
from pathlib import Path

import numpy as np

from experiments.calor.caso_periodico import create_heat_case
from experiments.calor.valida_calor_explicit import run_simulation
from experiments.fortran.comum import ponte
from src.python.grid import create_grid
from src.python.heat_explicit import heat_step, stable_time_step

SAIDA = Path(__file__).parents[1] / "resultados" / "calor_explicito"
LIMITE = 64 * ponte.EPS


def validar_passos_temporais(perfil):
    """stable_time_step bit a bit em malhas e cfl variados."""
    linhas = []
    for lx, ly, nx, ny in ((1.0, 2.0, 20, 50), (4e155, 2.0, 4, 4), (2.0, 1.0, 64, 64),
                           (0.7, 1.3, 17, 23)):
        for cfl in (1.0, 0.5, 0.123):
            esperado = stable_time_step(create_grid(lx, ly, nx, ny), cfl)
            stat, saidas = ponte.executar(
                "run_component", perfil,
                dict(nome="stable_time_step", lx=lx, ly=ly, nx=nx, ny=ny, cfl=cfl),
                formas=[(1,)])
            linhas.append(dict(perfil=perfil, caso=f"dt {nx}x{ny} cfl={cfl}", stat=stat,
                               bits_iguais=stat == 0 and ponte.bits_iguais(saidas[0], [esperado]),
                               aprovado=stat == 0 and ponte.bits_iguais(saidas[0], [esperado])))
    return linhas


def trajetoria_python(u0, fonte, grid, dt, passos):
    u = u0
    for _ in range(passos):
        u = heat_step(u, fonte, grid, dt)
    return u


def validar_trajetoria(perfil, iteracoes):
    grid, u0, fonte, _ = create_heat_case(20, 50)
    dt = stable_time_step(grid, 1.0)
    linhas = []
    for passos in (1, 10, 100, iteracoes):
        esperado = trajetoria_python(u0, fonte, grid, dt, passos)
        stat, saidas = ponte.executar(
            "run_component", perfil,
            dict(nome="heat_explicit", lx=1.0, ly=2.0, nx=20, ny=50, dt=dt, n_steps=passos),
            entradas=(u0, fonte), formas=[(20, 50)])
        if stat != 0:
            linhas.append(dict(perfil=perfil, caso=f"{passos} passos", stat=stat, aprovado=False))
            continue
        m = ponte.diferenca(saidas[0], esperado)
        linhas.append(dict(perfil=perfil, caso=f"{passos} passos", stat=stat, **m,
                           aprovado=m["rel"] <= LIMITE))
    # Passo acima do limite estável: ValueError no Python, HEAT_ERR_PARAMETER (3) no Fortran.
    stat, _ = ponte.executar(
        "run_component", perfil,
        dict(nome="heat_explicit", lx=1.0, ly=2.0, nx=20, ny=50, dt=dt * 1.0001, n_steps=1),
        entradas=(u0, fonte))
    try:
        heat_step(u0, fonte, grid, dt * 1.0001)
        python_falha = False
    except ValueError:
        python_falha = True
    linhas.append(dict(perfil=perfil, caso="dt acima do limite", stat=stat,
                       aprovado=python_falha and stat == 3))
    return linhas


def executar(perfis=ponte.PERFIS):
    iteracoes = run_simulation()["iterations"]
    linhas = []
    for perfil in perfis:
        linhas += validar_passos_temporais(perfil)
        linhas += validar_trajetoria(perfil, iteracoes)
    return linhas, iteracoes


def main():
    linhas, iteracoes = executar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(criterio="||F-P||_inf <= 64 eps max|P|", limite=LIMITE,
                  iteracoes_equilibrio_python=iteracoes,
                  aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas),
                  bits_iguais=sum(bool(l.get("bits_iguais")) for l in linhas), linhas=linhas)
    (SAIDA / "validacao_calor_explicito.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for linha in linhas:
        print(f"{linha['perfil']:8s} {linha['caso']:28s} bits={linha.get('bits_iguais')} "
              f"{'aprovado' if linha['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}; iterações {iteracoes}")
    return resumo


if __name__ == "__main__":
    main()
