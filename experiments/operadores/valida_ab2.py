"""Validação temporal e figuras do AB2 no problema q' = cos(t)."""

import numpy as np

from src.python.time_integration import adams_bashforth


def convergencia():
    """Gera as trajetórias e erros no intervalo [0, 1] para cada passo fixo."""
    erro_anterior = None
    for passos in (20, 40, 80, 160, 320):
        dt = 1.0 / passos
        tempo = np.linspace(0.0, 1.0, passos + 1)
        numerico = np.empty_like(tempo)
        numerico[0] = 0.0
        anterior = None
        for n, atual in enumerate(np.cos(tempo[:-1])):
            numerico[n + 1] = numerico[n] + dt * adams_bashforth(atual, anterior)
            anterior = atual

        exato = np.sin(tempo)
        erros = np.abs(numerico - exato)
        ordem = np.log2(erro_anterior / erros[-1]) if erro_anterior is not None else None
        yield dict(passos=passos, dt=dt, tempo=tempo, numerico=numerico, exato=exato,
                   erros=erros, ordem=ordem)
        erro_anterior = erros[-1]


def _gerar_figuras(resultados):
    from experiments.operadores.visualiza_conveccao import CORES, ESTILO, FIGURES, _salvar

    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator, NullLocator

    for formato in ("png", "pdf"):
        (FIGURES / formato).mkdir(parents=True, exist_ok=True)

    base, fino = resultados[0], resultados[-1]
    passos = [resultado["passos"] for resultado in resultados]
    dt = np.array([resultado["dt"] for resultado in resultados])
    erro_final = np.array([resultado["erros"][-1] for resultado in resultados])
    with plt.rc_context(ESTILO):
        fig, ax = plt.subplots(figsize=(7.4, 4.6), layout="constrained")
        ax.loglog(dt, erro_final, "o-", color=CORES[0], label="Erro final em $t=1$")
        referencia = 2 * erro_final[0] * (dt / dt[0])**2
        ax.loglog(dt, referencia, "--", color="#414b56", label=r"Referência $O(\delta t^2)$")
        ax.set_xticks(dt, [f"1/{n}" for n in passos])
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set(xlabel=r"Passo temporal $\delta t$", ylabel="Erro absoluto final",
               title="Convergência temporal de Adams–Bashforth")
        ax.grid(which="major", alpha=0.25)
        ax.legend()
        _salvar(fig, "ab2_convergencia")

        fig, (ax, detalhe) = plt.subplots(1, 2, figsize=(9.2, 4.5), layout="constrained",
                                          gridspec_kw={"width_ratios": (1.7, 1)})
        fig.suptitle(r"Solução de $q'=\cos(t)$ com partida por Euler", fontsize=12)
        ax.plot(fino["tempo"], fino["exato"], color="#414b56", label=r"Analítica $\sin(t)$")
        ax.plot(base["tempo"], base["numerico"], "o", color=CORES[0], markerfacecolor="white",
                markersize=4, label=rf"Euler + AB2 · $\delta t=1/{base['passos']}$")
        ax.set_xticks(np.linspace(0, 1, 6))
        ax.set(xlabel="Tempo $t$", ylabel="$q(t)$", xlim=(-0.025, 1.025))
        ax.legend(loc="upper left")
        detalhe.plot(0, base["exato"][-1], "D", color="#414b56")
        detalhe.plot(1, base["numerico"][-1], "o", color=CORES[0])
        detalhe.set_xticks((0, 1), ("Analítica", "Numérica"))
        detalhe.set(xlim=(-0.5, 1.5), ylabel="$q(1)$", title="Valores em $t=1$")
        detalhe.yaxis.set_major_locator(MaxNLocator(5))
        detalhe.ticklabel_format(axis="y", style="plain", useOffset=False)
        for painel in (ax, detalhe):
            painel.grid(axis="y", alpha=0.25)
        _salvar(fig, "ab2_solucao")

        fig, ax = plt.subplots(figsize=(7.4, 4.8), layout="constrained")
        cores = plt.get_cmap("viridis")(np.linspace(0.1, 0.8, len(resultados)))
        for resultado, cor in zip(resultados, cores):
            positivo = resultado["erros"] > 0.0
            ax.semilogy(resultado["tempo"][positivo], resultado["erros"][positivo],
                        color=cor, label=rf"$\delta t=1/{resultado['passos']}$")
        ax.set(xlim=(0, 1), xlabel="Tempo $t$", ylabel=r"$|q_{\mathrm{num}}-q_{\mathrm{exato}}|$",
               title="Evolução do erro absoluto de integração")
        ax.grid(which="major", alpha=0.25)
        ax.legend(loc="lower right")
        fig.supxlabel("O erro em t = 0 é exatamente zero", fontsize=9)
        _salvar(fig, "ab2_erro_temporal")

    print(f"Matplotlib {matplotlib.__version__} · NumPy {np.__version__} · backend {matplotlib.get_backend()}")


def main():
    resultados = list(convergencia())
    print("passos dt q_numerico(1) erro_absoluto_final ordem")
    for resultado in resultados:
        ordem = resultado["ordem"]
        ordem_texto = "-" if ordem is None else f"{ordem:.8f}"
        print(f"{resultado['passos']} {resultado['dt']:.9e} {resultado['numerico'][-1]:.12e} "
              f"{resultado['erros'][-1]:.9e} {ordem_texto}")
    _gerar_figuras(resultados)


if __name__ == "__main__":
    main()
