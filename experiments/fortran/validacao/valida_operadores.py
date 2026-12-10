"""Validação cruzada dos operadores de diferenças finitas: Python × Fortran (microetapa 10.5).

Critério 1 da 10.1 (seção 6): com a mesma entrada binária, ||F-P||_inf <=
64 eps S, em que S é a escala natural do resultado (max|f|/h nas derivadas,
max|f|/h^2 no Laplaciano). Também se registra a igualdade bit a bit, esperada
porque as fórmulas repetem as operações IEEE do Python na mesma ordem.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_operadores
"""

import json
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from src.python import operators as op
from src.python.grid import create_grid

SAIDA = Path(__file__).parents[1] / "resultados" / "operadores"
LIMITE = 64 * ponte.EPS
SEMENTE = 20261209


def malhas():
    """Malhas retangulares, do projeto, irregulares e com dx**2 fora da faixa."""
    return [(2.0, 3.0, 4, 3), (2.0, 1.0, 64, 64), (1.0, 1.0, 64, 64),
            (0.7, 1.3, 17, 23), (4e155, 4e155, 4, 4)]


def campos(grid):
    """Dois campos trigonométricos e um aleatório determinístico, por malha."""
    rng = np.random.default_rng(SEMENTE + grid["nx"] * 1000 + grid["ny"])
    x, y = grid["x_primary"][:, None], grid["y_secondary"][None, :]
    kx, ky = 2 * np.pi / grid["lx"], 2 * np.pi / grid["ly"]
    return {
        "trig": (np.sin(kx * x) * np.cos(2 * ky * y), 1.25 + np.cos(kx * x) * np.sin(ky * y)),
        "aleatorio": (rng.standard_normal((grid["nx"], grid["ny"])),
                      rng.standard_normal((grid["nx"], grid["ny"])) * 1e3),
    }


def referencias(f, g, grid):
    """Resultado Python e escala S de cada operador."""
    dx, dy = grid["dx"], grid["dy"]
    af, ag = float(np.max(np.abs(f))), float(np.max(np.abs(g)))
    return {
        "derivative_x": ((f,), [op.derivative_x(f, grid)], af / dx),
        "derivative_y": ((f,), [op.derivative_y(f, grid)], af / dy),
        "laplacian": ((f,), [op.laplacian(f, grid)], af / dx / dx + af / dy / dy),
        "pressure_gradient": ((f,), list(op.pressure_gradient(f, grid)), af / min(dx, dy)),
        "divergence": ((f, g), [op.divergence(f, g, grid)], af / dx + ag / dy),
        "vorticity": ((f, g), [op.vorticity(f, g, grid)], ag / dx + af / dy),
    }


def validar_malha(lx, ly, nx, ny, perfil):
    grid = create_grid(lx, ly, nx, ny)
    linhas = []
    for nome_campo, (f, g) in campos(grid).items():
        for nome, (entradas, esperado, escala) in referencias(f, g, grid).items():
            stat, saidas = ponte.executar(
                "run_component", perfil, dict(nome=nome, lx=lx, ly=ly, nx=nx, ny=ny),
                entradas=entradas, formas=[(nx, ny)] * len(esperado))
            if stat != 0:
                linhas.append(dict(perfil=perfil, malha=f"{nx}x{ny}", campo=nome_campo,
                                   operador=nome, stat=stat, aprovado=False))
                continue
            metricas = [ponte.diferenca(s, e, escala) for s, e in zip(saidas, esperado)]
            rel = max(m["rel"] for m in metricas)
            linhas.append(dict(perfil=perfil, malha=f"{lx!r}x{ly!r} {nx}x{ny}",
                               campo=nome_campo, operador=nome, stat=stat,
                               abs_max=max(m["abs_max"] for m in metricas),
                               l2=max(m["l2"] for m in metricas), rel_escala=rel,
                               ulp_max=max(m["ulp_max"] for m in metricas),
                               bits_iguais=all(m["bits_iguais"] for m in metricas),
                               aprovado=rel <= LIMITE))
    return linhas


def validar_invalidos(perfil):
    """Campo com NaN: ValueError no Python e OPERATORS_ERR_NONFINITE (2) no Fortran."""
    grid = create_grid(2.0, 3.0, 4, 3)
    campo = np.ones((4, 3))
    campo[1, 1] = np.nan
    linhas = []
    for nome, entradas in (("laplacian", (campo,)), ("divergence", (campo, campo))):
        try:
            getattr(op, nome)(*entradas, grid)
            python_falha = False
        except ValueError:
            python_falha = True
        stat, _ = ponte.executar("run_component", perfil,
                                 dict(nome=nome, lx=2.0, ly=3.0, nx=4, ny=3), entradas=entradas)
        linhas.append(dict(perfil=perfil, malha="4x3", campo="NaN", operador=nome, stat=stat,
                           aprovado=python_falha and stat == 2))
    return linhas


def executar(perfis=ponte.PERFIS):
    linhas = []
    for perfil in perfis:
        for malha in malhas():
            linhas += validar_malha(*malha, perfil)
        linhas += validar_invalidos(perfil)
    return linhas


def main():
    linhas = executar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    validas = [l for l in linhas if "rel_escala" in l]
    resumo = dict(criterio="||F-P||_inf <= 64 eps S", limite=LIMITE,
                  aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas),
                  bits_iguais=sum(l["bits_iguais"] for l in validas), comparacoes=len(validas),
                  maior_rel_escala=max(l["rel_escala"] for l in validas), linhas=linhas)
    (SAIDA / "validacao_operadores.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for linha in linhas:
        if not linha["aprovado"]:
            print("REPROVADO", linha)
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}; bit a bit "
          f"{resumo['bits_iguais']}/{resumo['comparacoes']}; maior rel {resumo['maior_rel_escala']:.3e}")
    return resumo


if __name__ == "__main__":
    main()
