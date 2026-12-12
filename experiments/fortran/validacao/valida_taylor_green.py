"""Validação de Taylor–Green com o solver Fortran (microetapa 10.13).

Reutiliza `experiments/solver/validacao/valida_taylor_green.py` sem alterá-lo.
Durante a execução, substitui apenas `_resolver` por uma versão que integra no
Fortran (`run_component`, ramo `solve_navier_stokes`) a partir das mesmas
condições iniciais amostradas pela `solucao_analitica` do Python. Depois chama
`_espacial`, `_temporal` e `_evolucao`, que aplicam os critérios da etapa 9:
ordens >= 1,9, energia, divergência, momento, pressão média, CFL <= 0,25,
triagem e simetria do modo discreto. `main` do Python não é chamado, para não
sobrescrever o CSV e as figuras da etapa 9.

Critério de trajetória (seção 6.1 da 10.1): erro contra a solução analítica e
ordens de convergência. A comparação com o CSV salvo da etapa 9 é registrada,
sem tolerância nova arbitrada.

Os estados retidos em instantes intermediários vêm de execuções independentes
de 0 a n passos. A trajetória é determinística, e a tabela de diagnósticos de
cada execução curta é conferida bit a bit contra o prefixo da execução longa.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_taylor_green
"""

import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.solver.validacao import valida_taylor_green as tg
from src.python.operators import divergence

SAIDA = Path(__file__).parents[1] / "resultados" / "taylor_green"
DIAGNOSTICOS = ("iteracao", "tempo", "divergencia_intermediaria", "residuo_poisson",
                "divergencia_max", "divergencia_normalizada", "energia_cinetica",
                "momento_x", "momento_y", "cfl", "pressao_media", "u_max", "v_max")
CHAVE = ("caso", "n", "re", "dt", "passos", "iteracao")


def _integrar(u, v, p, grid, dt, re, passos, perfil):
    """Estado (u, v, p) após `passos` passos e tabela de diagnósticos (passos+1, 13)."""
    n_x, n_y = grid["nx"], grid["ny"]
    parametros = dict(nome="solve_navier_stokes", lx=grid["lx"], ly=grid["ly"], nx=n_x, ny=n_y,
                      dt=dt, re=re, n_steps=passos)
    stat, saidas = ponte.executar("run_component", perfil, parametros, entradas=(u, v, p),
                                  formas=[(n_x, n_y)] * 5 + [(len(DIAGNOSTICOS), passos + 1)],
                                  timeout=3600)
    if stat != 0:
        raise AssertionError(f"run_component ({perfil}) devolveu stat={stat}.")
    return dict(u=saidas[0], v=saidas[1], p=saidas[2]), saidas[5].T


def _dados(tabela):
    """Lista de dicts igual à de `_diagnostics`: NaN em t=0 volta a ser None."""
    dados = []
    for linha in tabela:
        dado = {}
        for chave, valor in zip(DIAGNOSTICOS, linha):
            if chave == "iteracao":
                dado[chave] = int(valor)
            elif np.isnan(valor):
                dado[chave] = None
            else:
                dado[chave] = float(valor)
        dados.append(dado)
    return dados


def resolver_fortran(perfil):
    """Versão Fortran de `tg._resolver`, com a mesma assinatura e retorno."""
    def resolver(campos, grid, dt, re, passos, registros):
        u, v, p = (campos[nome] for nome in tg.TEMPORAIS)
        escala_div = np.max(np.abs(u)) / grid["dx"] + np.max(np.abs(v)) / grid["dy"]
        div_inicial = np.max(np.abs(divergence(u, v, grid))) / escala_div
        if div_inicial > tg.TOLERANCIA_DIV:
            raise AssertionError(f"Amostragem inicial incompatível: divergência {div_inicial:.6e}.")
        estado, tabela = _integrar(u, v, p, grid, dt, re, passos, perfil)
        estados = {passos: estado}
        if registros:
            for alvo in sorted({0, *(r for r in registros if 1 <= r < passos)}):
                estados[alvo], parcial = _integrar(u, v, p, grid, dt, re, alvo, perfil)
                if not ponte.bits_iguais(parcial, tabela[:alvo + 1]):
                    raise AssertionError(f"Execução de {alvo} passos difere do prefixo da longa.")
            estados = dict(sorted(estados.items()))
        return estados, _dados(tabela)
    return resolver


def executar_fortran(perfil, caso, n, re, dt, passos, *, registros=()):
    """`tg.executar` (mesmos critérios e retorno) com o solver Fortran."""
    original = tg._resolver
    tg._resolver = resolver_fortran(perfil)
    try:
        return tg.executar(caso, n, re, dt, passos, registros=registros)
    finally:
        tg._resolver = original


def executar_validacao(perfil):
    """Roda os três blocos do Python com o solver Fortran; devolve os casos na ordem do CSV."""
    original = tg._resolver
    tg._resolver = resolver_fortran(perfil)
    try:
        inicio = time.perf_counter()
        espacial, verificacoes = tg._espacial()
        print(f"{perfil}: refinamento espacial concluído.", flush=True)
        temporal, referencias = tg._temporal()
        print(f"{perfil}: refinamento temporal concluído.", flush=True)
        evolucao, triagem = tg._evolucao()
        print(f"{perfil}: evolução e triagem concluídas.", flush=True)
        duracao = time.perf_counter() - inicio
    finally:
        tg._resolver = original
    blocos = dict(espacial=espacial, temporal=temporal, evolucao=evolucao)
    return [*espacial, *verificacoes, *temporal, *referencias, *triagem, *evolucao], blocos, duracao


def _linhas_texto(casos):
    """Linhas do CSV como texto, com o mesmo formato de `tg._salvar_csv`."""
    linhas = [linha for caso in casos for linha in tg._linhas(caso)]
    colunas = tuple(dict.fromkeys(chave for linha in linhas for chave in linha))
    return linhas, colunas


def salvar_csv(casos, caminho):
    linhas, colunas = _linhas_texto(casos)
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)
    return len(linhas)


def _ler_csv(caminho):
    with caminho.open(newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def _numero(texto):
    if texto in ("", None):
        return None
    if texto in ("True", "False"):
        return texto == "True"
    return float(texto)


def _grupo(coluna):
    if coluna.startswith("ordem_mensuravel"):
        return "ordem_mensuravel"
    if coluna.startswith("ordem_"):
        return "ordem"
    if coluna.startswith("l2_cont_"):
        return "l2_continuo"
    if coluna in DIAGNOSTICOS or coluna in ("energia_analitica", "erro_rel_energia"):
        return "diagnostico"
    return "resumo_e_erros"


def comparar(caminho_fortran, caminho_python=tg.CSV):
    """Diferenças por coluna entre os CSVs Fortran e Python, pareados por CHAVE."""
    fortran, python = _ler_csv(caminho_fortran), _ler_csv(caminho_python)
    indice = {tuple(linha[c] for c in CHAVE): linha for linha in python}
    chaves_f = [tuple(linha[c] for c in CHAVE) for linha in fortran]
    faltando = [k for k in chaves_f if k not in indice]
    colunas = [c for c in python[0] if c not in CHAVE]
    resultado = {}
    for coluna in colunas:
        pares = [(_numero(lf.get(coluna)), _numero(indice[k][coluna]))
                 for lf, k in zip(fortran, chaves_f) if k in indice]
        presenca = sum((f is None) != (p is None) for f, p in pares)
        validos = [(f, p) for f, p in pares if f is not None and p is not None]
        if not validos:
            continue
        if isinstance(validos[0][1], bool):
            resultado[coluna] = dict(grupo=_grupo(coluna), n=len(validos), presenca_diferente=presenca,
                                     diferentes=sum(f != p for f, p in validos))
            continue
        f, p = (np.array(lista, dtype=np.float64) for lista in zip(*validos))
        dif = np.abs(f - p)
        escala = float(np.max(np.abs(p)))
        with np.errstate(divide="ignore", invalid="ignore"):
            rel = np.where(p != 0, dif / np.abs(p), np.where(dif == 0, 0.0, np.inf))
        resultado[coluna] = dict(grupo=_grupo(coluna), n=len(validos), presenca_diferente=presenca,
                                 abs_max=float(np.max(dif)),
                                 rel_escala=float(np.max(dif) / escala) if escala else float(np.max(dif)),
                                 rel_ponto_max=float(np.max(rel)),
                                 identicos=int(np.sum(f == p)))
    return dict(linhas_fortran=len(fortran), linhas_python=len(python),
                chaves_ausentes=len(faltando), colunas=resultado)


def _resumo_grupos(colunas):
    grupos = {}
    for coluna, dados in colunas.items():
        g = grupos.setdefault(dados["grupo"], dict(colunas=0, abs_max=0.0, rel_escala_max=0.0,
                                                   diferentes=0, presenca_diferente=0))
        g["colunas"] += 1
        g["presenca_diferente"] += dados["presenca_diferente"]
        if "abs_max" in dados:
            g["abs_max"] = max(g["abs_max"], dados["abs_max"])
            g["rel_escala_max"] = max(g["rel_escala_max"], dados["rel_escala"])
        else:
            g["diferentes"] += dados["diferentes"]
    return grupos


def tabela_ordens(blocos):
    """Ordens espaciais (A) e temporais (B), erros finais e energia (C) por caso."""
    espacial = [dict(n=c["grid"]["nx"], erro=c["erro_espacial"], ordem=c["ordem"]) for c in blocos["espacial"]]
    temporal = [dict(passos=c["passos"], erro=c["erro_temporal"], ordem=c["ordem"],
                     mensuravel=c.get("ordem_mensuravel", {})) for c in blocos["temporal"]]
    evolucao = [dict(re=c["re"], erro_final=c["final"]["erro"], erro_energia_max=float(np.max(c["erro_energia"])),
                     cfl_max=c["resumo"]["cfl_max"], div_norm=c["resumo"]["div_norm"])
                for c in blocos["evolucao"]]
    return dict(espacial=espacial, temporal=temporal, evolucao=evolucao)


def main(perfis=ponte.PERFIS):
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(referencia=str(tg.CSV.relative_to(ponte.ROOT)).replace("\\", "/"), perfis={})
    for perfil in perfis:
        casos, blocos, duracao = executar_validacao(perfil)
        caminho = SAIDA / f"taylor_green_{perfil}.csv"
        linhas = salvar_csv(casos, caminho)
        comparacao = comparar(caminho)
        resumo["perfis"][perfil] = dict(
            criterios_python_atendidos=True, duracao_s=round(duracao, 1), linhas_csv=linhas,
            ordens=tabela_ordens(blocos), grupos=_resumo_grupos(comparacao["colunas"]),
            comparacao=comparacao)
        print(f"{perfil}: critérios de Taylor–Green atendidos; {linhas} linhas; {duracao:.1f} s.")
        for grupo, dados in resumo["perfis"][perfil]["grupos"].items():
            print(f"  {grupo:18s} colunas={dados['colunas']:3d} abs_max={dados['abs_max']:.3e} "
                  f"rel_escala_max={dados['rel_escala_max']:.3e} diferentes={dados['diferentes']} "
                  f"presenca_diferente={dados['presenca_diferente']}")
    (SAIDA / "validacao_taylor_green.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    return resumo


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or ponte.PERFIS)
