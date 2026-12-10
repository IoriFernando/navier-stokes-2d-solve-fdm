"""Validação cruzada da malha e dos índices periódicos: Python × Fortran (microetapa 10.4).

Critério: coordenadas, espaçamentos e tabelas de vizinhos bit a bit iguais a
src/python/grid.py, pois as fórmulas são as mesmas operações IEEE (10.1,
seção 4.1). Entradas inválidas devem falhar nos dois lados.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_grid
"""

import json
import math
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from src.python.grid import create_grid, periodic_index

SAIDA = Path(__file__).parents[1] / "resultados" / "grid"
STAT = dict(ok=0, dimensao=1, dominio=2, espacamento=3)


def casos_malha():
    """Malhas do projeto (casos 1–4, Taylor–Green) e malhas irregulares."""
    validos = [(2.0, 3.0, 4, 3), (2.0, 1.0, 64, 64), (1.0, 1.0, 64, 64),
               (0.7, 1.3, 17, 23), (1e-6, 3e5, 5, 7)]
    validos += [(2 * math.pi, 2 * math.pi, n, n) for n in (16, 32, 64, 128, 256)]
    invalidos = [(1.0, 1.0, 2, 3, "dimensao"), (1.0, 1.0, 3, 2, "dimensao"),
                 (0.0, 1.0, 4, 3, "dominio"), (-1.0, 1.0, 4, 3, "dominio"),
                 (1.0, math.inf, 4, 3, "dominio"), (math.nan, 1.0, 4, 3, "dominio"),
                 (float(np.finfo(np.float64).smallest_subnormal), 1.0, 4, 3, "espacamento")]
    return validos, invalidos


def validar_malha(lx, ly, nx, ny, perfil):
    """Compara todas as saídas de create_grid; retorna a linha do relatório."""
    grid = create_grid(lx, ly, nx, ny)
    stat, saidas = ponte.executar(
        "run_component", perfil, dict(nome="grid", lx=lx, ly=ly, nx=nx, ny=ny),
        formas=[(4,), (nx,), (ny,), (nx,), (ny,), (nx,), (nx,), (ny,), (ny,)])
    if stat != STAT["ok"]:
        return dict(perfil=perfil, caso=f"{lx}x{ly} {nx}x{ny}", stat=stat, aprovado=False)
    escalares, xp, yp, xs, ys, ip_x, im_x, ip_y, im_y = saidas
    referencia = np.array([grid["lx"], grid["ly"], grid["dx"], grid["dy"]])
    # Vizinhos Python de base 0 (np.roll) convertidos para a base 1 do Fortran.
    vizinhos = [((np.arange(n) + passo) % n) + 1 for n, passo in
                ((nx, 1), (nx, -1), (ny, 1), (ny, -1))]
    comparacoes = {
        "escalares": ponte.bits_iguais(escalares, referencia),
        "x_primary": ponte.bits_iguais(xp, grid["x_primary"]),
        "y_primary": ponte.bits_iguais(yp, grid["y_primary"]),
        "x_secondary": ponte.bits_iguais(xs, grid["x_secondary"]),
        "y_secondary": ponte.bits_iguais(ys, grid["y_secondary"]),
        "vizinhos": all(np.array_equal(f, p) for f, p in
                        zip((ip_x, im_x, ip_y, im_y), vizinhos)),
    }
    return dict(perfil=perfil, caso=f"{lx!r}x{ly!r} {nx}x{ny}", stat=stat,
                **comparacoes, aprovado=all(comparacoes.values()))


def validar_invalida(lx, ly, nx, ny, esperado, perfil):
    """O Python levanta ValueError e o Fortran devolve o stat correspondente."""
    try:
        create_grid(lx, ly, nx, ny)
        python_falha = False
    except ValueError:
        python_falha = True
    stat, _ = ponte.executar("run_component", perfil,
                             dict(nome="grid", lx=lx, ly=ly, nx=nx, ny=ny))
    return dict(perfil=perfil, caso=f"invalido {lx!r}x{ly!r} {nx}x{ny}", stat=stat,
                aprovado=python_falha and stat == STAT[esperado])


def validar_indices(perfil):
    """periodic_index(k, n) Python = periodic_index(k+1, n) Fortran - 1."""
    falhas = []
    for n in (3, 4, 7, 64):
        for k in (-2 * n - 1, -n, -1, 0, 1, n - 1, n, 2 * n + 3):
            stat, saidas = ponte.executar("run_component", perfil,
                                          dict(nome="periodic_index", indice=k + 1, periodo=n),
                                          formas=[(1,)])
            if stat != STAT["ok"] or int(saidas[0][0]) - 1 != periodic_index(k, n):
                falhas.append((k, n, stat))
    stat, _ = ponte.executar("run_component", perfil,
                             dict(nome="periodic_index", indice=1, periodo=2))
    return dict(perfil=perfil, caso="periodic_index (32 casos + periodo 2)", stat=stat,
                aprovado=not falhas and stat == STAT["dimensao"])


def main(perfis=ponte.PERFIS):
    validos, invalidos = casos_malha()
    linhas = []
    for perfil in perfis:
        linhas += [validar_malha(*caso, perfil) for caso in validos]
        linhas += [validar_invalida(*caso, perfil) for caso in invalidos]
        linhas.append(validar_indices(perfil))
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas), linhas=linhas)
    (SAIDA / "validacao_grid.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for linha in linhas:
        print(f"{linha['perfil']:8s} {linha['caso']:40s} "
              f"{'aprovado' if linha['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}")
    return resumo


if __name__ == "__main__":
    main()
