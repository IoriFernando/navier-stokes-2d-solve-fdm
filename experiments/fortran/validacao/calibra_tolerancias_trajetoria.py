"""Calibra a sensibilidade das trajetórias a perturbações de arredondamento (10.1).

Cada configuração da etapa 9 é integrada de novo com u0 e v0 perturbados por
eps * max|u0| * r, com r uniforme em [-1, 1] e semente fixa. Os campos nos
instantes do livro são comparados com os `campos*.npz` já salvos. A diferença
mede quanto um erro de arredondamento inicial cresce na dinâmica e serve de
referência para a equivalência Python × Fortran. As simulações de referência
não são refeitas, e nenhum resultado da etapa 9 é sobrescrito.
"""

import csv
import json
from pathlib import Path

import numpy as np

from experiments.solver.comum import passive_scalar_common as psc


EPS = float(np.finfo(np.float64).eps)
SEMENTES = (20261209, 20261210)
CAMPOS = ("u", "v", "p", "omega", "chi")
SAIDA = Path(__file__).parents[1] / "resultados" / "calibracao_trajetoria"


def _prepare_perturbado(semente):
    original = psc.prepare_case

    def prepare_case(label, nx=64, ny=64):
        grid, u, v, p, chi, re, cfl, times = original(label, nx, ny)
        rng = np.random.default_rng(semente)
        escala = max(np.max(np.abs(u)), np.max(np.abs(v)))
        u = u + EPS * escala * rng.uniform(-1.0, 1.0, u.shape)
        v = v + EPS * escala * rng.uniform(-1.0, 1.0, v.shape)
        return grid, u, v, p, chi, re, cfl, times

    return original, prepare_case


def calibrar(label, semente):
    pasta, _, _, sufixo = psc.CASES[label]
    config = json.loads((psc.ROOT / pasta / f"configuracao{sufixo}.json").read_text(encoding="utf-8"))
    referencia = np.load(psc.ROOT / pasta / f"campos{sufixo}.npz")
    # Reaplica o número de passos final de run_case, que pode ter repetido a
    # trajetória com passo menor. Nos casos 1–2 o argumento é passos por intervalo.
    _, caso, _, _ = psc.CASES[label]
    n_steps = config["n_steps"]
    if caso in (1, 2):
        intervalos = (psc.case1 if caso == 1 else psc.case2).CONFIG.snapshot_intervals[-1]
        n_steps //= intervalos
    original, perturbado = _prepare_perturbado(semente)
    psc.prepare_case = perturbado
    try:
        resultado = psc.simulate_case(label, n_steps)
    finally:
        psc.prepare_case = original
    # A trajetória só é comparável se o passo e o número de passos coincidirem.
    if resultado["dt"] != config["dt"] or resultado["n_steps"] != config["n_steps"]:
        raise AssertionError(f"{label}: dt ou número de passos diferente da referência.")
    snaps = list(resultado["snapshots"].values())
    linhas = []
    for k, tempo in enumerate(referencia["times"]):
        if abs(snaps[k]["time"] - tempo) > 1e-12:
            raise AssertionError(f"{label}: instante {k} diferente da referência.")
        for campo in CAMPOS:
            ref = referencia[campo][k]
            dif = float(np.max(np.abs(snaps[k][campo] - ref)))
            escala = float(np.max(np.abs(ref)))
            linhas.append(dict(configuracao=label, semente=semente, instante=k,
                               tempo=float(tempo), campo=campo, max_abs_ref=escala,
                               dif_max=dif, dif_rel=dif / escala if escala else dif,
                               dif_rel_em_eps=(dif / escala if escala else dif) / EPS))
    cfl = max(r["cfl"] for r in resultado["records"])
    div = max(r["div_max"] for r in resultado["records"])
    return linhas, dict(configuracao=label, semente=semente, cfl_max=cfl, div_max=div)


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    linhas, resumo = [], []
    for label in psc.CASES:
        for semente in SEMENTES:
            novas, info = calibrar(label, semente)
            linhas += novas
            resumo.append(info)
            final = [l["dif_rel_em_eps"] for l in novas if l["instante"] == 3]
            print(f"{label} semente {semente}: max dif_rel no instante final = "
                  f"{max(final):.3e} eps")
    with open(SAIDA / "calibracao_trajetoria.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(linhas[0]))
        writer.writeheader()
        writer.writerows(linhas)
    por_config = {}
    for l in linhas:
        chave = (l["configuracao"], l["instante"])
        por_config[chave] = max(por_config.get(chave, 0.0), l["dif_rel_em_eps"])
    # Limite de equivalência: um erro de até 64 eps por passo (limite de
    # arredondamento de poisson_fft.py e projection.py), amplificado no máximo
    # pelo fator G medido e somado linearmente sobre os N passos.
    limites = {}
    for label, (pasta, _, _, sufixo) in psc.CASES.items():
        config = json.loads((psc.ROOT / pasta / f"configuracao{sufixo}.json").read_text(encoding="utf-8"))
        g = max(v for (c, _), v in por_config.items() if c == label)
        limites[label] = dict(n_passos=config["n_steps"], G=g,
                              limite_relativo=64 * config["n_steps"] * g * EPS)
    sintese = dict(
        eps=EPS, sementes=SEMENTES, perturbacao="u0, v0 + eps*max|u0,v0|*U(-1,1)",
        max_dif_rel_em_eps={f"{c}@{i}": v for (c, i), v in sorted(por_config.items())},
        limites_trajetoria=limites, diagnosticos=resumo,
    )
    (SAIDA / "calibracao_trajetoria.json").write_text(
        json.dumps(sintese, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
