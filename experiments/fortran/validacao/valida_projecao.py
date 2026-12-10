"""Validação cruzada da projeção: Python × Fortran (microetapa 10.9).

Entradas: os 13 casos da microetapa 7.5 (experiments/projection/validation.py,
malhas M01–M07), gerados em Python e lidos pelo Fortran do mesmo binário.
Critério 3 da 10.1 (um passo), na forma do critério 2: para cada saída
(u, v, p, phi), ||F-P||_inf <= 64 max(eps, s_ulp) S, em que S é a escala do
campo e s_ulp a variação relativa da saída Python quando u*, v* e p são
deslocados de 1 ulp. As escalas são U = max(|u*|, |v*|, |u|, |v|) para u e v,
max(|phi|, dt U h) para phi (dt G_h phi tem a ordem de u) e a maior entre
|p|, |p_new| e a de phi para a pressão. O RHS (_projection_rhs) deve ser idêntico bit a
bit (divergência e média pairwise são as mesmas operações).
A divergência após a projeção Fortran não pode exceder a do Python em mais
de 64 eps vezes a escala max|u|/dx + max|v|/dy (velocidades de entrada ou
de saída, a maior).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_projecao
"""

import json
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.projection.validation import CASOS, MALHAS, campos
from src.python.grid import create_grid
from src.python.operators import divergence
from src.python.poisson_fft import prepare_poisson_fft
from src.python.projection import _projection_rhs, project_velocity

SAIDA = Path(__file__).parents[1] / "resultados" / "projecao"
NOMES = ("u", "v", "p", "phi")
SEMENTE = 20261209


def _escalas(saidas, entradas, grid, dt):
    """Escalas naturais: U = max(|u*|, |v*|) para u e v; dt U h para phi; p e phi para p.

    Um campo de saída quase nulo (por exemplo, u após remover um gradiente
    puro) é medido pela escala da velocidade de entrada, da qual herda o
    arredondamento.
    """
    u_star, v_star, p = entradas
    u, v, p_new, phi = (float(np.max(np.abs(c))) for c in saidas)
    velocidade = max(float(np.max(np.abs(u_star))), float(np.max(np.abs(v_star))), u, v)
    escala_phi = max(phi, dt * velocidade * max(grid["dx"], grid["dy"]))
    return [velocidade, velocidade, max(p_new, float(np.max(np.abs(p))), escala_phi), escala_phi]


def casos():
    """Casos da 7.5 e dois campos aleatórios nas malhas dos casos físicos."""
    lista = []
    for teste, malha, dt, re, caso in CASOS:
        grid = create_grid(*MALHAS[malha])
        entradas, _, _ = campos(caso, grid, dt, re)
        lista.append((f"{teste} {malha} {caso}", MALHAS[malha], dt, re,
                      tuple(np.array(c, dtype=np.float64) for c in entradas)))
    rng = np.random.default_rng(SEMENTE)
    for nome, malha, dt in (("KH aleatorio", (2.0, 1.0, 64, 64), 0.0025),
                            ("dipolo aleatorio", (1.0, 1.0, 64, 64), 0.005134499999999999)):
        entradas = tuple(rng.standard_normal((64, 64)) for _ in range(3))
        lista.append((nome, malha, dt, 1000.0, entradas))
    return lista


def validar_caso(nome, malha, dt, re, entradas, perfil):
    grid = create_grid(*malha)
    nx, ny = malha[2], malha[3]
    prepared = prepare_poisson_fft(nx, ny, grid["dx"], grid["dy"])
    python = project_velocity(*entradas, grid, dt, re, prepared)
    deslocadas = tuple(np.nextafter(c, np.inf) for c in entradas)
    perturbada = project_velocity(*deslocadas, grid, dt, re, prepared)
    escalas = _escalas(python, entradas, grid, dt)
    parametros = dict(nome="project_velocity", lx=malha[0], ly=malha[1], nx=nx, ny=ny,
                      dt=dt, re=re)
    stat, saidas = ponte.executar("run_component", perfil, parametros, entradas=entradas,
                                  formas=[(nx, ny)] * 4)
    if stat != 0:
        return dict(perfil=perfil, caso=nome, stat=stat, aprovado=False)
    linha = dict(perfil=perfil, caso=nome, stat=stat, aprovado=True, bits_iguais=True)
    for campo, f, p, q, s in zip(NOMES, saidas, python, perturbada, escalas):
        s_ulp = float(np.max(np.abs(q - p)) / s) if s > 0 else 0.0
        rel = float(np.max(np.abs(f - p)) / s) if s > 0 else float(np.max(np.abs(f - p)))
        limite = 64 * max(ponte.EPS, s_ulp)
        linha.update({f"rel_{campo}": rel, f"limite_{campo}": limite})
        linha["aprovado"] &= rel <= limite
        linha["bits_iguais"] &= ponte.bits_iguais(f, p)
    # RHS da projeção: divergência e média pairwise idênticas ao Python.
    stat_rhs, rhs = ponte.executar("run_component", perfil,
                                   dict(parametros, nome="projection_rhs"),
                                   entradas=entradas[:2], formas=[(nx, ny)])
    linha["rhs_bits_iguais"] = stat_rhs == 0 and ponte.bits_iguais(
        rhs[0], _projection_rhs(*entradas[:2], grid, dt))
    escala_div = (max(np.max(np.abs(python[0])), np.max(np.abs(entradas[0]))) / grid["dx"]
                  + max(np.max(np.abs(python[1])), np.max(np.abs(entradas[1]))) / grid["dy"])
    div_f = float(np.max(np.abs(divergence(saidas[0], saidas[1], grid))))
    div_p = float(np.max(np.abs(divergence(python[0], python[1], grid))))
    linha.update(div_fortran=div_f, div_python=div_p)
    linha["aprovado"] &= linha["rhs_bits_iguais"] and div_f <= div_p + 64 * ponte.EPS * escala_div
    return linha


def validar_invalidos(perfil):
    grid = create_grid(1.0, 1.0, 16, 16)
    zero = np.zeros((16, 16))
    linhas = []
    for nome, dt, re, esperado in (("dt negativo", -0.01, 100.0, 3), ("Re nulo", 0.01, 0.0, 3)):
        try:
            project_velocity(zero, zero, zero, grid, dt, re, prepare_poisson_fft(16, 16, 1 / 16, 1 / 16))
            python_falha = False
        except ValueError:
            python_falha = True
        stat, _ = ponte.executar("run_component", perfil,
                                 dict(nome="project_velocity", lx=1.0, ly=1.0, nx=16, ny=16,
                                      dt=dt, re=re), entradas=(zero, zero, zero))
        linhas.append(dict(perfil=perfil, caso=f"invalido {nome}", stat=stat,
                           aprovado=python_falha and stat == esperado))
    return linhas


def executar(perfis=ponte.PERFIS):
    linhas = []
    lista = casos()
    for perfil in perfis:
        linhas += [validar_caso(*caso, perfil) for caso in lista]
        linhas += validar_invalidos(perfil)
    return linhas


def main():
    linhas = executar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas),
                  bits_iguais=sum(bool(l.get("bits_iguais")) for l in linhas),
                  rhs_bits_iguais=sum(bool(l.get("rhs_bits_iguais")) for l in linhas),
                  linhas=linhas)
    (SAIDA / "validacao_projecao.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    for l in linhas:
        rel = max((l.get(f"rel_{c}", 0.0) for c in NOMES), default=0.0)
        print(f"{l['perfil']:8s} {l['caso']:36s} rel_max={rel:.2e} bits={l.get('bits_iguais')} "
              f"rhs_bits={l.get('rhs_bits_iguais')} {'aprovado' if l['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}")
    return resumo


if __name__ == "__main__":
    main()
