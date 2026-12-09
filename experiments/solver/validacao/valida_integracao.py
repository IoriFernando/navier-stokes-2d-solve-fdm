"""Ensaios funcionais da integração periódica de Navier–Stokes."""

import csv
from pathlib import Path

import numpy as np

from experiments.projection.validation import _solenoidal
from src.python.convection import convective_terms
from src.python.grid import create_grid
from src.python.navier_stokes import solve_navier_stokes

DT = 0.01
RE = 10.0
PERIODO = 2 * np.pi
TOLERANCIA_DIV = 1e-12
EPS = np.finfo(np.float64).eps
CSV = Path(__file__).parents[1] / "registros" / "resultado-validacao-integracao.csv"


def caso_acoplado(nx=32, ny=24):
    """Gera velocidades discretamente solenoidais e pressão não uniforme."""
    grid = create_grid(PERIODO, PERIODO, nx, ny)
    u, v = _solenoidal(grid)
    x, y = grid["p"]
    p = 0.30 * np.sin(x[:, None]) * np.cos(y) + 0.10 * np.cos(2 * x[:, None] + y)
    return grid, (u + 0.30, v - 0.20, p)


def _serie(diagnosticos, chave):
    return np.array([registro[chave] for registro in diagnosticos], dtype=float)


def _executar(caso, grid, campos, passos):
    estado, diagnosticos = solve_navier_stokes(*campos, grid, DT, RE, passos)
    inicial = diagnosticos[0]
    escala_momento = grid["lx"] * grid["ly"] * max(1.0, inicial["u_max"], inicial["v_max"])
    limite_momento = 64 * EPS * (passos + 1) * escala_momento
    desvios = {direcao: np.max(np.abs(_serie(diagnosticos, chave) - inicial[chave]))
               for direcao, chave in (("x", "momento_x"), ("y", "momento_y"))}
    div = np.max(_serie(diagnosticos[1:], "divergencia_normalizada"))
    div_star = np.max(_serie(diagnosticos[1:], "divergencia_intermediaria"))
    residuo = np.max(_serie(diagnosticos[1:], "residuo_poisson"))
    media_p = np.max(np.abs(_serie(diagnosticos, "pressao_media")))
    limite_p = 64 * EPS * max(1.0, np.max(np.abs(campos[2])))

    if len(diagnosticos) != passos + 1 or estado["iteracao"] != passos:
        raise AssertionError(f"Contagem de avanços incorreta no caso {caso}.")
    if div > TOLERANCIA_DIV or max(desvios.values()) > limite_momento or media_p > limite_p:
        raise AssertionError(f"Divergência, momento ou pressão fora do limite no caso {caso}.")
    return dict(caso=caso, grid=grid, campos=campos, estado=estado, diagnosticos=diagnosticos,
                div=div, div_star=div_star, residuo=residuo, media_p=media_p,
                desvio_mx=desvios["x"], desvio_my=desvios["y"], limite_momento=limite_momento)


def experimentos():
    """Executa os casos uniforme, difusivo e acoplado com os critérios fixados."""
    grid = create_grid(PERIODO, PERIODO, 32, 32)
    campos = (np.full((32, 32), 2.0), np.full((32, 32), -1.0), np.zeros((32, 32)))
    uniforme = _executar("A", grid, campos, 100)
    margem = 64 * EPS * 101
    energia = _serie(uniforme["diagnosticos"], "energia_cinetica")
    for nome, campo in zip(("u", "v"), campos):
        np.testing.assert_allclose(uniforme["estado"][nome], campo, rtol=0,
                                   atol=margem * max(1.0, np.max(np.abs(campo))))
    np.testing.assert_allclose(energia, energia[0], rtol=0, atol=margem * energia[0])

    grid = create_grid(PERIODO, PERIODO, 64, 64)
    u0 = np.broadcast_to(np.sin(grid["u"][1]), (64, 64))
    difusao = _executar("B", grid, (u0, np.zeros_like(u0), np.zeros_like(u0)), 100)
    estado = difusao["estado"]
    dy = grid["dy"]
    autovalor = -4 * np.sin(dy / 2)**2 / dy**2
    exato_h = np.exp(autovalor * estado["tempo"] / RE) * u0
    exato_continuo = np.exp(-estado["tempo"] / RE) * u0
    alpha = DT / (2 * RE)
    ganho_cn = (1 + alpha * autovalor) / (1 - alpha * autovalor)
    exato_cn = ganho_cn**estado["iteracao"] * u0
    peso_l2 = np.sqrt(grid["dx"] * dy)
    limite_cn = margem * peso_l2 * np.linalg.norm(u0)
    difusao.update(exato_h=exato_h, erro_h=peso_l2 * np.linalg.norm(estado["u"] - exato_h),
                   erro_continuo=peso_l2 * np.linalg.norm(estado["u"] - exato_continuo),
                   erro_cn=peso_l2 * np.linalg.norm(estado["u"] - exato_cn),
                   erro_v=peso_l2 * np.linalg.norm(estado["v"]), limite_cn=limite_cn)
    if max(difusao["erro_cn"], difusao["erro_v"]) > limite_cn:
        raise AssertionError("O caso B excedeu a margem para o ganho de Crank–Nicolson.")

    grid, campos = caso_acoplado()
    acoplado = _executar("C", grid, campos, 80)
    termos = convective_terms(*campos[:2], grid)
    acoplado["conveccao_inicial"] = max(np.max(np.abs(termo)) for termo in termos)
    if min(acoplado["conveccao_inicial"], np.ptp(campos[2]), acoplado["div_star"]) <= 64 * EPS:
        raise AssertionError("O caso C não produziu convecção, pressão e divergência intermediária mensuráveis.")
    return uniforme, difusao, acoplado


def main():
    from experiments.solver.validacao.visualiza_integracao import gerar_figuras

    casos = experimentos()
    with CSV.open("w", newline="", encoding="utf-8") as arquivo:
        colunas = ("caso", *casos[0]["diagnosticos"][0])
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        for caso in casos:
            escritor.writerows(dict(caso=caso["caso"], **registro) for registro in caso["diagnosticos"])

    print("caso passos E_inicial E_final max_div_star max_div_norm max_R_poisson "
          "desvio_Mx desvio_My limite_M max_CFL max_media_p")
    for caso in casos:
        dados = caso["diagnosticos"]
        print(caso["caso"], caso["estado"]["iteracao"], *(f"{valor:.9e}" for valor in (
            dados[0]["energia_cinetica"], dados[-1]["energia_cinetica"], caso["div_star"],
            caso["div"], caso["residuo"], caso["desvio_mx"], caso["desvio_my"],
            caso["limite_momento"], np.max(_serie(dados, "cfl")), caso["media_p"],
        )))
    difusao, acoplado = casos[1:]
    print("B L2_semidiscreto L2_continuo L2_Crank-Nicolson L2_v limite_CN")
    print("B", *(f"{difusao[chave]:.9e}" for chave in (
        "erro_h", "erro_continuo", "erro_cn", "erro_v", "limite_cn",
    )))
    print("C max_H_inicial div_corrigida_max max_u_inicial max_u_final max_v_inicial max_v_final")
    dados = acoplado["diagnosticos"]
    print("C", *(f"{valor:.9e}" for valor in (
        acoplado["conveccao_inicial"], np.max(_serie(dados[1:], "divergencia_max")),
        dados[0]["u_max"], dados[-1]["u_max"], dados[0]["v_max"], dados[-1]["v_max"],
    )))
    gerar_figuras(casos)
    print(f"Diagnósticos de {sum(len(caso['diagnosticos']) for caso in casos)} instantes em {CSV.name}.")


if __name__ == "__main__":
    main()
