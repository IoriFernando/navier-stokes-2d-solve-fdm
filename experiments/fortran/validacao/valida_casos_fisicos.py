"""Validação dos seis casos físicos da etapa 9: Python × Fortran (microetapa 10.14).

Cada configuração é integrada pelo programa Fortran `run_case`, com as condições
iniciais construídas em Fortran e com dt, número de passos e passos dos
instantes armazenados lidos do `configuracao*.json` da etapa 9 (seção 4.2 da
10.1). A referência são os `campos*.npz` e `diagnosticos*.csv` já salvos: as
simulações Python não são repetidas. Só `prepare_case` e `time_schedule` do
Python são chamados, para reconstruir os passos dos instantes armazenados e
conferir dt e número de passos.

Critérios (seções 6 e 6.1 da 10.1):

- condição inicial (t = 0): u, v, chi dentro de 64 eps relativo (critério 1);
- trajetória: em cada instante armazenado e para u, v, p, omega e chi,
  ||F-P||_inf / max|P| <= L = 64 N G eps, com N e G da calibração
  (`resultados/calibracao_trajetoria/calibracao_trajetoria.json`);
- diagnósticos por passo: step, time e dt idênticos; grandezas físicas
  (CFL, máximos, energia, enstrofia, massa, média, variância e extremos de chi)
  com |F-P| <= L max|P| da série; CFL passo a passo contado contra 64 eps
  (critério 5);
- critérios absolutos da etapa 9 no Fortran: divergência < 1e-10, deriva das
  médias de velocidade < 1e-10, deriva de massa de chi < 1e-10 e CFL máximo
  até o CFL alvo do caso;
- posições dos núcleos (pós-processamento Python): calculadas com a mesma
  função sobre a vorticidade Python e Fortran de cada instante armazenado.

Equivalência numérica não é reprodução física do livro: a comparação com as
Figuras 12.5-12.8 continua sendo a da etapa 9. Nos dipolos, psi0 = 0,1 é
hipótese experimental (os campos digitais do livro não estão disponíveis).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_casos_fisicos [perfil ...]
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.solver.comum import passive_scalar_common as psc

SAIDA = Path(__file__).parents[1] / "resultados" / "casos_fisicos"
CALIBRACAO = Path(__file__).parents[1] / "resultados" / "calibracao_trajetoria" / "calibracao_trajetoria.json"
EPS = ponte.EPS
CAMPOS = ("u", "v", "p", "omega", "chi")
MEDIDAS = ("step", "time", "dt", "cfl", "div_max", "div_l2", "u_max", "v_max", "velocity_max",
           "kinetic_energy", "enstrophy", "u_mean", "v_mean")
ESCALAR = ("chi_mass", "chi_mean", "chi_variance", "chi_minimum", "chi_maximum",
           "chi_below_initial", "chi_above_initial")
REGISTROS = MEDIDAS + ESCALAR + ("chi_mass_drift",)
EXATOS = ("step", "time", "dt")
# Grandezas de arredondamento: julgadas pelos critérios absolutos da etapa 9.
ARREDONDAMENTO = ("div_max", "div_l2", "u_mean", "v_mean", "chi_mass_drift",
                  "chi_below_initial", "chi_above_initial")
FISICOS = tuple(c for c in REGISTROS if c not in EXATOS + ARREDONDAMENTO)
LIMITE_ABSOLUTO = 1e-10


def referencia(label):
    """Configuração, campos e diagnósticos salvos na etapa 9."""
    pasta, _, _, sufixo = psc.CASES[label]
    base = psc.ROOT / pasta
    config = json.loads((base / f"configuracao{sufixo}.json").read_text(encoding="utf-8"))
    with np.load(base / f"campos{sufixo}.npz") as dados:
        campos = {chave: dados[chave] for chave in dados.files}
    with (base / f"diagnosticos{sufixo}.csv").open(encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    return config, campos, linhas


def agenda(label, config):
    """Passos dos instantes armazenados, reconstruídos como em `calibra_tolerancias_trajetoria`."""
    grid, u, v, _, _, re, cfl, _ = psc.prepare_case(label)
    _, caso, _, _ = psc.CASES[label]
    argumento = config["n_steps"]
    if caso in (1, 2):
        argumento //= (psc.case1 if caso == 1 else psc.case2).CONFIG.snapshot_intervals[-1]
    dt, n_steps, alvos, _ = psc.time_schedule(label, u, v, grid, argumento)
    if dt != config["dt"] or n_steps != config["n_steps"]:
        raise AssertionError(f"{label}: dt ou número de passos diferente da referência.")
    return grid, re, cfl, sorted(alvos)


def parametros(label, grid, re, config, passos):
    _, caso, psi0, _ = psc.CASES[label]
    nml = dict(caso=caso, lx=grid["lx"], ly=grid["ly"], nx=grid["nx"], ny=grid["ny"], re=re,
               pe=psc.PE, dt=config["dt"], n_steps=config["n_steps"],
               psi0=0.0 if psi0 is None else psi0, n_snapshots=len(passos),
               snapshot_steps=list(passos))
    if caso in (1, 2):
        c = (psc.case1 if caso == 1 else psc.case2).CONFIG
        nml.update(u0=c.u0, pj=c.pj, rj=c.rj, ax=c.ax, lambda_x=c.lambda_x)
    return nml


def executar_fortran(label, perfil, grid, re, config, passos):
    nx, ny, n = grid["nx"], grid["ny"], config["n_steps"]
    stat, saidas = ponte.executar("run_case", perfil, parametros(label, grid, re, config, passos),
                                  formas=[(len(REGISTROS), n + 1), (nx, ny, len(CAMPOS), len(passos))],
                                  grupo="caso_fisico", timeout=3600)
    if stat != 0:
        raise AssertionError(f"{label} ({perfil}): run_case devolveu stat={stat}.")
    registros, snaps = saidas
    campos = {nome: np.moveaxis(snaps[:, :, k, :], -1, 0) for k, nome in enumerate(CAMPOS)}
    return registros.T, campos


def _rel(f, p):
    escala = float(np.max(np.abs(p)))
    dif = float(np.max(np.abs(f - p)))
    return dif / escala if escala else dif, dif, escala


def _nucleos(label, omega, grid):
    _, caso, _, _ = psc.CASES[label]
    if caso == 3:
        return psc.case3.core_positions(omega, grid, None)
    if caso == 4:
        return psc.four_cores(omega, grid, None)
    return {}


def validar(label, perfil, limites, cache):
    if label not in cache:
        config, campos_p, linhas = referencia(label)
        grid, re, cfl_alvo, passos = agenda(label, config)
        cache[label] = (config, campos_p, linhas, grid, re, cfl_alvo, passos)
    config, campos_p, linhas, grid, re, cfl_alvo, passos = cache[label]
    limite = limites[label]["limite_relativo"]
    registros, campos_f = executar_fortran(label, perfil, grid, re, config, passos)

    # Campos: condição inicial (critério 1) e trajetória (critério 4).
    tabela_campos = []
    for k, passo in enumerate(passos):
        for nome in CAMPOS:
            rel, dif, escala = _rel(campos_f[nome][k], campos_p[nome][k])
            lim = 64 * EPS if passo == 0 else limite
            tabela_campos.append(dict(perfil=perfil, configuracao=label, instante=k, passo=passo,
                                      tempo=float(campos_p["times"][k]), campo=nome, max_abs_ref=escala,
                                      dif_max=dif, dif_rel=rel, limite=lim, aprovado=rel <= lim,
                                      bits_iguais=ponte.bits_iguais(campos_f[nome][k], campos_p[nome][k])))

    # Diagnósticos por passo.
    ref = np.array([[float(linha[c]) for c in REGISTROS] for linha in linhas])
    k = {c: i for i, c in enumerate(REGISTROS)}
    exatos = all(np.array_equal(registros[:, k[c]], ref[:, k[c]]) for c in EXATOS)
    dif_diag = {}
    for c in FISICOS + ARREDONDAMENTO:
        dif = float(np.max(np.abs(registros[:, k[c]] - ref[:, k[c]])))
        escala = float(np.max(np.abs(ref[:, k[c]])))
        dif_diag[c] = dict(dif_max=dif, rel_escala=dif / escala if escala else dif)
    fisicos_ok = all(dif_diag[c]["rel_escala"] <= limite for c in FISICOS)
    cfl_rel = np.abs(registros[:, k["cfl"]] - ref[:, k["cfl"]]) / ref[:, k["cfl"]]
    absolutos = dict(
        div_max=float(np.max(registros[:, k["div_max"]])),
        deriva_u_mean=float(np.max(np.abs(registros[:, k["u_mean"]] - registros[0, k["u_mean"]]))),
        deriva_v_mean=float(np.max(np.abs(registros[:, k["v_mean"]] - registros[0, k["v_mean"]]))),
        deriva_massa_chi=float(np.max(np.abs(registros[:, k["chi_mass_drift"]]))),
        cfl_max=float(np.max(registros[:, k["cfl"]])), cfl_alvo=cfl_alvo,
        finitos=bool(np.isfinite(registros).all() and all(np.isfinite(c).all() for c in campos_f.values())),
    )
    absolutos_ok = (all(absolutos[c] < LIMITE_ABSOLUTO for c in
                        ("div_max", "deriva_u_mean", "deriva_v_mean", "deriva_massa_chi"))
                    and absolutos["cfl_max"] <= cfl_alvo * (1 + 1e-12) and absolutos["finitos"])

    # Núcleos vorticais nos instantes armazenados (mesma função nos dois lados).
    nucleos = []
    for i, passo in enumerate(passos):
        nf, np_ = _nucleos(label, campos_f["omega"][i], grid), _nucleos(label, campos_p["omega"][i], grid)
        posicoes = [c for c in np_ if c.startswith(("x_", "y_"))]
        nucleos.append(dict(passo=passo, posicoes_iguais=all(nf[c] == np_[c] for c in posicoes),
                            n_posicoes=len(posicoes)))
    nucleos_ok = all(n["posicoes_iguais"] for n in nucleos)

    campos_ok = all(linha["aprovado"] for linha in tabela_campos)
    aprovado = campos_ok and exatos and fisicos_ok and absolutos_ok
    final = [l for l in tabela_campos if l["instante"] == len(passos) - 1]
    resumo = dict(perfil=perfil, configuracao=label, n_passos=config["n_steps"], dt=config["dt"],
                  passos_armazenados=passos, G=limites[label]["G"], limite=limite,
                  dif_rel_final_max=max(l["dif_rel"] for l in final),
                  dif_rel_max=max(l["dif_rel"] for l in tabela_campos if l["passo"] > 0),
                  condicao_inicial_rel_max=max(l["dif_rel"] for l in tabela_campos if l["passo"] == 0),
                  campos_bit_a_bit=sum(l["bits_iguais"] for l in tabela_campos),
                  campos_total=len(tabela_campos), step_time_dt_identicos=exatos,
                  diagnosticos=dif_diag, diagnosticos_fisicos_ok=fisicos_ok,
                  cfl_64eps_passos=int(np.sum(cfl_rel <= 64 * EPS)), cfl_total=len(cfl_rel),
                  absolutos=absolutos, absolutos_ok=absolutos_ok, nucleos=nucleos, nucleos_iguais=nucleos_ok,
                  aprovado=bool(aprovado))
    return resumo, tabela_campos, registros, campos_f


def _salvar_fortran(label, registros, campos_f, passos, tempos):
    pasta = SAIDA / "fortran"
    pasta.mkdir(parents=True, exist_ok=True)
    with (pasta / f"diagnosticos_{label}.csv").open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(REGISTROS)
        for linha in registros:
            escritor.writerow([int(v) if c == "step" else repr(float(v)) for c, v in zip(REGISTROS, linha)])
    np.savez_compressed(pasta / f"campos_{label}.npz", steps=np.array(passos), times=tempos,
                        **{nome: campos_f[nome] for nome in CAMPOS})


def executar(perfis=ponte.PERFIS, labels=tuple(psc.CASES)):
    limites = json.loads(CALIBRACAO.read_text(encoding="utf-8"))["limites_trajetoria"]
    resumos, tabela, cache, guardados = [], [], {}, {}
    for perfil in perfis:
        for label in labels:
            resumo, linhas, registros, campos_f = validar(label, perfil, limites, cache)
            resumos.append(resumo)
            tabela.extend(linhas)
            guardados[(perfil, label)] = (registros, campos_f)
    return resumos, tabela, cache, guardados


def main(perfis=ponte.PERFIS):
    from experiments.fortran.validacao.visualiza_casos_fisicos import gerar_figuras

    resumos, tabela, cache, guardados = executar(perfis)
    SAIDA.mkdir(parents=True, exist_ok=True)
    perfil_ref = "release" if "release" in perfis else perfis[0]
    for label in psc.CASES:
        registros, campos_f = guardados[(perfil_ref, label)]
        config, campos_p = cache[label][0], cache[label][1]
        _salvar_fortran(label, registros, campos_f, cache[label][-1], campos_p["times"])
    # Debug × Release: mesmos registros e campos, byte a byte?
    perfis_iguais = None
    if set(perfis) >= {"debug", "release"}:
        perfis_iguais = {label: bool(ponte.bits_iguais(guardados[("debug", label)][0], guardados[("release", label)][0])
                                     and all(ponte.bits_iguais(guardados[("debug", label)][1][c],
                                                               guardados[("release", label)][1][c]) for c in CAMPOS))
                         for label in psc.CASES}
    with (SAIDA / "comparacao_campos.csv").open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(tabela[0]))
        escritor.writeheader()
        escritor.writerows(tabela)
    sintese = dict(aprovados=sum(r["aprovado"] for r in resumos), total=len(resumos),
                   debug_release_identicos=perfis_iguais, calibracao=str(CALIBRACAO.relative_to(ponte.ROOT)).replace("\\", "/"),
                   resumos=resumos)
    (SAIDA / "validacao_casos_fisicos.json").write_text(
        json.dumps(sintese, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    for r in resumos:
        a = r["absolutos"]
        print(f"{r['perfil']:8s} {r['configuracao']:10s} N={r['n_passos']:4d} G={r['G']:8.2f} "
              f"rel={r['dif_rel_max']:.2e} lim={r['limite']:.2e} ci={r['condicao_inicial_rel_max']:.1e} "
              f"div={a['div_max']:.1e} massa={a['deriva_massa_chi']:.1e} cfl={a['cfl_max']:.4f}/{a['cfl_alvo']} "
              f"nucleos={r['nucleos_iguais']} {'aprovado' if r['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {sintese['aprovados']}/{sintese['total']}; Debug = Release: {perfis_iguais}")
    gerar_figuras(cache, {label: guardados[(perfil_ref, label)] for label in psc.CASES},
                  {r["configuracao"]: r for r in resumos if r["perfil"] == perfil_ref}, SAIDA / "figuras")
    return sintese


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ponte.PERFIS)
