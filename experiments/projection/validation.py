"""Validação reproduzível da projeção periódica na microetapa 7.5."""

import csv
from math import fsum
from pathlib import Path
from unittest.mock import patch

import numpy as np

from experiments.poisson.validation import METODOS, _resolver_medido
from src.python.grid import create_grid
from src.python.operators import divergence, laplacian, pressure_gradient
from src.python.projection import project_velocity

MALHAS = {
    "M01": (1.0, 1.0, 16, 16),
    "M02": (2.0, 1.0, 32, 16),
    "M03": (2.3, 1.7, 11, 9),
    "M04": (8.0, 1.0, 64, 8),
    "M05": (1.0, 8.0, 8, 64),
    "M06": (1.0, 1.0, 64, 64),
    "M07": (4.0, 16e-7, 4, 16),
}
CASOS = (
    ("T02", "M01", 0.01, 100.0, "constante"),
    ("T03", "M03", 0.1, 1.0, "solenoidal"),
    ("T04", "M01", 0.01, 100.0, "misto"),
    ("T04", "M02", 0.001, 1000.0, "misto"),
    ("T04", "M03", 0.1, 1.0, "misto"),
    ("T05", "M02", 0.01, 100.0, "gradiente"),
    ("T06", "M03", 0.01, 100.0, "y"),
    ("T07", "M01", 0.1, 1.0, "pressao"),
    ("T11", "M04", 0.01, 100.0, "misto"),
    ("T11", "M05", 0.001, 1000.0, "misto"),
    ("T11", "M06", 0.01, 100.0, "misto"),
    ("T11", "M07", 0.001, 1000.0, "anisotropico_x"),
    ("T11", "M07", 0.001, 1000.0, "anisotropico_xy"),
)
CAMPOS = ("u", "v", "p", "phi")
RTOL = 1e-10
ATOL = 1e-12
ARREDONDAMENTO = 64 * np.finfo(np.float64).eps
CSV = Path(__file__).with_name("resultado-validacao.csv")


def _maximo(campo):
    return float(np.max(np.abs(campo)))


def _media(campo):
    return fsum(campo.flat) / campo.size


def _l2(campo, grid):
    return float(np.sqrt(grid["dx"] * grid["dy"]) * np.linalg.norm(campo.ravel()))


def _autovalor(grid, kx, ky):
    dx, dy = grid["dx"], grid["dy"]
    return -4 * (np.sin(np.pi * kx / grid["nx"]) / dx)**2 - 4 * (
        np.sin(np.pi * ky / grid["ny"]) / dy
    )**2


def _solenoidal(grid):
    x = 2 * np.pi * grid["x_primary"][:, None] / grid["lx"]
    y = 2 * np.pi * grid["y_primary"] / grid["ly"]
    psi = 0.18 * np.sin(x) * np.cos(y) + 0.07 * np.cos(2 * x) * np.sin(y)
    # Da aresta inferior à superior de u e da esquerda à direita de v.
    u = (np.roll(psi, -1, axis=1) - psi) / grid["dy"]
    v = -(np.roll(psi, -1, axis=0) - psi) / grid["dx"]
    return u, v


def campos(caso, grid, dt, re):
    """Gera entradas, referências discretas e o termo viscoso de pressão."""
    forma = (grid["nx"], grid["ny"])
    zero = np.zeros(forma)
    if caso == "constante":
        u, v, p = (np.full(forma, valor) for valor in (1.0, 0.5, 2.0))
        return (u, v, p), (u, v, p, zero), zero

    x, y = grid["p"]
    x = 2 * np.pi * x[:, None] / grid["lx"]
    y = 2 * np.pi * y / grid["ly"]
    p = 2.0 + 0.2 * np.cos(x) * np.sin(y)
    u, v = _solenoidal(grid) if caso in ("solenoidal", "misto") else (zero, zero)
    if caso == "solenoidal":
        return (u, v, p), (u, v, p, zero), zero

    if caso == "y":
        modos = [(np.broadcast_to(np.sin(y), forma), 0, 1)]
    elif caso.startswith("anisotropico"):
        modo_x = np.array([1.0, 1.0, -1.0, -1.0])[:, None]
        ky = grid["ny"] // 2 if caso == "anisotropico_xy" else 0
        modo_y = np.cos(2 * np.pi * ky * np.arange(grid["ny"]) / grid["ny"])
        modos = [(modo_x * modo_y / _autovalor(grid, 1, ky), 1, ky)]
    else:
        modos = [(np.sin(x) * np.cos(y), 1, 1)]
        if caso != "pressao":
            modos.extend(((0.25 * np.cos(2 * x) * np.sin(y), 2, 1),
                          (np.broadcast_to(0.5 * np.sin(y), forma), 0, 1)))

    phi = sum(modo for modo, _, _ in modos)
    phi = phi - _media(phi)
    lap_exato = sum(_autovalor(grid, kx, ky) * modo for modo, kx, ky in modos)
    viscoso = -(dt / (2 * re)) * lap_exato
    gx, gy = pressure_gradient(phi, grid)
    return (u + dt * gx, v + dt * gy, p), (u, v, p + phi + viscoso, phi), viscoso


def _base(teste, malha, caso, grid, dt=None, re=None):
    return dict(experimento="projecao-7.5", teste=teste, malha=malha, caso=caso,
                **{chave: grid[chave] for chave in ("nx", "ny", "lx", "ly", "dx", "dy")},
                dt=dt, re=re)


def _registrar(linha, limites):
    falhas = []
    for chave, limite in limites.items():
        linha[f"limite_{chave}"] = limite
        if not (abs(linha[chave]) <= limite):
            falhas.append(f"{chave}={linha[chave]:.6e} > {limite:.6e}")
    linha["status"] = "reprovado" if falhas else "aprovado"
    observacao = linha.get("observacoes")
    linha["observacoes"] = "; ".join([*falhas, observacao] if observacao else falhas)
    return linha


def _limite(escala, rtol):
    return rtol * escala if escala else ATOL


def _limite_campo(nome, referencia, entrada=None):
    escala = _maximo(referencia)
    if nome == "phi":
        return _limite(escala, ATOL + RTOL)
    return ATOL * max(1.0, _maximo(entrada)) + RTOL * escala


def compatibilidade(malha):
    grid = create_grid(*MALHAS[malha])
    _, (_, _, _, phi), _ = campos("misto", grid, 0.01, 100.0)
    lap_phi = laplacian(phi, grid)
    erro = divergence(*pressure_gradient(phi, grid), grid) - lap_phi
    linha = _base("T01", malha, "operadores", grid)
    linha.update(escala_laplaciano=_maximo(lap_phi), erro_operadores=_maximo(erro))
    return _registrar(linha, {"erro_operadores": _limite(linha["escala_laplaciano"], ATOL)})


def _medir(entradas, grid, dt, re, metodo, preparado):
    _, _, resolver, fft, ifft = metodo
    rhs_medidos = []

    def medir_solver(rhs, prep):
        phi, ajuste, _ = _resolver_medido(resolver, rhs, prep, fft, ifft)
        rhs_medidos.append((rhs, ajuste))
        return phi

    with patch(f"src.python.projection.{resolver.__name__}", side_effect=medir_solver):
        saidas = project_velocity(*entradas, grid, dt, re, preparado)
    ((rhs_solver, ajuste_solver),) = rhs_medidos
    lap_phi = laplacian(saidas[3], grid)
    return saidas, rhs_solver, ajuste_solver, lap_phi


def medir_projecao(base, grid, entradas, referencias, viscoso, metodo, preparado):
    dt, re = base["dt"], base["re"]
    saidas, rhs_solver, ajuste_solver, lap_phi = _medir(
        entradas, grid, dt, re, metodo, preparado
    )
    u, v, p, phi = saidas
    divergente_original = divergence(*entradas[:2], grid)
    div_antes = _maximo(divergente_original)
    rhs = divergente_original / dt
    div_depois = divergence(u, v, grid)
    residuo = rhs - lap_phi
    residuo_efetivo = (rhs_solver - ajuste_solver) - lap_phi
    ajuste_projecao = _media(rhs - rhs_solver)
    ajuste_total = ajuste_projecao + ajuste_solver
    escala_div = _maximo(entradas[0]) / grid["dx"] + _maximo(entradas[1]) / grid["dy"]
    escala_rhs = max(_maximo(rhs), np.finfo(np.float64).eps * escala_div / dt)
    linha = dict(base, solver=metodo[0], escala_div=escala_div, escala_rhs=escala_rhs,
                 div_antes=div_antes, div_depois=_maximo(div_depois),
                 residuo_original=_maximo(residuo), residuo_efetivo=_maximo(residuo_efetivo),
                 media_rhs=_media(rhs), ajuste_projecao=ajuste_projecao, ajuste_solver=ajuste_solver,
                 media_phi=_media(phi), media_p_antes=_media(entradas[2]), media_p_depois=_media(p),
                 erro_identidade=_maximo(div_depois - dt * residuo),
                 erro_balanco_ajuste=_maximo(residuo - (residuo_efetivo + ajuste_total)))
    linha["erro_media_p"] = abs(linha["media_p_depois"] - linha["media_p_antes"])
    if div_antes > ARREDONDAMENTO * escala_div:
        linha["verificacoes"] = f"{base['teste']},T08"
        if linha["div_depois"]:
            linha["fator_reducao"] = div_antes / linha["div_depois"]
        else:
            linha["observacoes"] = "Divergente final nulo."

    limite_rhs = _limite(escala_rhs, RTOL)
    limite_balanco = _limite(escala_rhs, ATOL)
    limites = dict(div_depois=_limite(escala_div, RTOL),
                   residuo_original=limite_rhs + abs(ajuste_total) + limite_balanco,
                   residuo_efetivo=limite_rhs, erro_identidade=_limite(escala_div, ATOL),
                   erro_balanco_ajuste=limite_balanco,
                   media_phi=_limite(_maximo(phi), ATOL),
                   erro_media_p=ATOL * max(1.0, _maximo(entradas[2]), _maximo(p)))
    if base["teste"] in ("T02", "T03"):
        limites["div_antes"] = _limite(escala_div, ATOL)
    for nome, campo, ref, entrada in zip(CAMPOS, saidas, referencias, (*entradas, None)):
        if ref is not None:
            chave = f"erro_{nome}"
            erro = campo - ref
            linha[chave] = _maximo(erro)
            linha[f"l2_{nome}"] = _l2(erro, grid)
            limites[chave] = _limite_campo(nome, ref, entrada)
    if base["teste"] == "T10":
        linha["erro_idempotencia"] = max(linha["erro_u"], linha["erro_v"])
        linha["dif_div_idempotencia"] = _maximo(div_depois - divergente_original)
        limites["dif_div_idempotencia"] = 2 * limites["div_depois"]
    if base["teste"] == "T07":
        linha["viscoso_esperado"] = _maximo(viscoso)
        linha["viscoso_medido"] = _maximo(p - (entradas[2] + phi))
        linha["erro_viscoso"] = _maximo((p - (entradas[2] + phi)) - viscoso)
        limites["erro_viscoso"] = _limite_campo("p", viscoso, entradas[2])
        if linha["viscoso_esperado"] <= 100 * limites["erro_p"]:
            raise AssertionError("O termo viscoso é pequeno demais para o caso T07.")
    dados = (*saidas, div_depois, residuo, residuo_efetivo)
    return _registrar(linha, limites), dados


def comparar(base, grid, entradas, resultados):
    (hibrido, campos_h), (fft2, campos_f) = resultados
    linha = dict(base, teste="T09", teste_origem=base["teste"], solver="hibrido-fft2")
    limites = {}
    campos = (*CAMPOS, "div", "residuo", "residuo_efetivo")
    entradas_comparadas = (*entradas, None, None, None, None)
    for nome, campo_h, campo_f, entrada in zip(campos, campos_h, campos_f, entradas_comparadas):
        chave = f"dif_{nome}"
        erro = campo_h - campo_f
        linha[chave] = _maximo(erro)
        linha[f"l2_dif_{nome}"] = _l2(erro, grid)
        if nome in CAMPOS:
            referencia = campo_h if _maximo(campo_h) > _maximo(campo_f) else campo_f
            limites[chave] = _limite_campo(nome, referencia, entrada)
        else:
            escala = "escala_div" if nome == "div" else "escala_rhs"
            limites[chave] = _limite(max(hibrido[escala], fft2[escala]), RTOL)
    return _registrar(linha, limites)


def executar_caso(configuracao, grid, preparados):
    teste, malha, dt, re, caso = configuracao
    base = _base(teste, malha, caso, grid, dt, re)
    entradas, referencias, viscoso = campos(caso, grid, dt, re)
    resultados = [medir_projecao(base, grid, entradas, referencias, viscoso, metodo, preparado)
                  for metodo, preparado in zip(METODOS, preparados)]
    linhas = [linha for linha, _ in resultados]
    linhas.append(comparar(base, grid, entradas, resultados))
    if teste == "T04":
        for (_, campos_primeiros), metodo, preparado in zip(resultados, METODOS, preparados):
            u, v, p, *_ = campos_primeiros
            repeticao = dict(base, teste="T10", teste_origem=teste)
            linha, _ = medir_projecao(
                repeticao, grid, (u, v, p), (u, v, None, None), None, metodo, preparado
            )
            linhas.append(linha)
    return linhas


def preparar(grid):
    return tuple(prepare(grid["nx"], grid["ny"], grid["dx"], grid["dy"])
                 for _, prepare, _, _, _ in METODOS)


def main():
    grids = {nome: create_grid(*parametros) for nome, parametros in MALHAS.items()}
    preparados = {nome: preparar(grid) for nome, grid in grids.items()}
    linhas = [compatibilidade(malha) for malha in ("M02", "M03")]
    for configuracao in CASOS:
        malha = configuracao[1]
        linhas.extend(executar_caso(configuracao, grids[malha], preparados[malha]))

    colunas = dict.fromkeys(chave for linha in linhas for chave in linha)
    with CSV.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)

    for linha in linhas:
        print(linha["teste"], linha["malha"], linha["caso"], linha.get("solver", ""),
              linha["status"], linha["observacoes"])
    falhas = sum(linha["status"] != "aprovado" for linha in linhas)
    print(f"{len(linhas)} registros e {falhas} reprovações em {CSV.name}.")
    if falhas:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
