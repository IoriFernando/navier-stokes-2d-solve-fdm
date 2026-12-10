"""Validação cruzada do solver de Navier–Stokes: Python × Fortran (microetapa 10.11).

Cada caso parte dos mesmos campos iniciais (arquivo binário) e integra N passos
com `solve_navier_stokes` nos dois códigos. Critérios (seções 6 e 6.1 da 10.1):

- campos finais u, v, p, Hu, Hv: ||F-P||_inf / max|P| <= L, com
  L = 64 N G eps (critério 4) e L = 64 eps sem passos (critério 1);
- G é a amplificação medida como na seção 6.1, no mesmo horizonte: o caso é
  integrado de novo em Python com u0, v0 perturbados por
  eps max(|u0|, |v0|) r (sementes 20261209 e 20261210), e G é a maior
  diferença relativa final, em unidades de eps (no mínimo 1);
- diagnósticos físicos (energia, momentos, CFL, u_max, v_max, pressão média,
  divergência intermediária): |F-P| <= L S, com a escala natural S de cada um;
- iteração e tempo idênticos; divergência Fortran < 1e-10 (etapa 9) e
  resíduo do Poisson <= 1e-12 max|D(u*)|/dt (test_navier_stokes.py);
- CFL passo a passo: diferença relativa registrada contra 64 eps (critério 5).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_navier_stokes
"""

import json
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.solver.comum import passive_scalar_common as psc
from experiments.solver.validacao.valida_integracao import DT, RE, caso_acoplado
from src.python.navier_stokes import solve_navier_stokes

SAIDA = Path(__file__).parents[1] / "resultados" / "navier_stokes"
EPS = ponte.EPS
SEMENTES = (20261209, 20261210)
CAMPOS = ("u", "v", "p", "Hu_anterior", "Hv_anterior")
DIAGNOSTICOS = ("iteracao", "tempo", "divergencia_intermediaria", "residuo_poisson",
                "divergencia_max", "divergencia_normalizada", "energia_cinetica",
                "momento_x", "momento_y", "cfl", "pressao_media", "u_max", "v_max")


def casos():
    """(nome, malha (lx, ly, nx, ny), grid, u0, v0, p0, dt, re, passos)."""
    lista = []
    for nx, ny, passos in ((8, 6, 0), (8, 6, 1), (8, 6, 20), (32, 24, 50)):
        grid, (u, v, p) = caso_acoplado(nx, ny)
        lista.append((f"acoplado {nx}x{ny} N={passos}", grid, u, v, p, DT, RE, passos))
    for rotulo, dt in (("caso1", 0.0025), ("caso3_01", 0.005134499999999999)):
        grid, u, v, p, _, re, _, _ = psc.prepare_case(rotulo)
        lista.append((f"{rotulo} 64x64 N=20", grid, u, v, p, dt, re, 20))
    return lista


def _malha(grid):
    return grid["lx"], grid["ly"], grid["nx"], grid["ny"]


def _executar_fortran(grid, u, v, p, dt, re, passos, perfil):
    lx, ly, nx, ny = _malha(grid)
    parametros = dict(nome="solve_navier_stokes", lx=lx, ly=ly, nx=nx, ny=ny, dt=dt, re=re,
                      n_steps=passos)
    formas = [(nx, ny)] * 5 + [(len(DIAGNOSTICOS), passos + 1)]
    stat, saidas = ponte.executar("run_component", perfil, parametros, entradas=(u, v, p),
                                  formas=formas)
    return stat, saidas


def _referencia(grid, u, v, p, dt, re, passos):
    estado, dados = solve_navier_stokes(u, v, p, grid, dt, re, passos)
    campos = [estado[nome] if estado[nome] is not None else np.zeros_like(estado["u"])
              for nome in CAMPOS]
    tabela = np.array([[np.nan if item[c] is None else item[c] for c in DIAGNOSTICOS]
                       for item in dados])
    return campos, tabela


def amplificacao(grid, u, v, p, dt, re, passos, referencia):
    """G medido como na seção 6.1 da 10.1, no horizonte do caso."""
    if passos == 0:
        return 1.0
    escala = max(np.max(np.abs(u)), np.max(np.abs(v)))
    g = 1.0
    for semente in SEMENTES:
        rng = np.random.default_rng(semente)
        up = u + EPS * escala * rng.uniform(-1.0, 1.0, u.shape)
        vp = v + EPS * escala * rng.uniform(-1.0, 1.0, v.shape)
        campos, _ = _referencia(grid, up, vp, p, dt, re, passos)
        for f, r in zip(campos, referencia):
            m = np.max(np.abs(r))
            if m:
                g = max(g, float(np.max(np.abs(f - r)) / m / EPS))
    return g


def validar_caso(nome, grid, u, v, p, dt, re, passos, perfil, cache):
    if nome not in cache:
        campos, tabela = _referencia(grid, u, v, p, dt, re, passos)
        g = amplificacao(grid, u, v, p, dt, re, passos, campos)
        cache[nome] = (campos, tabela, g)
    campos, tabela, g = cache[nome]
    limite = 64 * max(passos, 1) * g * EPS
    stat, saidas = _executar_fortran(grid, u, v, p, dt, re, passos, perfil)
    linha = dict(perfil=perfil, caso=nome, stat=stat, passos=passos, G=g, limite=limite)
    if stat != 0:
        return dict(linha, aprovado=False)
    fortran = saidas[:5]
    diag_f, diag_p = saidas[5].T, tabela
    rel_campos = {}
    for c, f, r in zip(CAMPOS, fortran, campos):
        m = np.max(np.abs(r))
        rel_campos[c] = float(np.max(np.abs(f - r)) / m) if m else float(np.max(np.abs(f)))
    bits = all(ponte.bits_iguais(f, r) for f, r in zip(fortran, campos))

    lx, ly = grid["lx"], grid["ly"]
    vel = max(np.max(np.abs(u)), np.max(np.abs(v)))
    escalas = dict(energia_cinetica=0.5 * lx * ly * vel**2, momento_x=lx * ly * vel,
                   momento_y=lx * ly * vel, u_max=vel, v_max=vel,
                   pressao_media=max(np.max(np.abs(campos[2])), EPS),
                   divergencia_intermediaria=vel * (1 / grid["dx"] + 1 / grid["dy"]))
    k = {nome_d: i for i, nome_d in enumerate(DIAGNOSTICOS)}
    rel_diag = {d: float(np.nanmax(np.abs(diag_f[:, k[d]] - diag_p[:, k[d]])) / s)
                if passos or d != "divergencia_intermediaria" else 0.0
                for d, s in escalas.items()}
    cfl_rel = np.abs(diag_f[:, k["cfl"]] - diag_p[:, k["cfl"]]) / diag_p[:, k["cfl"]]
    rel_diag["cfl"] = float(np.max(cfl_rel))
    exatos = (np.array_equal(diag_f[:, k["iteracao"]], diag_p[:, k["iteracao"]])
              and np.array_equal(diag_f[:, k["tempo"]], diag_p[:, k["tempo"]]))
    nan_t0 = bool(np.isnan(diag_f[0, k["divergencia_intermediaria"]])
                  and np.isnan(diag_f[0, k["residuo_poisson"]]))
    div_max_f = float(np.max(diag_f[:, k["divergencia_max"]]))
    residuo_ok = all(diag_f[n, k["residuo_poisson"]]
                     <= 1e-12 * diag_f[n, k["divergencia_intermediaria"]] / dt
                     for n in range(1, passos + 1))
    aprovado = (all(r <= limite for r in rel_campos.values())
                and all(r <= limite for r in rel_diag.values())
                and exatos and nan_t0 and div_max_f < 1e-10 and residuo_ok)
    return dict(linha, rel_campos=rel_campos, rel_max=max(rel_campos.values()),
                rel_diagnosticos=rel_diag, cfl_criterio1_passos=int(np.sum(cfl_rel <= 64 * EPS)),
                cfl_total=len(cfl_rel), bits_iguais=bits, iteracao_tempo_identicos=exatos,
                div_max_fortran=div_max_f, residuo_ok=residuo_ok, aprovado=bool(aprovado))


def validar_invalidos(perfil):
    grid, (u, v, p) = caso_acoplado(8, 6)
    divergente = np.zeros_like(u)
    divergente[0, 0] = 1.0
    linhas = []
    for nome, entradas, dt, esperado in (("dt negativo", (u, v, p), -DT, 1),
                                         ("campo inicial divergente",
                                          (divergente, 0 * u, 0 * u), DT, 4)):
        try:
            solve_navier_stokes(*entradas, grid, dt, RE, 1)
            python_falha = False
        except ValueError:
            python_falha = True
        stat, _ = ponte.executar("run_component", perfil,
                                 dict(nome="solve_navier_stokes", lx=grid["lx"], ly=grid["ly"],
                                      nx=8, ny=6, dt=dt, re=RE, n_steps=1),
                                 entradas=entradas)
        linhas.append(dict(perfil=perfil, caso=f"invalido {nome}", stat=stat,
                           aprovado=python_falha and stat == esperado))
    return linhas


def executar(perfis=ponte.PERFIS):
    linhas, cache = [], {}
    lista = casos()
    for perfil in perfis:
        for nome, grid, u, v, p, dt, re, passos in lista:
            linhas.append(validar_caso(nome, grid, u, v, p, dt, re, passos, perfil, cache))
        linhas += validar_invalidos(perfil)
    return linhas


def main():
    linhas = executar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas),
                  bits_iguais=sum(bool(l.get("bits_iguais")) for l in linhas), linhas=linhas)
    (SAIDA / "validacao_navier_stokes.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    for l in linhas:
        print(f"{l['perfil']:8s} {l['caso']:30s} G={l.get('G', float('nan')):7.2f} "
              f"rel={l.get('rel_max', float('nan')):.2e} lim={l.get('limite', float('nan')):.2e} "
              f"cfl64eps={l.get('cfl_criterio1_passos')}/{l.get('cfl_total')} "
              f"bits={l.get('bits_iguais')} {'aprovado' if l['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}; bit a bit {resumo['bits_iguais']}")
    return resumo


if __name__ == "__main__":
    main()
