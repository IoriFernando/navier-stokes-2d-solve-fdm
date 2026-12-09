"""Validação do solver periódico pela solução bidimensional de Taylor–Green."""

import csv
from pathlib import Path

import numpy as np

from experiments.projection.validation import _l2
from experiments.solver.validacao.valida_integracao import EPS, PERIODO, TOLERANCIA_DIV, _serie
from src.python.convection import convective_terms
from src.python.grid import create_grid
from src.python.navier_stokes import (
    _diagnostics, advance_step, prepare_navier_stokes, solve_navier_stokes,
)
from src.python.operators import divergence, pressure_gradient, vorticity

CSV = Path(__file__).parents[1] / "registros" / "resultado-validacao-taylor-green.csv"
CAMPOS = ("u", "v", "p", "omega")
VELOCIDADES = CAMPOS[:2]
TEMPORAIS = CAMPOS[:3]
MALHAS = (16, 32, 64, 128)
PASSOS_TEMPORAIS = (20, 40, 80, 160, 320)
REYNOLDS = (10, 100, 1000)
INSTANTES = (0, 2.5, 5, 7.5, 10)
FRACAO_ERRO = 0.01
ORDEM_MINIMA = 1.9
TOLERANCIA_TRIAGEM = 1e-4
LIMITE_CFL = 0.25
TOLERANCIA_ENERGIA = 5e-3
FATOR_TRIAGEM_PRESSAO = 1.1


def energia_exata(tempo, re):
    return np.pi**2 * np.exp(-4 * tempo / re)


def solucao_analitica(grid, tempo, re):
    """Amostra as expressões contínuas nas posições nativas de cada campo."""
    a = np.exp(-2 * tempo / re)
    xu, yu = grid["u"]
    xv, yv = grid["v"]
    xp, yp = grid["p"]
    x, y = grid["x_primary"], grid["y_primary"]
    return dict(u=a * np.sin(xu[:, None]) * np.cos(yu),
                v=-a * np.cos(xv[:, None]) * np.sin(yv),
                p=0.25 * a**2 * (np.cos(2 * xp[:, None]) + np.cos(2 * yp)),
                omega=2 * a * np.sin(x[:, None]) * np.sin(y))


def _campos_numericos(estado, grid):
    u, v = estado["u"], estado["v"]
    return dict(u=u, v=v, p=estado["p"], omega=vorticity(u, v, grid))


def erros_l2(numerico, referencia, grid, campos=CAMPOS):
    diferencas = {nome: numerico[nome] - referencia[nome] for nome in campos}
    if "p" in diferencas:
        diferencas["p"] -= np.mean(diferencas["p"])
    return {nome: _l2(erro, grid) for nome, erro in diferencas.items()}


def _resolver(campos, grid, dt, re, passos, registros):
    iniciais = tuple(campos[nome] for nome in TEMPORAIS)
    u, v, _ = iniciais
    escala_div = np.max(np.abs(u)) / grid["dx"] + np.max(np.abs(v)) / grid["dy"]
    div_inicial = np.max(np.abs(divergence(u, v, grid))) / escala_div
    if div_inicial > TOLERANCIA_DIV:
        raise AssertionError(f"Amostragem inicial incompatível: divergência {div_inicial:.6e}.")
    if not registros:
        estado, dados = solve_navier_stokes(*iniciais, grid, dt, re, passos)
        return {passos: estado}, dados

    # Retém só os estados solicitados. O avanço recebe o histórico AB2 anterior.
    estado, dados = solve_navier_stokes(*iniciais, grid, dt, re, 0)
    preparados = prepare_navier_stokes(grid, dt, re)
    estados = {0: estado}
    for passo in range(1, passos + 1):
        estado = advance_step(estado, grid, dt, re, preparados)
        dados.append(_diagnostics(estado, grid, dt))
        if passo in registros or passo == passos:
            estados[passo] = estado
    return estados, dados


def _conservacao(grid, iniciais, dados):
    inicial = dados[0]
    area = grid["lx"] * grid["ly"]
    limite_momento = 64 * EPS * len(dados) * area * max(1.0, inicial["u_max"], inicial["v_max"])
    limite_p = 64 * EPS * max(1.0, np.max(np.abs(iniciais["p"])))
    return dict(
        div_inicial=inicial["divergencia_max"],
        div_inicial_norm=inicial["divergencia_normalizada"],
        div_star=np.max(_serie(dados[1:], "divergencia_intermediaria")),
        div_max=np.max(_serie(dados[1:], "divergencia_max")),
        div_norm=np.max(_serie(dados[1:], "divergencia_normalizada")),
        residuo=np.max(_serie(dados[1:], "residuo_poisson")),
        desvio_mx=np.max(np.abs(_serie(dados, "momento_x") - inicial["momento_x"])),
        desvio_my=np.max(np.abs(_serie(dados, "momento_y") - inicial["momento_y"])),
        limite_momento=limite_momento,
        media_p=np.max(np.abs(_serie(dados, "pressao_media"))),
        limite_p=limite_p,
        cfl_max=np.max(_serie(dados, "cfl")),
    )


def executar(caso, n, re, dt, passos, *, registros=()):
    """Executa um ensaio e mede os erros contínuos nos estados retidos."""
    grid = create_grid(PERIODO, PERIODO, n, n)
    iniciais = solucao_analitica(grid, 0, re)
    estados, dados = _resolver(iniciais, grid, dt, re, passos, registros)
    if len(dados) != passos + 1 or any(dado["iteracao"] != i for i, dado in enumerate(dados)):
        raise AssertionError(f"Contagem de avanços incorreta em {caso}.")
    if not all(np.isfinite(valor) for dado in dados for valor in dado.values() if valor is not None):
        raise AssertionError(f"Diagnóstico não finito em {caso}.")
    medidas = {}
    for passo, estado in estados.items():
        tempo = passo * dt
        numerico = _campos_numericos(estado, grid)
        exato = solucao_analitica(grid, tempo, re)
        erro = erros_l2(numerico, exato, grid)
        if not all(np.isfinite(valor) for valor in erro.values()):
            raise AssertionError(f"Erro não finito em {caso}, passo {passo}.")
        medidas[passo] = dict(tempo=tempo, numerico=numerico, exato=exato, erro=erro)
    energia = _serie(dados, "energia_cinetica")
    energia_ref = energia_exata(_serie(dados, "tempo"), re)
    erro_energia = np.abs(energia / energia_ref - 1)
    resumo = _conservacao(grid, iniciais, dados)
    if (resumo["div_norm"] > TOLERANCIA_DIV or resumo["media_p"] > resumo["limite_p"]
            or max(resumo["desvio_mx"], resumo["desvio_my"]) > resumo["limite_momento"]):
        raise AssertionError(f"Divergência, pressão ou momento fora do limite em {caso}: {resumo}")
    return dict(caso=caso, grid=grid, re=re, dt=dt, passos=passos, diagnosticos=dados, medidas=medidas,
                final=medidas[passos], resumo=resumo, energia_ref=energia_ref, erro_energia=erro_energia)


def _diferencas_brutas(caso, referencia, campos=CAMPOS):
    return erros_l2(caso["final"]["numerico"], referencia["final"]["numerico"], caso["grid"], campos)


def _pressao_extrapolada(caso, refinado):
    return 2 * refinado["final"]["numerico"]["p"] - caso["final"]["numerico"]["p"]


def _ordens(casos, chave, campos):
    casos[0]["ordem"] = {}
    for anterior, atual in zip(casos, casos[1:]):
        atual["ordem"] = {nome: np.log2(anterior[chave][nome] / atual[chave][nome]) for nome in campos}


def _espacial():
    casos, verificacoes = [], []
    for n in MALHAS:
        caso = executar("A", n, 10, 1 / 160, 160)
        refinado = executar("A_dt2", n, 10, 1 / 320, 320)
        fino = executar("A_dt4", n, 10, 1 / 640, 640)
        p = _pressao_extrapolada(caso, refinado)
        p_fino = _pressao_extrapolada(refinado, fino)
        erro_p = erros_l2({"p": p}, caso["final"]["exato"], caso["grid"], ("p",))["p"]
        caso["erro_espacial"] = dict(caso["final"]["erro"], p=erro_p)
        diferencas = _diferencas_brutas(caso, refinado)
        caso["fracao_pressao_bruta"] = diferencas["p"] / caso["final"]["erro"]["p"]
        diferencas["p"] = _l2(p - p_fino, caso["grid"])
        caso["fracao_temporal"] = {nome: diferenca / caso["erro_espacial"][nome]
                                  for nome, diferenca in diferencas.items()}
        if max(caso["fracao_temporal"].values()) > FRACAO_ERRO:
            raise AssertionError(f"Refinamento temporal altera o resultado espacial em {n}².")
        casos.append(caso)
        verificacoes.extend((refinado, fino))
    _ordens(casos, "erro_espacial", CAMPOS)
    if min(caso["ordem"][nome] for caso in casos[2:] for nome in VELOCIDADES) <= ORDEM_MINIMA:
        raise AssertionError("A ordem espacial das velocidades ficou abaixo do critério.")
    return casos, verificacoes


def _autovalor_direcional(h):
    return -4 * (np.sin(h / 2) / h)**2


def _simetria(caso):
    grid, dt, re, n = (caso[chave] for chave in ("grid", "dt", "re", "passos"))
    inicial = solucao_analitica(grid, 0, re)
    h = grid["dx"]
    grad = pressure_gradient(np.cos(h / 2)**2 * inicial["p"], grid)
    conveccao = convective_terms(inicial["u"], inicial["v"], grid)
    desvio = max(_l2(termo - derivada, grid) for termo, derivada in zip(conveccao, grad))
    autovalor = _autovalor_direcional(h)
    ganho = 1 + (2 * dt * autovalor / re) / (1 - dt * autovalor / (2 * re))**2
    difusao = {nome: ganho**n * inicial[nome] for nome in VELOCIDADES}
    erros = erros_l2(caso["final"]["numerico"], difusao, grid, VELOCIDADES)
    if desvio > 64 * EPS * _l2(inicial["u"], grid) or any(
        erros[nome] > 64 * EPS * (n + 1) * _l2(inicial[nome], grid) for nome in VELOCIDADES
    ):
        raise AssertionError("A solução discreta divergiu da evolução difusiva do modo de Taylor–Green.")
    return dict(erro_gradiente=desvio, **{f"erro_adi_{nome}": erros[nome] for nome in VELOCIDADES})


def _temporal():
    casos = [executar("B", 64, 10, 1 / passos, passos) for passos in PASSOS_TEMPORAIS]
    ref = executar("B_ref", 64, 10, 1 / 5120, 5120)
    fina = executar("B_ref_dt2", 64, 10, 1 / 10240, 10240)
    diferenca = _diferencas_brutas(ref, fina, TEMPORAIS)
    grid, re = ref["grid"], ref["re"]
    h = grid["dx"]
    p_inicial = solucao_analitica(grid, 0, re)["p"]
    p_semidiscreto = np.cos(h / 2)**2 * np.exp(4 * _autovalor_direcional(h) / re) * p_inicial
    p_ref = _pressao_extrapolada(ref, fina)
    diferenca_p = erros_l2({"p": p_ref}, {"p": p_semidiscreto}, grid, ("p",))["p"]
    ref["diferenca_ref"] = diferenca
    ref["erro_ref_pressao_extrapolada"] = diferenca_p
    ref["erro_ref_pressao_bruta"] = _l2(ref["final"]["numerico"]["p"] - p_semidiscreto, grid)
    for caso in casos:
        caso["erro_temporal_ref_bruta"] = _diferencas_brutas(caso, ref, TEMPORAIS)
        erro_p = erros_l2(caso["final"]["numerico"], {"p": p_ref}, grid, ("p",))["p"]
        caso["erro_temporal"] = dict(caso["erro_temporal_ref_bruta"], p=erro_p)
        caso["simetria"] = _simetria(caso)
    ref["simetria"] = _simetria(ref)
    _ordens(casos, "erro_temporal", TEMPORAIS)
    incerteza = dict(diferenca, p=diferenca_p)
    for nome in TEMPORAIS:
        piso = 100 * EPS * _l2(ref["final"]["numerico"][nome], ref["grid"])
        menor_erro = min(caso["erro_temporal"][nome] for caso in casos)
        if incerteza[nome] > FRACAO_ERRO * menor_erro:
            raise AssertionError(f"Referência temporal insuficiente para {nome}.")
        mensuraveis = []
        for anterior, atual in zip(casos, casos[1:]):
            mensuravel = min(anterior["erro_temporal"][nome], atual["erro_temporal"][nome]) > max(
                piso, incerteza[nome] / FRACAO_ERRO
            )
            atual.setdefault("ordem_mensuravel", {})[nome] = mensuravel
            if mensuravel:
                mensuraveis.append(atual["ordem"][nome])
        if nome in VELOCIDADES and (not mensuraveis or min(mensuraveis) <= ORDEM_MINIMA):
            raise AssertionError(f"A ordem temporal de {nome} ficou abaixo do critério.")
    return casos, (ref, fina)


def _evolucao():
    dt = 0.01
    triagem = []
    for re in REYNOLDS:
        caso = executar("C_triagem", 64, re, dt, 100)
        refinado = executar("C_triagem_dt2", 64, re, dt / 2, 200)
        caso["diferenca_relativa"] = {nome: erro / _l2(refinado["final"]["numerico"][nome], caso["grid"])
                                     for nome, erro in _diferencas_brutas(caso, refinado).items()}
        # A pressão bruta tem defasagem de meio passo. Ao reduzir dt à metade,
        # a variação relativa esperada da amplitude é aproximadamente dt/Re.
        limite_p = FATOR_TRIAGEM_PRESSAO * dt / re
        caso["limite_triagem_pressao"] = limite_p
        if (max(caso["diferenca_relativa"][nome] for nome in ("u", "v", "omega")) > TOLERANCIA_TRIAGEM
                or caso["diferenca_relativa"]["p"] > limite_p
                or caso["resumo"]["cfl_max"] > LIMITE_CFL):
            raise AssertionError(f"Passo proposto não atende à triagem em Re={re}.")
        triagem.extend((caso, refinado))
    registros = {round(t / dt) for t in INSTANTES}
    casos = [executar("C", 64, re, dt, max(registros), registros=registros) for re in REYNOLDS]
    for caso in casos:
        energia = _serie(caso["diagnosticos"], "energia_cinetica")
        if (np.any(np.diff(energia) > 64 * EPS * energia[0])
                or np.max(caso["erro_energia"]) > TOLERANCIA_ENERGIA
                or caso["resumo"]["cfl_max"] > LIMITE_CFL):
            raise AssertionError(f"Evolução energética ou CFL fora do critério em Re={caso['re']}.")
    return casos, triagem


def _linhas(caso):
    for dado, energia, erro_energia in zip(caso["diagnosticos"], caso["energia_ref"], caso["erro_energia"]):
        passo = dado["iteracao"]
        linha = dict(caso=caso["caso"], n=caso["grid"]["nx"], h=caso["grid"]["dx"], re=caso["re"],
                     dt=caso["dt"], passos=caso["passos"], **dado,
                     energia_analitica=energia, erro_rel_energia=erro_energia)
        if passo in caso["medidas"]:
            linha.update({f"l2_cont_{nome}": valor for nome, valor in caso["medidas"][passo]["erro"].items()})
        if passo == caso["passos"]:
            linha.update(caso["resumo"])
            for chave in ("erro_espacial", "erro_temporal", "erro_temporal_ref_bruta", "ordem", "ordem_mensuravel", "fracao_temporal",
                          "diferenca_ref", "diferenca_relativa"):
                linha.update({f"{chave}_{nome}": valor for nome, valor in caso.get(chave, {}).items()})
            for chave in ("fracao_pressao_bruta", "erro_ref_pressao_extrapolada",
                          "erro_ref_pressao_bruta", "limite_triagem_pressao"):
                if chave in caso:
                    linha[chave] = caso[chave]
            linha.update(caso.get("simetria", {}))
        yield linha


def _salvar_csv(casos):
    linhas = [linha for caso in casos for linha in _linhas(caso)]
    colunas = tuple(dict.fromkeys(chave for linha in linhas for chave in linha))
    with CSV.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)
    return len(linhas)


def main():
    from experiments.solver.validacao.visualiza_taylor_green import gerar_figuras

    espacial, verificacoes = _espacial()
    print("Refinamento espacial concluído.", flush=True)
    temporal, referencias = _temporal()
    print("Refinamento temporal e confirmação da referência concluídos.", flush=True)
    evolucao, triagem = _evolucao()
    linhas = _salvar_csv([*espacial, *verificacoes, *temporal, *referencias, *triagem, *evolucao])
    gerar_figuras(espacial, temporal, evolucao)
    print(f"{linhas} registros de diagnósticos em {CSV.name}. Critérios de Taylor–Green atendidos.")


if __name__ == "__main__":
    main()
