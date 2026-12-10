"""Validação cruzada do escalar passivo e dos diagnósticos: Python × Fortran (microetapa 10.12).

Componentes comparados e critérios (seções 6 e 6.1 da 10.1):

- `convective_flux`, `scalar_diagnostics` e `measure` (de kelvin_helmholtz_common):
  ||F-P||_inf <= 64 eps S (critério 1), com a escala natural S de cada saída;
- `advance_scalar` em N passos com as velocidades do solver Python em cada
  passo (as mesmas entradas nos dois códigos): campos chi, H_current e
  H_previous com ||F-P||_inf / max|P| <= 64 N G eps (critério 4), G medido
  perturbando chi0 por eps max|chi0| r (sementes 20261209 e 20261210);
  diagnósticos por passo com o mesmo limite na escala S; deriva de massa
  Fortran < 1e-10 (critério absoluto da etapa 9);
- entradas inválidas: o Python levanta ValueError e o Fortran devolve o stat
  correspondente.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_passive_scalar
"""

import json
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.solver.comum import kelvin_helmholtz_common as kh
from experiments.solver.comum import passive_scalar_common as psc
from src.python.grid import create_grid
from src.python.navier_stokes import advance_step, prepare_navier_stokes, solve_navier_stokes
from src.python.passive_scalar import (advance_scalar, convective_flux, initial_scalar_state,
                                       prepare_passive_scalar, scalar_diagnostics)

SAIDA = Path(__file__).parents[1] / "resultados" / "escalar_passivo"
EPS = ponte.EPS
SEMENTES = (20261209, 20261210)
PE = psc.PE
CHAVES_ESCALAR = ("mass", "mean", "variance", "minimum", "maximum",
                  "below_initial", "above_initial")
CHAVES_MEASURE = ("step", "time", "dt", "cfl", "div_max", "div_l2", "u_max", "v_max",
                  "velocity_max", "kinetic_energy", "enstrophy", "u_mean", "v_mean")


def _malha(grid):
    return dict(lx=grid["lx"], ly=grid["ly"], nx=grid["nx"], ny=grid["ny"])


def _modo(grid):
    """Modo de Fourier de tests/test_passive_scalar.py no instante zero."""
    x, y = grid["p"]
    kx, ky = 2 * np.pi / grid["lx"], 2 * np.pi / grid["ly"]
    return 0.4 + 0.2 * np.sin(kx * x[:, None] + ky * y[None, :])


def campos_estaticos():
    """(nome, grid, chi, u, v) para fluxo, diagnósticos e measure."""
    lista = []
    grid = create_grid(2.0, 1.0, 32, 24)
    rng = np.random.default_rng(23)
    lista.append(("aleatório 32x24", grid, *(rng.standard_normal((32, 24)) for _ in range(3))))
    grid = create_grid(0.7, 1.3, 17, 23)
    rng = np.random.default_rng(29)
    lista.append(("irregular 17x23", grid, *(rng.uniform(-2.0, 3.0, (17, 23)) for _ in range(3))))
    for rotulo in ("caso1", "caso3_01"):
        grid, u, v, _, chi, _, _, _ = psc.prepare_case(rotulo)
        lista.append((f"{rotulo} 64x64 inicial", grid, chi, u, v))
    return lista


def validar_fluxo(nome, grid, chi, u, v, perfil):
    stat, saidas = ponte.executar("run_component", perfil,
                                  dict(nome="convective_flux", **_malha(grid)),
                                  entradas=(chi, u, v), formas=[(grid["nx"], grid["ny"])])
    referencia = convective_flux(chi, u, v, grid)
    escala = (max(np.max(np.abs(u)), np.max(np.abs(v))) * np.max(np.abs(chi))
              * (1 / grid["dx"] + 1 / grid["dy"]))
    linha = dict(perfil=perfil, caso=f"convective_flux {nome}", stat=stat, limite=64 * EPS)
    if stat:
        return dict(linha, aprovado=False)
    m = ponte.diferenca(saidas[0], referencia, escala)
    return dict(linha, rel_max=m["rel"], ulp_max=m["ulp_max"], bits_iguais=m["bits_iguais"],
                aprovado=bool(m["rel"] <= 64 * EPS))


def validar_diagnosticos(nome, grid, chi, perfil):
    linhas = []
    s = float(np.max(np.abs(chi)))
    escalas = np.array([grid["lx"] * grid["ly"] * s, s, s * s, s, s, s, s])
    faixa = (float(np.min(chi)) + 0.1 * s, float(np.max(chi)) - 0.1 * s)
    for rotulo, faixa_usada in (("sem faixa", None), ("com faixa", faixa)):
        parametros = dict(nome="scalar_diagnostics", **_malha(grid), faixa=0)
        if faixa_usada is not None:
            parametros.update(faixa=1, lower=faixa_usada[0], upper=faixa_usada[1])
        stat, saidas = ponte.executar("run_component", perfil, parametros, entradas=(chi,),
                                      formas=[(7,)])
        ref = scalar_diagnostics(chi, grid, faixa_usada)
        ref = np.array([ref[k] for k in CHAVES_ESCALAR])
        linha = dict(perfil=perfil, caso=f"scalar_diagnostics {nome} {rotulo}", stat=stat,
                     limite=64 * EPS)
        if stat:
            linhas.append(dict(linha, aprovado=False))
            continue
        rel = np.abs(saidas[0] - ref) / escalas
        linhas.append(dict(linha, rel_max=float(np.max(rel)),
                           bits_iguais=ponte.bits_iguais(saidas[0], ref),
                           aprovado=bool(np.max(rel) <= 64 * EPS)))
    return linhas


def validar_measure(nome, grid, u, v, perfil, dt=0.0025, tempo=0.375, iteracao=150):
    parametros = dict(nome="measure", **_malha(grid), dt=dt, tempo=tempo, iteracao=iteracao)
    stat, saidas = ponte.executar("run_component", perfil, parametros, entradas=(u, v),
                                  formas=[(13,)])
    estado = dict(u=u, v=v, iteracao=iteracao, tempo=tempo)
    ref = kh.measure(estado, grid, dt)
    ref = np.array([ref[k] for k in CHAVES_MEASURE], dtype=float)
    vel = max(np.max(np.abs(u)), np.max(np.abs(v)))
    taxa = vel * (1 / grid["dx"] + 1 / grid["dy"])
    escalas = np.array([1.0, 1.0, dt, dt * taxa, taxa, taxa, vel, vel, vel, vel**2,
                        taxa**2, vel, vel])
    linha = dict(perfil=perfil, caso=f"measure {nome}", stat=stat, limite=64 * EPS)
    if stat:
        return dict(linha, aprovado=False)
    rel = np.abs(saidas[0] - ref) / escalas
    diferentes = [k for k, f, p in zip(CHAVES_MEASURE, saidas[0], ref)
                  if not ponte.bits_iguais(np.array([f]), np.array([p]))]
    return dict(linha, rel_max=float(np.max(rel)), bits_iguais=not diferentes,
                chaves_nao_identicas=diferentes,
                aprovado=bool(np.max(rel) <= 64 * EPS and saidas[0][0] == iteracao
                              and saidas[0][1] == tempo))


def casos_avanco():
    """(nome, grid, chi0, [(u, v) em t_0..t_N], dt)."""
    lista = []
    grid = create_grid(2.0, 1.0, 32, 24)
    u, v = np.full((32, 24), 0.3), np.full((32, 24), -0.2)
    lista.append(("modo uniforme 32x24 N=20", grid, _modo(grid), [(u, v)] * 21, 0.002))
    lista.append(("constante 32x24 N=20", grid, np.full((32, 24), 0.7), [(u, v)] * 21, 0.002))
    for rotulo, dt in (("caso1", 0.0025), ("caso3_01", 0.005134499999999999)):
        grid, u0, v0, p0, chi0, re, _, _ = psc.prepare_case(rotulo)
        estado, _ = solve_navier_stokes(u0, v0, p0, grid, dt, re, 0)
        preparado = prepare_navier_stokes(grid, dt, re)
        velocidades = [(u0, v0)]
        for _ in range(20):
            estado = advance_step(estado, grid, dt, re, preparado)
            velocidades.append((estado["u"], estado["v"]))
        lista.append((f"{rotulo} 64x64 N=20", grid, chi0, velocidades, dt))
    return lista


def _referencia_avanco(grid, chi0, velocidades, dt):
    estado = initial_scalar_state(chi0, *velocidades[0], grid)
    preparado = prepare_passive_scalar(grid, dt, PE)
    faixa = (float(np.min(chi0)), float(np.max(chi0)))
    tabela = [scalar_diagnostics(estado["chi"], grid, faixa)]
    for u, v in velocidades[1:]:
        estado = advance_scalar(estado, u, v, grid, dt, PE, preparado)
        tabela.append(scalar_diagnostics(estado["chi"], grid, faixa))
    anterior = estado["H_previous"]
    campos = [estado["chi"], estado["H_current"],
              np.zeros_like(chi0) if anterior is None else anterior]
    return campos, np.array([[linha[k] for k in CHAVES_ESCALAR] for linha in tabela])


def amplificacao(grid, chi0, velocidades, dt, referencia):
    """G medido perturbando chi0 por eps max|chi0| r (seção 6.1 da 10.1)."""
    g = 1.0
    for semente in SEMENTES:
        rng = np.random.default_rng(semente)
        chip = chi0 + EPS * np.max(np.abs(chi0)) * rng.uniform(-1.0, 1.0, chi0.shape)
        campos, _ = _referencia_avanco(grid, chip, velocidades, dt)
        for f, r in zip(campos, referencia):
            m = np.max(np.abs(r))
            if m:
                g = max(g, float(np.max(np.abs(f - r)) / m / EPS))
    return g


def validar_avanco(nome, grid, chi0, velocidades, dt, perfil, cache):
    passos = len(velocidades) - 1
    if nome not in cache:
        campos, tabela = _referencia_avanco(grid, chi0, velocidades, dt)
        cache[nome] = (campos, tabela, amplificacao(grid, chi0, velocidades, dt, campos))
    campos, tabela, g = cache[nome]
    limite = 64 * passos * g * EPS
    entradas = [chi0, *velocidades[0]]
    for u, v in velocidades[1:]:
        entradas += [u, v]
    nx, ny = grid["nx"], grid["ny"]
    stat, saidas = ponte.executar("run_component", perfil,
                                  dict(nome="advance_scalar", **_malha(grid), dt=dt, pe=PE,
                                       n_steps=passos),
                                  entradas=entradas, formas=[(nx, ny, 3), (7, passos + 1)])
    linha = dict(perfil=perfil, caso=f"advance_scalar {nome}", stat=stat, passos=passos, G=g,
                 limite=limite)
    if stat:
        return dict(linha, aprovado=False)
    fortran = [saidas[0][:, :, k] for k in range(3)]
    diag_f = saidas[1].T
    rel_campos = {}
    for c, f, r in zip(("chi", "H_current", "H_previous"), fortran, campos):
        m = np.max(np.abs(r))
        rel_campos[c] = float(np.max(np.abs(f - r)) / m) if m else float(np.max(np.abs(f)))
    s = float(np.max(np.abs(chi0)))
    escalas = np.array([grid["lx"] * grid["ly"] * s, s, s * s, s, s, s, s])
    rel_diag = float(np.max(np.abs(diag_f - tabela) / escalas))
    deriva = float(np.max(np.abs(diag_f[:, 0] - diag_f[0, 0])))
    bits = (all(ponte.bits_iguais(f, r) for f, r in zip(fortran, campos))
            and ponte.bits_iguais(diag_f, tabela))
    aprovado = (max(rel_campos.values()) <= limite and rel_diag <= limite and deriva < 1e-10)
    return dict(linha, rel_campos=rel_campos, rel_max=max(rel_campos.values()),
                rel_diagnosticos=rel_diag, deriva_massa_fortran=deriva, bits_iguais=bits,
                aprovado=bool(aprovado))


def validar_invalidos(perfil):
    grid = create_grid(2.0, 1.0, 32, 24)
    chi, u, v = _modo(grid), np.full((32, 24), 0.3), np.full((32, 24), -0.2)
    nan = chi.copy()
    nan[3, 4] = np.nan
    casos = (("Pe nulo", "advance_scalar", dict(pe=0.0, dt=0.01, n_steps=0), (chi, u, v),
              lambda: prepare_passive_scalar(grid, 0.01, 0.0), 1),
             ("Pe negativo", "advance_scalar", dict(pe=-1.0, dt=0.01, n_steps=0), (chi, u, v),
              lambda: prepare_passive_scalar(grid, 0.01, -1.0), 1),
             ("chi não finito", "convective_flux", {}, (nan, u, v),
              lambda: convective_flux(nan, u, v, grid), 2))
    linhas = []
    for nome, componente, extra, entradas, chamada, esperado in casos:
        try:
            chamada()
            python_falha = False
        except ValueError:
            python_falha = True
        stat, _ = ponte.executar("run_component", perfil,
                                 dict(nome=componente, **_malha(grid), **extra),
                                 entradas=entradas)
        linhas.append(dict(perfil=perfil, caso=f"invalido {nome}", stat=stat,
                           aprovado=bool(python_falha and stat == esperado)))
    return linhas


def executar(perfis=ponte.PERFIS):
    linhas, cache = [], {}
    estaticos = campos_estaticos()
    avancos = casos_avanco()
    for perfil in perfis:
        for nome, grid, chi, u, v in estaticos:
            linhas.append(validar_fluxo(nome, grid, chi, u, v, perfil))
            linhas += validar_diagnosticos(nome, grid, chi, perfil)
            linhas.append(validar_measure(nome, grid, u, v, perfil))
        for nome, grid, chi0, velocidades, dt in avancos:
            linhas.append(validar_avanco(nome, grid, chi0, velocidades, dt, perfil, cache))
        linhas += validar_invalidos(perfil)
    return linhas


def main():
    linhas = executar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(aprovados=sum(bool(l["aprovado"]) for l in linhas), total=len(linhas),
                  bits_iguais=sum(bool(l.get("bits_iguais")) for l in linhas), linhas=linhas)
    (SAIDA / "validacao_passive_scalar.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    for l in linhas:
        print(f"{l['perfil']:8s} {l['caso']:52s} rel={l.get('rel_max', float('nan')):.2e} "
              f"lim={l.get('limite', float('nan')):.2e} bits={l.get('bits_iguais')} "
              f"{'aprovado' if l['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}; bit a bit {resumo['bits_iguais']}")
    return resumo


if __name__ == "__main__":
    main()
