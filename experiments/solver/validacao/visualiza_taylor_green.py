"""Figuras científicas da validação de Taylor–Green em PNG e PDF vetorial."""

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import Normalize

from experiments.operadores.visualiza_conveccao import CORES, ESTILO, _barra, _mapa
from experiments.solver.validacao.valida_integracao import _serie
from experiments.solver.validacao.valida_taylor_green import CAMPOS, LIMITE_CFL, TEMPORAIS
from experiments.solver.validacao.visualiza_integracao import FIGURES, _salvar

CORES_RE = (*CORES, "#287856")
ROTULOS = dict(u="$u$", v="$v$", p="$p$", omega=r"$\omega$")


def _convergencia(casos, espacial):
    fig, ax = plt.subplots(figsize=(7.4, 4.6), layout="constrained")
    if espacial:
        x = np.array([caso["grid"]["dx"] for caso in casos])
        campos, chave = CAMPOS, "erro_espacial"
        eixo, titulo, arquivo = "Espaçamento $h$", "Convergência espacial", "convergencia_espacial"
        legenda_p = "$p$ extrapolada"
        ordem = r"$O(h^2)$"
    else:
        x = np.array([caso["dt"] for caso in casos])
        campos, chave = TEMPORAIS, "erro_temporal"
        eixo, titulo, arquivo = r"Passo temporal $\Delta t$", "Convergência temporal", "convergencia_temporal"
        legenda_p = "$p$ bruta · referência refinada"
        ordem = r"$O(\Delta t^2)$"
    for nome, cor, estilo in zip(campos, (*CORES_RE, "#74469b"), ("o-", "x:", "s-", "D-")):
        rotulo = legenda_p if nome == "p" else ROTULOS[nome]
        ax.loglog(x, [caso[chave][nome] for caso in casos], estilo, color=cor,
                  label=rotulo, markersize=5, linewidth=1.4)
    ref = 0.55 * casos[0][chave]["u"] * (x / x[0])**2
    ax.loglog(x, ref, "--", color="#414b56", label=f"Referência {ordem}")
    if espacial:
        ax.loglog(x, [caso["final"]["erro"]["p"] for caso in casos], "^:", color="#51665e",
                  label="$p$ bruta", markersize=5)
    ax.set(xlabel=f"{eixo} (adimensional)", ylabel=r"Erro $L_2$ discreto integral",
           title=f"Taylor–Green · {titulo} · $Re=10$ e $t=1$")
    ax.grid(which="major", alpha=0.25)
    ax.legend(ncols=2)
    _salvar(fig, f"taylor_green_{arquivo}")


def _campos(caso, componentes, nome):
    grid, final = caso["grid"], caso["final"]
    n_linhas = len(componentes)
    fig = plt.figure(figsize=(11.0, 3.0 * n_linhas + 0.8), layout="constrained")
    fig.suptitle(f"Taylor–Green · {nome.capitalize()} em $t={final['tempo']:g}$"
                 f" · $Re={caso['re']}$ · {grid['nx']} × {grid['ny']}")
    layout = fig.add_gridspec(n_linhas, 5, width_ratios=(1, 1, 0.055, 1, 0.055))
    for i, componente in enumerate(componentes):
        exato, numerico = (final[chave][componente] for chave in ("exato", "numerico"))
        if componente == "p":
            exato = exato - np.mean(exato)
            numerico = numerico - np.mean(numerico)
        simbolo = ROTULOS[componente]
        maximo = max(np.max(np.abs(exato)), np.max(np.abs(numerico)))
        escala = Normalize(-maximo, maximo)
        mapa = _mapa(fig.add_subplot(layout[i, 0]), grid, componente, exato, escala, "RdBu_r",
                     f"{simbolo} · solução analítica")
        _mapa(fig.add_subplot(layout[i, 1]), grid, componente, numerico, escala, "RdBu_r",
              f"{simbolo} · solução numérica")
        _barra(fig, mapa, fig.add_subplot(layout[i, 2]), simbolo)
        erro = np.abs(numerico - exato)
        mapa = _mapa(fig.add_subplot(layout[i, 3]), grid, componente, erro,
                     Normalize(0, np.max(erro)), "magma", "Erro absoluto")
        _barra(fig, mapa, fig.add_subplot(layout[i, 4]), f"Erro em {simbolo}", cientifica=True)
    arquivo = "pressao" if componentes == ("p",) else "velocidades"
    _salvar(fig, f"taylor_green_{arquivo}")


def _vorticidade(casos):
    fig = plt.figure(figsize=(13.0, 7.7), layout="constrained")
    fig.suptitle("Taylor–Green · Vorticidade ao longo do tempo\n"
                 "Cores para a solução numérica e linhas para isolinhas analíticas")
    layout = fig.add_gridspec(3, 6, width_ratios=(1, 1, 1, 1, 1, 0.07))
    wmax = max(np.max(np.abs(amostra[chave]["omega"])) for caso in casos
               for amostra in caso["medidas"].values() for chave in ("exato", "numerico"))
    niveis = np.linspace(-wmax, wmax, 33)
    for i, caso in enumerate(casos):
        grid = caso["grid"]
        x = np.r_[grid["x_primary"], grid["lx"]]
        y = np.r_[grid["y_primary"], grid["ly"]]
        for j, amostra in enumerate(caso["medidas"].values()):
            ax = fig.add_subplot(layout[i, j])
            exato = np.pad(amostra["exato"]["omega"], ((0, 1), (0, 1)), mode="wrap").T
            numerico = np.pad(amostra["numerico"]["omega"], ((0, 1), (0, 1)), mode="wrap").T
            mapa = ax.contourf(x, y, numerico, niveis, cmap="RdBu_r", antialiased=False)
            nivel = 0.5 * np.max(np.abs(exato))
            ax.contour(x, y, exato, levels=(-nivel, nivel), colors="#222222",
                       linestyles=("--", "-"), linewidths=0.8)
            marcas = (0, np.pi, 2 * np.pi)
            rotulos = ("0", r"$\pi$", r"$2\pi$")
            ax.set_xticks(marcas, rotulos if i == 2 else [])
            ax.set_yticks(marcas, rotulos if j == 0 else [])
            ax.set_aspect("equal")
            if i == 0:
                t = f"{amostra['tempo']:g}".replace(".", ",")
                ax.set_title(f"$t={t}$")
            if j == 0:
                ax.set_ylabel(f"$Re={caso['re']}$\n$y$")
            if i == 2:
                ax.set_xlabel("$x$")
    _barra(fig, mapa, fig.add_subplot(layout[:, -1]), r"$\omega$")
    _salvar(fig, "taylor_green_vorticidade")


def _energia(casos):
    fig, (ax, erro) = plt.subplots(1, 2, figsize=(10.5, 4.3), layout="constrained")
    for caso, cor in zip(casos, CORES_RE):
        dados = caso["diagnosticos"]
        t, energia = (_serie(dados, chave) for chave in ("tempo", "energia_cinetica"))
        ax.semilogy(t, caso["energia_ref"] / energia[0], "-", color=cor, label=f"$Re={caso['re']}$")
        ax.semilogy(t, energia / energia[0], "o", color=cor, markevery=100, fillstyle="none", markersize=4)
        erro.plot(t, 100 * caso["erro_energia"], color=cor, label=f"$Re={caso['re']}$")
    ax.plot([], [], "k-", label="Analítica")
    ax.plot([], [], "ko", fillstyle="none", markersize=4, label="Numérica")
    ax.set(xlabel="Tempo $t$", ylabel="$E(t)/E(0)$", title="Decaimento da energia cinética")
    erro.set(xlabel="Tempo $t$", ylabel="Erro relativo (%)", title="Erro de energia em relação à solução analítica")
    for painel in (ax, erro):
        painel.legend()
        painel.grid(alpha=0.25)
    _salvar(fig, "taylor_green_energia")


def _conservacao(casos):
    fig_div, eixos_div = plt.subplots(3, 1, figsize=(8.0, 7.5), sharex=True, sharey=True, layout="constrained")
    fig_m, eixos_m = plt.subplots(3, 1, figsize=(8.0, 7.5), sharex=True, layout="constrained")
    for caso, div, momento in zip(casos, eixos_div, eixos_m):
        dados = caso["diagnosticos"]
        t = _serie(dados, "tempo")
        for chave, rotulo, cor in zip(("divergencia_intermediaria", "divergencia_max"),
                                     ("Antes da projeção", "Depois da projeção"), CORES):
            valores = _serie(dados[1:], chave)
            div.semilogy(t[1:], np.ma.masked_equal(valores, 0), color=cor, label=rotulo, linewidth=1)
        for direcao, cor in zip(("x", "y"), CORES):
            valores = _serie(dados, f"momento_{direcao}")
            momento.plot(t, valores - valores[0], color=cor, label=rf"$M_{direcao}(t)-M_{direcao}(0)$",
                         linewidth=1)
        momento.ticklabel_format(axis="y", style="sci", scilimits=(0, 0), useMathText=True)
        for painel in (div, momento):
            painel.set_title(f"$Re={caso['re']}$", loc="right")
            painel.grid(alpha=0.25)
    fig_div.suptitle("Taylor–Green · Divergência antes e depois da projeção")
    fig_div.supylabel(r"Módulo máximo $\|D_h\mathbf{q}\|_\infty$")
    fig_m.suptitle("Taylor–Green · Conservação da quantidade de movimento")
    fig_m.supylabel("Desvio em relação ao instante inicial")
    for eixos in (eixos_div, eixos_m):
        eixos[-1].set_xlabel("Tempo $t$")
        eixos[0].legend(loc="upper center", bbox_to_anchor=(0.5, 1.32), ncols=2)
    _salvar(fig_div, "taylor_green_divergencia")
    _salvar(fig_m, "taylor_green_momento")


def _cfl(casos):
    fig, ax = plt.subplots(figsize=(7.4, 4.6), layout="constrained")
    for caso, cor in zip(casos, CORES_RE):
        dados = caso["diagnosticos"]
        ax.plot(_serie(dados, "tempo"), _serie(dados, "cfl"), color=cor, label=f"$Re={caso['re']}$")
    ax.axhline(LIMITE_CFL, linestyle="--", color="#414b56", label="Limite da triagem")
    ax.set(xlabel="Tempo $t$", ylabel="CFL (adimensional)", title="Taylor–Green · CFL advectivo")
    ax.grid(alpha=0.25)
    ax.legend()
    _salvar(fig, "taylor_green_cfl")


def gerar_figuras(espacial, temporal, evolucao):
    """Exporta as nove figuras a partir dos resultados efetivamente medidos."""
    for formato in ("png", "pdf"):
        (FIGURES / formato).mkdir(parents=True, exist_ok=True)
    with plt.rc_context(ESTILO):
        _convergencia(espacial, espacial=True)
        _convergencia(temporal, espacial=False)
        _campos(evolucao[0], ("u", "v"), "velocidades")
        _campos(evolucao[0], ("p",), "pressão")
        _vorticidade(evolucao)
        _energia(evolucao)
        _conservacao(evolucao)
        _cfl(evolucao)
