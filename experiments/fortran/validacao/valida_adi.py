"""Validação cruzada do ADI e do calor implícito: Python × Fortran (microetapa 10.7).

Critério 2 da 10.1 (sistemas lineares): ||F-P||_inf/||P||_inf <= 64
max(eps, s_ulp), com s_ulp a variação relativa da solução Python quando o
lado direito é deslocado de 1 ulp, e resíduo do operador fatorado
||A_x A_y F - rhs||_inf/||rhs||_inf <= 1e-12. Nos passos de calor (Exercício
12.3) e em solve_heat, o mesmo critério é aplicado ao campo final; a parada
(número de passos e motivo) deve ser igual.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_adi
"""

import json
from pathlib import Path

import numpy as np

from experiments.calor.caso_periodico import create_heat_case
from experiments.calor.valida_calor_implicit import caso_fatorado
from experiments.fortran.comum import ponte
from src.python.adi import prepare_adi, solve_adi
from src.python.grid import create_grid
from src.python.heat_implicit import heat_step, solve_heat

SAIDA = Path(__file__).parents[1] / "resultados" / "adi"
SEMENTE = 20261209


def aplicar_fatorado(delta, grid, dt, kappa):
    """A_x A_y delta, com A = I - beta * (segunda diferença periódica) e
    beta = kappa dt / (2 h^2) (Crank–Nicolson), como em adi._prepare_direction."""
    def fator(campo, h, eixo):
        beta = (kappa / h) * (dt / h) / 2
        vizinhos = np.roll(campo, 1, axis=eixo) + np.roll(campo, -1, axis=eixo)
        return (1 + 2 * beta) * campo - beta * vizinhos
    return fator(fator(delta, grid["dy"], 1), grid["dx"], 0)


def casos_adi():
    rng = np.random.default_rng(SEMENTE)
    grid, dt, matriz, esperado = caso_fatorado()
    rhs = (matriz @ esperado.ravel(order="F")).reshape(esperado.shape, order="F")
    casos = [("caso_fatorado 4x3", (2.0, 3.0, 4, 3), dt, 1.0, rhs)]
    casos.append(("calor 20x50 dt=2/41", (1.0, 2.0, 20, 50), 2 / 41, 1.0,
                  rng.standard_normal((20, 50))))
    casos.append(("KH 64x64 dt=0,0025 kappa=1/Re", (2.0, 1.0, 64, 64), 0.0025, 1.0 / 1000.0,
                  rng.standard_normal((64, 64)) * 1e-2))
    casos.append(("dipolo 64x64 dt=0,0051345 kappa=1/Pe", (1.0, 1.0, 64, 64),
                  0.005134499999999999, 1.0 / 1000.0, rng.standard_normal((64, 64))))
    casos.append(("produto extremo 4x3", (4e200, 3e200, 4, 3), 1e200, 1e200,
                  np.arange(12, dtype=float).reshape(4, 3)))
    casos.append(("kappa nulo 17x23", (0.7, 1.3, 17, 23), 0.1, 0.0, rng.standard_normal((17, 23))))
    return casos


def validar_solve_adi(nome, malha, dt, kappa, rhs, perfil):
    lx, ly, nx, ny = malha
    grid = create_grid(*malha)
    prepared = prepare_adi(grid, dt, kappa=kappa)
    python = solve_adi(rhs, prepared)
    s_ulp = (np.max(np.abs(solve_adi(np.nextafter(rhs, np.inf), prepared) - python))
             / np.max(np.abs(python)))
    limite = 64 * max(ponte.EPS, s_ulp)
    stat, saidas = ponte.executar("run_component", perfil,
                                  dict(nome="solve_adi", lx=lx, ly=ly, nx=nx, ny=ny, dt=dt,
                                       kappa=kappa), entradas=(rhs,), formas=[(nx, ny)])
    if stat != 0:
        return dict(perfil=perfil, caso=nome, stat=stat, aprovado=False)
    m = ponte.diferenca(saidas[0], python)
    residuo = (np.max(np.abs(aplicar_fatorado(saidas[0], grid, dt, kappa) - rhs))
               / np.max(np.abs(rhs)))
    return dict(perfil=perfil, caso=nome, stat=stat, **m, s_ulp=float(s_ulp), limite=limite,
                residuo=float(residuo), aprovado=m["rel"] <= limite and residuo <= 1e-12)


def validar_passos(perfil):
    grid, inicial, fonte, modo = create_heat_case(20, 50)
    dt = 2 / 41
    prepared = prepare_adi(grid, dt)
    linhas = []
    for nome, u0, passos in (("passo de zero", inicial, 1), ("passo de 0,25 modo", 0.25 * modo, 1),
                             ("5 passos", inicial, 5), ("50 passos", inicial, 50)):
        u = u0
        for _ in range(passos):
            u = heat_step(u, fonte, grid, dt, prepared)
        stat, saidas = ponte.executar(
            "run_component", perfil,
            dict(nome="heat_implicit", lx=1.0, ly=2.0, nx=20, ny=50, dt=dt, kappa=1.0,
                 n_steps=passos), entradas=(u0, fonte), formas=[(20, 50)])
        if stat != 0:
            linhas.append(dict(perfil=perfil, caso=nome, stat=stat, aprovado=False))
            continue
        m = ponte.diferenca(saidas[0], u)
        linhas.append(dict(perfil=perfil, caso=nome, stat=stat, **m,
                           aprovado=m["rel"] <= 64 * ponte.EPS * passos))
    return linhas


def validar_solve_heat(perfil):
    grid, inicial, fonte, _ = create_heat_case(20, 50)
    linhas = []
    for nome, dt, tol, max_iter, kappa, residual_tol in (
            ("tolerancia", 2 / 41, 1e-6, 1000, 1.0, None),
            ("limite", 2 / 41, 1e-6, 1, 1.0, None),
            ("residuo requerido", 1e-9, 1e-6, 2, 1.0, 1e-5),
            ("kappa 0,25", 2 / 41, 1e-8, 200, 0.25, 1e-7)):
        python = solve_heat(inicial, fonte, grid, dt, tol, max_iter, kappa=kappa,
                            residual_tol=residual_tol)
        stat, saidas = ponte.executar(
            "run_component", perfil,
            dict(nome="solve_heat", lx=1.0, ly=2.0, nx=20, ny=50, dt=dt, tol=tol,
                 max_iter=max_iter, kappa=kappa, residual_tol=residual_tol or 0.0),
            entradas=(inicial, fonte), formas=[(4,), (20, 50), (max_iter,)])
        if stat != 0:
            linhas.append(dict(perfil=perfil, caso=f"solve_heat {nome}", stat=stat, aprovado=False))
            continue
        escalares, u, historico = saidas
        iteracoes = int(escalares[0])
        parada = "tolerance" if escalares[3] == 1.0 else "max_iter"
        m = ponte.diferenca(u, python["u"])
        hist = ponte.diferenca(historico[:iteracoes], python["epsilon_history"]) \
            if iteracoes == python["iterations"] else dict(rel=np.inf, bits_iguais=False)
        limite = 64 * ponte.EPS * python["iterations"]
        linhas.append(dict(perfil=perfil, caso=f"solve_heat {nome}", stat=stat, **m,
                           iteracoes=iteracoes, iteracoes_python=python["iterations"],
                           parada=parada, parada_python=python["stop_reason"],
                           historico_rel=hist["rel"], historico_bits=hist["bits_iguais"],
                           aprovado=(iteracoes == python["iterations"]
                                     and parada == python["stop_reason"]
                                     and m["rel"] <= limite and hist["rel"] <= limite)))
    return linhas


def validar_invalidos(perfil):
    """dt que estoura 1 + 3 beta (stat 6) e kappa negativo (stat 4): ValueError no Python."""
    grid = create_grid(2.0, 3.0, 4, 3)
    linhas = []
    for nome, dt, kappa, esperado in (("dt 3,5e307", 3.5e307, 1.0, 6), ("kappa -0,5", 0.5, -0.5, 4),
                                      ("dt max float", float(np.finfo(np.float64).max), 1.0, 6)):
        try:
            prepare_adi(grid, dt, kappa=kappa)
            python_falha = False
        except ValueError:
            python_falha = True
        stat, _ = ponte.executar("run_component", perfil,
                                 dict(nome="solve_adi", lx=2.0, ly=3.0, nx=4, ny=3, dt=dt,
                                      kappa=kappa), entradas=(np.zeros((4, 3)),))
        linhas.append(dict(perfil=perfil, caso=f"invalido {nome}", stat=stat,
                           aprovado=python_falha and stat == esperado))
    return linhas


def executar(perfis=ponte.PERFIS):
    linhas = []
    for perfil in perfis:
        linhas += [validar_solve_adi(*caso, perfil) for caso in casos_adi()]
        linhas += validar_passos(perfil)
        linhas += validar_solve_heat(perfil)
        linhas += validar_invalidos(perfil)
    return linhas


def main():
    linhas = executar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(criterio="||F-P||/||P|| <= 64 max(eps, s_ulp); residuo <= 1e-12",
                  aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas),
                  bits_iguais=sum(bool(l.get("bits_iguais")) for l in linhas), linhas=linhas)
    (SAIDA / "validacao_adi.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    for l in linhas:
        print(f"{l['perfil']:8s} {l['caso']:38s} rel={l.get('rel', float('nan')):.2e} "
              f"bits={l.get('bits_iguais')} hist_bits={l.get('historico_bits', '-')} "
              f"{'aprovado' if l['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}")
    return resumo


if __name__ == "__main__":
    main()
