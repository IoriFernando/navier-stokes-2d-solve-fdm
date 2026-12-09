"""Figuras da verificação funcional do solver integrado."""

from pathlib import Path

from experiments.operadores.visualiza_conveccao import CORES, ESTILO, _barra, _mapa

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import numpy as np

FIGURES = Path(__file__).parents[1] / "figures"
ROTULOS = ("A · Uniforme", "B · Difusão", "C · Acoplado")


def _salvar(fig, nome):
    try:
        fig.savefig(FIGURES / "png" / f"{nome}.png", dpi=300)
        fig.savefig(FIGURES / "pdf" / f"{nome}.pdf", metadata={"CreationDate": None, "ModDate": None})
    finally:
        plt.close(fig)
    print(f"figures/png/{nome}.png e figures/pdf/{nome}.pdf")


def _divergencia(caso):
    fig, ax = plt.subplots(figsize=(7.7, 4.7), layout="constrained")
    dados = caso["diagnosticos"][1:]
    tempo = np.array([registro["tempo"] for registro in dados])
    for chave, legenda, cor in (
        ("divergencia_intermediaria", "Antes da projeção", CORES[1]),
        ("divergencia_max", "Depois da projeção", CORES[0]),
    ):
        valores = np.array([registro[chave] for registro in dados])
        ax.semilogy(tempo, np.ma.masked_equal(valores, 0), label=legenda, color=cor)
        if np.any(valores == 0):
            fig.supxlabel("Valores exatamente nulos ficam fora da escala logarítmica", fontsize=9)
    ax.set(xlabel="Tempo $t$", ylabel=r"$\|D_h\mathbf{q}\|_\infty$",
           title="Divergência no caso C · antes e depois da projeção")
    ax.grid(which="major", alpha=0.25)
    ax.legend()
    _salvar(fig, "integracao_divergencia")


def _comparar_casos(casos, campo, titulo, ylabel, arquivo):
    fig, ax = plt.subplots(figsize=(7.7, 4.7), layout="constrained")
    for caso, rotulo, cor, estilo in zip(casos, ROTULOS, (*CORES, "#287856"), (":", "-", "--")):
        dados = caso["diagnosticos"]
        tempo = [registro["tempo"] for registro in dados]
        valores = np.array([registro[campo] for registro in dados])
        if campo == "energia_cinetica":
            valores = valores / valores[0]
        ax.plot(tempo, valores, linestyle=estilo, color=cor, label=rotulo)
    ax.set(xlabel="Tempo $t$", ylabel=ylabel, title=titulo)
    ax.grid(which="major", alpha=0.25)
    ax.legend()
    _salvar(fig, arquivo)


def _momento(caso):
    fig, ax = plt.subplots(figsize=(7.7, 4.7), layout="constrained")
    dados = caso["diagnosticos"]
    tempos = [registro["tempo"] for registro in dados]
    for direcao, cor, estilo in zip(("x", "y"), CORES, ("o-", "s--")):
        chave = f"momento_{direcao}"
        valores = np.array([registro[chave] for registro in dados])
        ax.plot(tempos, valores - valores[0], estilo, color=cor, markevery=8, markersize=3.5,
                label=rf"$M_{direcao}(t)-M_{direcao}(0)$")
    ax.set(xlabel="Tempo $t$", ylabel="Variação da quantidade de movimento")
    fig.suptitle("Conservação da quantidade de movimento · caso C", fontsize=12)
    ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0), useMathText=True)
    ax.grid(which="major", alpha=0.25)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=2)
    _salvar(fig, "integracao_momento")


def _difusao(caso):
    grid, estado = caso["grid"], caso["estado"]
    fig = plt.figure(figsize=(11.4, 4.0), layout="constrained")
    fig.suptitle(r"Difusão periódica · 64 × 64 · $\delta t=0{,}01$ · $t=1$", fontsize=12)
    layout = fig.add_gridspec(1, 5, width_ratios=(1, 1, 0.06, 1, 0.06))
    exato, numerico = caso["exato_h"], estado["u"]
    maximo = max(np.max(np.abs(exato)), np.max(np.abs(numerico)))
    escala = Normalize(-maximo, maximo)
    mapa = _mapa(fig.add_subplot(layout[0, 0]), grid, "u", exato, escala, "RdBu_r",
                 "Solução semidiscreta")
    _mapa(fig.add_subplot(layout[0, 1]), grid, "u", numerico, escala, "RdBu_r", "Solução numérica")
    _barra(fig, mapa, fig.add_subplot(layout[0, 2]), "$u$")
    erro = np.abs(numerico - exato)
    mapa = _mapa(fig.add_subplot(layout[0, 3]), grid, "u", erro, Normalize(0, np.max(erro)),
                 "magma", "Erro absoluto")
    _barra(fig, mapa, fig.add_subplot(layout[0, 4]), "Erro absoluto", cientifica=True)
    _salvar(fig, "integracao_difusao")


def _campos(caso):
    grid, estado = caso["grid"], caso["estado"]
    fig = plt.figure(figsize=(8.0, 10.1), layout="constrained")
    fig.suptitle(r"Campos no caso C · 32 × 24 · de $t=0$ a $t=0{,}8$", fontsize=12)
    layout = fig.add_gridspec(3, 3, width_ratios=(1, 1, 0.055))
    for i, (nome, inicial) in enumerate(zip(("u", "v", "p"), caso["campos"])):
        final = estado[nome]
        if nome == "p":
            inicial = inicial - np.mean(inicial)
        maximo = max(np.max(np.abs(inicial)), np.max(np.abs(final)))
        escala = Normalize(-maximo, maximo)
        mapa = _mapa(fig.add_subplot(layout[i, 0]), grid, nome, inicial, escala, "RdBu_r",
                     f"${nome}$ inicial")
        _mapa(fig.add_subplot(layout[i, 1]), grid, nome, final, escala, "RdBu_r", f"${nome}$ final")
        _barra(fig, mapa, fig.add_subplot(layout[i, 2]), f"${nome}$")
    _salvar(fig, "integracao_campos")


def gerar_figuras(casos):
    """Exporta as figuras usando os diagnósticos e campos medidos."""
    for formato in ("png", "pdf"):
        (FIGURES / formato).mkdir(parents=True, exist_ok=True)
    with plt.rc_context(ESTILO):
        _divergencia(casos[2])
        _comparar_casos(casos, "energia_cinetica", "Evolução da energia cinética", "$E(t)/E(0)$",
                       "integracao_energia")
        _momento(casos[2])
        _comparar_casos(casos, "cfl", "Número de CFL advectivo ao longo do tempo", "CFL", "integracao_cfl")
        _difusao(casos[1])
        _campos(casos[2])
    print(f"Matplotlib {matplotlib.__version__} · NumPy {np.__version__} · backend {matplotlib.get_backend()}")
