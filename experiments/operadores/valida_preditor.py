"""Experimentos de difusão e fatoração ADI do preditor de velocidades."""

import numpy as np

from src.python.adi import prepare_adi
from src.python.convection import convective_terms
from src.python.grid import create_grid
from src.python.predictor import predictor

PASSOS = (10, 20, 40, 80, 160)
RE = 10.0
TOLERANCIA_RESIDUO = 1e-12


def difusao():
    """Gera o refinamento temporal em malha fixa com um modo puro em y."""
    grid = create_grid(2 * np.pi, 2 * np.pi, 64, 64)
    forma = grid["nx"], grid["ny"]
    inicial = np.broadcast_to(np.sin(grid["u"][1]), forma)
    p = np.zeros(forma)
    area = grid["dx"] * grid["dy"]
    norma_modo = np.sum(inicial**2)
    dy = grid["dy"]
    autovalor = -4 * np.sin(dy / 2)**2 / dy**2
    erro_anterior = None
    for passos in PASSOS:
        dt = 1.0 / passos
        preparado = prepare_adi(grid, dt, kappa=1.0 / RE)
        tempo = np.linspace(0.0, 1.0, passos + 1)
        amplitudes = np.empty_like(tempo)
        amplitudes[0] = 1.0
        u, v = inicial, np.zeros(forma)
        hu, hv = None, None
        for n in range(passos):
            u, v, hu, hv = predictor(u, v, p, hu, hv, grid, dt, RE, prepared=preparado)
            amplitudes[n + 1] = np.sum(u * inicial) / norma_modo

        amplitude_h = np.exp(autovalor * tempo / RE)
        exato_h = amplitude_h[-1] * inicial
        exato_continuo = np.exp(-tempo[-1] / RE) * inicial
        erro_h = np.sqrt(area * np.sum((u - exato_h)**2))
        erro_continuo = np.sqrt(area * np.sum((u - exato_continuo)**2))
        ordem = np.log2(erro_anterior / erro_h) if erro_anterior is not None else None
        yield dict(dt=dt, passos=passos, grid=grid, tempo=tempo, amplitudes=amplitudes,
                   amplitude_h=amplitude_h, u=u, v_max=np.max(np.abs(v)), exato_h=exato_h,
                   erro_h=erro_h, erro_continuo=erro_continuo, ordem=ordem)
        erro_anterior = erro_h


def caso_adi():
    """Retorna campos periódicos fixos, com pressão e modos mistos em x e y."""
    grid = create_grid(2.3, 1.7, 8, 6)
    x_u, y_u = grid["u"]
    x_v, y_v = grid["v"]
    x_p, y_p = grid["p"]
    x_u, x_v, x_p = (2 * np.pi * x[:, None] / grid["lx"] for x in (x_u, x_v, x_p))
    y_u, y_v, y_p = (2 * np.pi * y / grid["ly"] for y in (y_u, y_v, y_p))
    u = 0.35 + 0.45 * np.sin(x_u) * np.cos(y_u) + 0.12 * np.sin(2 * y_u)
    v = -0.2 + 0.25 * np.cos(2 * x_v) * np.sin(y_v) + 0.18 * np.cos(x_v)
    p = 0.22 * np.sin(x_p) * np.sin(y_p) + 0.13 * np.cos(2 * x_p + y_p)
    historico = convective_terms(0.8 * u - 0.12, 1.12 * v + 0.04, grid)
    return grid, (u, v, p), historico


def matrizes_direcionais(grid):
    """Matrizes densas das segundas diferenças para a referência independente."""
    matrizes = []
    for n, h in ((grid["nx"], grid["dx"]), (grid["ny"], grid["dy"])):
        i = np.arange(n)
        matriz = -2.0 * np.eye(n)
        matriz[i, (i - 1) % n] = 1.0
        matriz[i, (i + 1) % n] = 1.0
        matrizes.append(matriz / h**2)
    return tuple(matrizes)


def referencia_rhs(campos, termos, historico, grid, matrizes, dt, re):
    """Monta b com índices por módulo e aplicação das matrizes de referência."""
    u, v, p = campos
    dxx, dyy = matrizes
    i = (np.arange(grid["nx"]) - 1) % grid["nx"]
    j = (np.arange(grid["ny"]) - 1) % grid["ny"]
    gx = (p - p[i, :]) / grid["dx"]
    gy = (p - p[:, j]) / grid["dy"]
    rhs = []
    for q, grad, atual, anterior in zip((u, v), (gx, gy), termos, historico):
        explicito = atual if anterior is None else 1.5 * atual - 0.5 * anterior
        difusivo = dxx @ q + q @ dyy.T
        rhs.append(dt * (-grad + explicito + difusivo / re))
    return tuple(rhs)


def fatoracao():
    """Mede ambos os resíduos mantendo os campos, a malha e o histórico fixos."""
    grid, campos, historico = caso_adi()
    u, v, p = campos
    termos = convective_terms(u, v, grid)
    dxx, dyy = matrizes_direcionais(grid)
    for passos in PASSOS:
        dt = 1.0 / passos
        alpha = dt / (2 * RE)
        ax = np.eye(grid["nx"]) - alpha * dxx
        ay = np.eye(grid["ny"]) - alpha * dyy
        rhs = referencia_rhs(campos, termos, historico, grid, (dxx, dyy), dt, RE)
        u_star, v_star, _, _ = predictor(u, v, p, *historico, grid, dt, RE)
        for componente, delta, b in zip(("u", "v"), (u_star - u, v_star - v), rhs):
            fat = ax @ delta @ ay.T - b
            dyy_delta = delta @ dyy.T
            helm = delta - alpha * (dxx @ delta + dyy_delta) - b
            misto = alpha**2 * (dxx @ dyy_delta)
            identidade = fat - (helm + misto)
            normas = {nome: np.max(np.abs(campo)) for nome, campo in (
                ("rhs", b), ("fatorado", fat), ("helmholtz", helm),
                ("misto", misto), ("identidade", identidade),
            )}
            yield dict(dt=dt, componente=componente, **normas)


def _gerar_figuras(difusoes, residuos):
    from experiments.operadores.visualiza_conveccao import (
        CORES, ESTILO, FIGURES, _barra, _mapa, _salvar,
    )

    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.colors import Normalize
    from matplotlib.ticker import NullLocator

    for formato in ("png", "pdf"):
        (FIGURES / formato).mkdir(parents=True, exist_ok=True)

    dt = np.array([caso["dt"] for caso in difusoes])
    erros = [caso["erro_h"] for caso in difusoes]
    rotulos = [f"1/{caso['passos']}" for caso in difusoes]
    amostra = difusoes[0]
    grid = amostra["grid"]
    contexto = rf"Difusão isolada · 64 × 64 · $\delta t=1/{amostra['passos']}$ · $\mathrm{{Re}}={RE:g}$"
    with plt.rc_context(ESTILO):
        fig, ax = plt.subplots(figsize=(7.5, 4.6), layout="constrained")
        ax.loglog(dt, erros, "o-", color=CORES[0], label="Erro contra a solução semidiscreta")
        ax.loglog(dt, 2 * erros[0] * (dt / dt[0])**2, "--", color="#414b56",
                  label=r"Referência $O(\delta t^2)$")
        ax.set_xticks(dt, rotulos)
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set(xlabel=r"Passo temporal $\delta t$", ylabel=r"Erro $L_2$ de $u$ em $t=1$",
               title="Convergência temporal do preditor na difusão isolada")
        ax.grid(which="major", alpha=0.25)
        ax.legend()
        _salvar(fig, "preditor_convergencia")

        fig = plt.figure(figsize=(11.4, 4.0), layout="constrained")
        fig.suptitle(contexto + " · $t=1$", fontsize=12)
        layout = fig.add_gridspec(1, 5, width_ratios=(1, 1, 0.06, 1, 0.06))
        ref, numerico = amostra["exato_h"], amostra["u"]
        maximo = max(np.max(np.abs(ref)), np.max(np.abs(numerico)))
        escala = Normalize(-maximo, maximo)
        mapa = _mapa(fig.add_subplot(layout[0, 0]), grid, "u", ref, escala, "RdBu_r",
                     "Solução exata semidiscreta")
        _mapa(fig.add_subplot(layout[0, 1]), grid, "u", numerico, escala, "RdBu_r", "Solução numérica")
        _barra(fig, mapa, fig.add_subplot(layout[0, 2]), "$u$")
        erro = np.abs(numerico - ref)
        mapa_erro = _mapa(fig.add_subplot(layout[0, 3]), grid, "u", erro,
                          Normalize(0, np.max(erro)), "magma", "Erro absoluto")
        _barra(fig, mapa_erro, fig.add_subplot(layout[0, 4]), "Erro absoluto", cientifica=True)
        _salvar(fig, "preditor_comparacao")

        fig, (ax, detalhe) = plt.subplots(1, 2, figsize=(9.8, 4.3), layout="constrained")
        fig.suptitle(contexto, fontsize=12)
        tempo = amostra["tempo"]
        ax.plot(tempo, amostra["amplitude_h"], color="#414b56", label="Solução semidiscreta")
        ax.plot(tempo, amostra["amplitudes"], "o", color=CORES[0], markerfacecolor="white",
                markersize=4.5, label="Preditor")
        ax.set(xlabel="Tempo $t$", ylabel="Amplitude relativa", title="Decaimento do modo em $y$")
        ax.legend()
        detalhe.plot(tempo, amostra["amplitude_h"] - amostra["amplitudes"], "o-", color=CORES[0])
        detalhe.set(xlabel="Tempo $t$", ylabel=r"$A_h(t)-A_{\mathrm{num}}(t)$",
                    title="Diferença de amplitude")
        detalhe.ticklabel_format(axis="y", style="sci", scilimits=(0, 0), useMathText=True)
        for painel in (ax, detalhe):
            painel.grid(axis="y", alpha=0.25)
        _salvar(fig, "preditor_dissipacao")

        fig, ax = plt.subplots(figsize=(8.0, 5.1), layout="constrained")
        for componente, cor in zip(("u", "v"), CORES):
            casos = [caso for caso in residuos if caso["componente"] == componente]
            for chave, estilo, nome in (("fatorado", "o-", "Fatorado"), ("helmholtz", "s--", "Helmholtz")):
                ax.loglog([caso["dt"] for caso in casos], [caso[chave] / caso["rhs"] for caso in casos],
                          estilo, color=cor, label=f"{nome} · ${componente}$")
        ax.axhline(TOLERANCIA_RESIDUO, linestyle=":", color="#414b56", label="Limite do fatorado")
        ax.set_xticks(dt, rotulos)
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set(xlabel=r"Passo temporal $\delta t$", ylabel=r"$\|R\|_\infty / \|b\|_\infty$",
               title=f"Resíduos com campos fixos · 8 × 6 · Re = {RE:g}")
        ax.grid(which="major", alpha=0.25)
        ax.legend(loc="center right")
        _salvar(fig, "preditor_residuos_adi")
    print(f"Matplotlib {matplotlib.__version__} · NumPy {np.__version__} · backend {matplotlib.get_backend()}")


def main():
    difusoes = list(difusao())
    residuos = list(fatoracao())
    print("dt L2_semidiscreto L2_continuo ordem max_v amplitude_final")
    for caso in difusoes:
        ordem = "-" if caso["ordem"] is None else f"{caso['ordem']:.8f}"
        print(f"{caso['dt']:.8f} {caso['erro_h']:.9e} {caso['erro_continuo']:.9e} "
              f"{ordem} {caso['v_max']:.9e} {caso['amplitudes'][-1]:.12e}")
    print("dt componente rhs R_fatorado R_helmholtz termo_misto erro_identidade")
    for caso in residuos:
        print(f"{caso['dt']:.8f} {caso['componente']}",
              *(f"{caso[k]:.9e}" for k in ("rhs", "fatorado", "helmholtz", "misto", "identidade")))
    _gerar_figuras(difusoes, residuos)


if __name__ == "__main__":
    main()
