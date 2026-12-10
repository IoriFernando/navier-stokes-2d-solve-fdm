"""Validação cruzada de convecção, AB2 e preditor: Python × Fortran (microetapa 10.10).

Critério 1 da 10.1 para Hu, Hv e AB2 (fórmulas explícitas):
||F-P||_inf <= 64 eps S, com S = (max|u| + max|v|)^2 (1/dx + 1/dy) na convecção
e S = max|P| no AB2. Critério 2 para o preditor (contém o ADI):
||F-P||_inf <= 64 max(eps, s_ulp) U, com U = max(|u|, |v|, |u*|, |v*|) e s_ulp
a variação relativa de (u*, v*) quando u, v e p são deslocados de 1 ulp.
A igualdade bit a bit é registrada: o preditor não usa FFT nem funções
transcendentes, e todas as operações repetem as do Python.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_preditor
"""

import json
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.operadores import valida_preditor as vp
from src.python.convection import convective_terms
from src.python.grid import create_grid
from src.python.predictor import predictor
from src.python.time_integration import adams_bashforth

SAIDA = Path(__file__).parents[1] / "resultados" / "preditor"
SEMENTE = 20261209


def casos_campos():
    """(nome, malha, u, v, p, histórico ou None, dt, Re)."""
    rng = np.random.default_rng(SEMENTE)
    grid, (u, v, p), historico = vp.caso_adi()
    lista = [("caso_adi 8x6 com historico", (2.3, 1.7, 8, 6), u, v, p, historico, 0.05, vp.RE),
             ("caso_adi 8x6 sem historico", (2.3, 1.7, 8, 6), u, v, p, None, 0.05, vp.RE)]
    for nome, malha, dt in (("KH 64x64", (2.0, 1.0, 64, 64), 0.0025),
                            ("dipolo 64x64", (1.0, 1.0, 64, 64), 0.005134499999999999),
                            ("irregular 17x23", (0.7, 1.3, 17, 23), 0.01)):
        g = create_grid(*malha)
        x, y = g["x_primary"][:, None], g["y_secondary"][None, :]
        u = 1.0 + 0.3 * np.sin(2 * np.pi * x / g["lx"]) * np.cos(2 * np.pi * y / g["ly"])
        v = 0.2 * rng.standard_normal((malha[2], malha[3]))
        p = 0.1 * rng.standard_normal((malha[2], malha[3]))
        hist = (rng.standard_normal((malha[2], malha[3])), rng.standard_normal((malha[2], malha[3])))
        lista.append((nome, malha, u, v, p, hist, dt, 1000.0))
    return lista


def _parametros(nome, malha, **extra):
    return dict(nome=nome, lx=malha[0], ly=malha[1], nx=malha[2], ny=malha[3], **extra)


def validar_conveccao(nome, malha, u, v, perfil):
    grid = create_grid(*malha)
    python = convective_terms(u, v, grid)
    escala = (np.max(np.abs(u)) + np.max(np.abs(v)))**2 * (1 / grid["dx"] + 1 / grid["dy"])
    stat, saidas = ponte.executar("run_component", perfil, _parametros("convective_terms", malha),
                                  entradas=(u, v), formas=[u.shape] * 2)
    metricas = [ponte.diferenca(f, p, escala) for f, p in zip(saidas, python)] if stat == 0 else []
    rel = max((m["rel"] for m in metricas), default=np.inf)
    return dict(perfil=perfil, caso=f"conveccao {nome}", stat=stat, rel=rel,
                bits_iguais=bool(metricas) and all(m["bits_iguais"] for m in metricas),
                aprovado=stat == 0 and rel <= 64 * ponte.EPS)


def validar_ab2(perfil):
    rng = np.random.default_rng(SEMENTE + 1)
    atual, anterior = rng.standard_normal((17, 23)), rng.standard_normal((17, 23)) * 1e3
    linhas = []
    for nome, entradas, python in (("AB2 sem historico", (atual,), adams_bashforth(atual)),
                                   ("AB2 com historico", (atual, anterior),
                                    adams_bashforth(atual, anterior))):
        stat, saidas = ponte.executar(
            "run_component", perfil,
            _parametros("adams_bashforth", (1.0, 1.0, 17, 23), historico=len(entradas) - 1),
            entradas=entradas, formas=[(17, 23)])
        m = ponte.diferenca(saidas[0], python) if stat == 0 else dict(rel=np.inf, bits_iguais=False)
        linhas.append(dict(perfil=perfil, caso=nome, stat=stat, rel=m["rel"],
                           bits_iguais=m["bits_iguais"], aprovado=stat == 0 and m["rel"] <= 64 * ponte.EPS))
    return linhas


def validar_preditor(nome, malha, u, v, p, historico, dt, re, perfil):
    grid = create_grid(*malha)
    hu_old, hv_old = historico if historico is not None else (None, None)
    python = predictor(u, v, p, hu_old, hv_old, grid, dt, re)
    deslocado = predictor(*(np.nextafter(c, np.inf) for c in (u, v, p)), hu_old, hv_old, grid, dt, re)
    escala = max(np.max(np.abs(c)) for c in (u, v, python[0], python[1]))
    s_ulp = max(np.max(np.abs(a - b)) for a, b in zip(deslocado[:2], python[:2])) / escala
    limite = 64 * max(ponte.EPS, s_ulp)
    entradas = (u, v, p) + (tuple(historico) if historico is not None else ())
    stat, saidas = ponte.executar(
        "run_component", perfil,
        _parametros("predictor", malha, dt=dt, re=re, historico=int(historico is not None)),
        entradas=entradas, formas=[u.shape] * 4)
    if stat != 0:
        return dict(perfil=perfil, caso=f"preditor {nome}", stat=stat, aprovado=False)
    rel_estrela = max(np.max(np.abs(f - q)) for f, q in zip(saidas[:2], python[:2])) / escala
    escala_h = (np.max(np.abs(u)) + np.max(np.abs(v)))**2 * (1 / grid["dx"] + 1 / grid["dy"])
    rel_h = max(np.max(np.abs(f - q)) for f, q in zip(saidas[2:], python[2:])) / escala_h
    return dict(perfil=perfil, caso=f"preditor {nome}", stat=stat, rel=float(rel_estrela),
                rel_h=float(rel_h), s_ulp=float(s_ulp), limite=limite,
                bits_iguais=all(ponte.bits_iguais(f, q) for f, q in zip(saidas, python)),
                aprovado=rel_estrela <= limite and rel_h <= 64 * ponte.EPS)


def validar_invalidos(perfil):
    zero = np.zeros((8, 6))
    try:
        predictor(zero, zero, zero, None, None, create_grid(2.3, 1.7, 8, 6), -0.05, 10.0)
        python_falha = False
    except ValueError:
        python_falha = True
    stat, _ = ponte.executar("run_component", perfil,
                             _parametros("predictor", (2.3, 1.7, 8, 6), dt=-0.05, re=10.0),
                             entradas=(zero, zero, zero))
    return [dict(perfil=perfil, caso="invalido dt negativo", stat=stat,
                 aprovado=python_falha and stat == 2)]


def executar(perfis=ponte.PERFIS):
    linhas = []
    lista = casos_campos()
    for perfil in perfis:
        vistos = set()
        for nome, malha, u, v, p, historico, dt, re in lista:
            if malha not in vistos:
                linhas.append(validar_conveccao(nome, malha, u, v, perfil))
                vistos.add(malha)
            linhas.append(validar_preditor(nome, malha, u, v, p, historico, dt, re, perfil))
        linhas += validar_ab2(perfil)
        linhas += validar_invalidos(perfil)
    return linhas


def main():
    linhas = executar()
    for linha in linhas:
        linha["aprovado"] = bool(linha["aprovado"])
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas),
                  bits_iguais=sum(bool(l.get("bits_iguais")) for l in linhas), linhas=linhas)
    (SAIDA / "validacao_preditor.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    for l in linhas:
        print(f"{l['perfil']:8s} {l['caso']:42s} rel={l.get('rel', float('nan')):.2e} "
              f"bits={l.get('bits_iguais')} {'aprovado' if l['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}; bit a bit {resumo['bits_iguais']}")
    return resumo


if __name__ == "__main__":
    main()
