"""Figuras reproduzíveis da validação do método de projeção (microetapa 7.5)."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import LogFormatterSciNotation, LogLocator, MaxNLocator, ScalarFormatter
import numpy as np

from experiments.projection.validation import CAMPOS, CASOS, CSV, MALHAS, campos, preparar
from src.python.grid import create_grid
from src.python.operators import divergence
from src.python.projection import project_velocity

FIGURES = Path(__file__).with_name("figures")
DPI = 300
AZUL = "#17658a"
VERMELHO = "#a3432f"
VERDE = "#287856"
CINZA = "#3c4752"
SOLVERS = {"hibrido": "Híbrido", "fft2": "FFT2"}
ESTILO = {
    "font.family": "DejaVu Sans",
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "pdf.fonttype": 42,
    "axes.spines.top": False,
    "axes.spines.right": False,
}


def _numero(valor):
    return f"{float(valor):g}".replace(".", ",")


def _caso(teste, malha):
    configuracao = next(item for item in CASOS if item[:2] == (teste, malha))
    _, _, dt, re, nome = configuracao
    grid = create_grid(*MALHAS[malha])
    entradas, referencia, _ = campos(nome, grid, dt, re)
    return grid, dt, re, entradas, referencia


def _parametros(teste, malha, grid, dt, re):
    return (f"{teste} · {malha} · {grid['nx']} × {grid['ny']} · "
            f"domínio {_numero(grid['lx'])} × {_numero(grid['ly'])} · "
            f"Δt = {_numero(dt)} · Re = {_numero(re)}")


def _cabecalho(fig, titulo, contexto):
    fig.suptitle(f"{titulo}\n{contexto}", fontsize=12, linespacing=1.45)


def _salvar(fig, nome):
    fig.savefig(FIGURES / "png" / f"{nome}.png", dpi=DPI)
    fig.savefig(FIGURES / "pdf" / f"{nome}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    print(f"png/{nome}.png e pdf/{nome}.pdf")


def _espacial(ax, grid, titulo):
    ax.set(title=titulo, xlabel="$x$", ylabel="$y$", xlim=(0, grid["lx"]),
           ylim=(0, grid["ly"]), aspect="equal")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(MaxNLocator(5))


def _mapas(fig, eixos, grid, paineis, legenda, *, escala="linear", local="p"):
    """Desenha células sem suavização e partilha a escala entre os painéis."""
    campos_plot = [campo for _, campo in paineis]
    if escala == "simetrica":
        maximo = max(np.max(np.abs(campo)) for campo in campos_plot)
        minimo, paleta = -maximo, "RdBu_r"
    else:
        maximo = max(np.max(campo) for campo in campos_plot)
        minimo = 0.0 if escala == "erro" else min(np.min(campo) for campo in campos_plot)
        paleta = "magma" if escala == "erro" else "viridis"

    x, y = grid[local]
    borda_x = x[0] + (np.arange(x.size + 1 + (local == "u")) - 0.5) * grid["dx"]
    borda_y = y[0] + (np.arange(y.size + 1 + (local == "v")) - 0.5) * grid["dy"]
    norm = Normalize(minimo, maximo)
    for ax, (titulo, campo) in zip(eixos, paineis):
        # Fechar a face periódica apenas no desenho dos campos nativos u e v.
        if local != "p":
            campo = np.pad(campo, ((0, local == "u"), (0, local == "v")), mode="wrap")
        mapa = ax.pcolormesh(borda_x, borda_y, campo.T, cmap=paleta, norm=norm, shading="flat",
                            edgecolors="face", linewidth=0.15)
        _espacial(ax, grid, titulo)

    formato = ScalarFormatter(useMathText=True)
    formato.set_powerlimits((-2, 2))
    barra = fig.colorbar(mapa, ax=list(eixos), shrink=0.85, label=legenda, format=formato,
                         pad=0.025)
    if minimo == maximo:
        barra.set_ticks([minimo])
    barra.solids.set_rasterized(False)
    barra.solids.set_edgecolor("face")


def _centros(u, v):
    """Média das duas faces periódicas adjacentes a cada centro, para desenho."""
    return 0.5 * (u + np.roll(u, -1, axis=0)), 0.5 * (v + np.roll(v, -1, axis=1))


def _vetores(eixos, grid, paineis):
    campos_centro = [_centros(*campo[:2]) for _, campo in paineis]
    modulo = max(np.max(np.hypot(u, v)) for u, v in campos_centro)
    escala = modulo / (0.8 * min(grid["dx"], grid["dy"])) if modulo else 1.0
    x, y = grid["p"]
    for ax, (titulo, _), (u, v) in zip(eixos, paineis, campos_centro):
        ax.quiver(x, y, u.T, v.T, angles="xy", scale_units="xy", scale=escala,
                  pivot="mid", color=AZUL, minlength=0)
        _espacial(ax, grid, titulo)


def _velocidades(contexto, grid, entradas, hibrido, fft2, referencia):
    fig, eixos = plt.subplots(1, 4, figsize=(12, 3.4), layout="constrained")
    _cabecalho(fig, "Campos vetoriais de velocidades", contexto)
    _vetores(eixos, grid, [("Intermediário", entradas), ("Corrigido · híbrido", hibrido),
                          ("Corrigido · FFT2", fft2), ("Solenoidal de referência", referencia)])
    fig.supxlabel("Escala comum das setas nos quatro painéis", fontsize=9)
    _salvar(fig, "01-velocidades")


def _duas_fileiras(fig, n_topo, n_base):
    fileiras = fig.add_gridspec(2, 1)
    return (fileiras[0].subgridspec(1, n_topo).subplots(),
            fileiras[1].subgridspec(1, n_base).subplots())


def _divergentes(contexto, grid, entradas, hibrido, fft2):
    div_antes = divergence(*entradas[:2], grid)
    residuais = [("Depois · híbrido", divergence(*hibrido[:2], grid)),
                 ("Depois · FFT2", divergence(*fft2[:2], grid))]
    fig = plt.figure(figsize=(10, 7.4), layout="constrained")
    _cabecalho(fig, "Divergência discreta antes e depois da projeção", contexto)
    topo, base = _duas_fileiras(fig, 3, 2)
    _mapas(fig, topo, grid, [("Antes da projeção", div_antes), *residuais],
           "Divergência · escala comum", escala="simetrica")
    _mapas(fig, base, grid, residuais, "Divergência · ampliação residual", escala="simetrica")
    _salvar(fig, "02-divergentes")


def _pressao(contexto, grid, p, numerica, esperada):
    fig, eixos = plt.subplots(1, 4, figsize=(12, 3.8), layout="constrained")
    _cabecalho(fig, "Atualização da pressão", contexto)
    _mapas(fig, eixos[:3], grid, [("Pressão anterior", p), ("Atualizada · híbrido", numerica),
                                 ("Solução manufaturada", esperada)], "$p$ · escala comum")
    _mapas(fig, eixos[3:], grid, [("Erro absoluto", np.abs(numerica - esperada))],
           "$|p - p_{\\mathrm{ref}}|$", escala="erro")
    _salvar(fig, "03-pressao")


def _potencial(contexto, grid, exato, hibrido, fft2):
    fig = plt.figure(figsize=(10, 7.4), layout="constrained")
    _cabecalho(fig, "Função de correção de Poisson", contexto)
    topo, base = _duas_fileiras(fig, 3, 2)
    _mapas(fig, topo, grid, [("Referência manufaturada", exato), ("Híbrido", hibrido),
                            ("FFT2", fft2)], r"$\phi$ · escala comum", escala="simetrica")
    _mapas(fig, base, grid, [("Erro absoluto · híbrido", np.abs(hibrido - exato)),
                            ("Erro absoluto · FFT2", np.abs(fft2 - exato))],
           r"$|\phi-\phi_{\mathrm{ref}}|$ · escala comum", escala="erro")
    _salvar(fig, "04-potencial")


def _linhas_corrente(contexto, grid, entradas, hibrido, referencia):
    fig, eixos = plt.subplots(1, 3, figsize=(10, 3.8), layout="constrained")
    _cabecalho(fig, "Linhas de corrente", contexto)
    x = (np.arange(-1, grid["nx"] + 1) + 0.5) * grid["dx"]
    y = (np.arange(-1, grid["ny"] + 1) + 0.5) * grid["dy"]
    paineis = [("Intermediário", entradas), ("Corrigido · híbrido", hibrido),
               ("Solenoidal de referência", referencia)]
    for ax, (titulo, campo) in zip(eixos, paineis):
        # Estende um centro por borda para cobrir o domínio na integração gráfica.
        u, v = (np.pad(componente.T, 1, mode="wrap") for componente in _centros(*campo[:2]))
        ax.streamplot(x, y, u, v, density=0.9, linewidth=0.9, color=AZUL, arrowsize=0.8)
        _espacial(ax, grid, titulo)
    _salvar(fig, "05-linhas-corrente")


def _rotulo_csv(linha):
    nome = f"{linha['teste']}/{linha['malha']}"
    if linha["caso"].startswith("anisotropico"):
        nome += f" ({linha['caso'].split('_')[-1]})"
    return (f"{nome}\n{linha['nx']}×{linha['ny']}\n"
            f"{_numero(linha['dt'])} / {_numero(linha['re'])}")


def _log(ax, ylabel, *, subdividir=False):
    ax.set(yscale="log", ylabel=ylabel)
    if subdividir:
        ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1, 2, 5)))
        ax.yaxis.set_major_formatter(LogFormatterSciNotation(minor_thresholds=(np.inf, np.inf)))
    ax.grid(axis="y", which="major", alpha=0.25)
    ax.set_axisbelow(True)


def _pontos(ax, posicoes, valores, rotulo, marcador, cor, *, zeros=None):
    valores = np.asarray(valores, dtype=float)
    posicoes = np.asarray(posicoes)
    positivos = valores > 0.0
    ax.scatter(posicoes[positivos], valores[positivos], label=rotulo, marker=marcador,
               color=cor, s=39, zorder=3)
    if zeros is not None:
        nulos = valores == 0.0
        zeros.scatter(posicoes[nulos], valores[nulos], marker=marcador, color=cor, s=39)


def _faixa_nulos(fig, largura):
    ax, zeros = fig.subplots(2, 1, sharex=True, height_ratios=(6, 1))
    zeros.set(ylim=(-0.55, 0.55), yticks=[0], yticklabels=["Zero exato"],
              xlim=(-0.55, largura - 0.45))
    zeros.axhline(0, color="#d3d9df", linewidth=0.8, zorder=0)
    return ax, zeros


def _reducao(projecoes):
    grupos = {}
    for linha in projecoes:
        chave = linha["teste"], linha["malha"], linha["caso"]
        grupos.setdefault(chave, {})[linha["solver"]] = linha
    hibrido = [grupo["hibrido"] for grupo in grupos.values()]
    fft2 = [grupo["fft2"] for grupo in grupos.values()]
    fig = plt.figure(figsize=(12.8, 5.6), layout="constrained")
    _cabecalho(fig, "Redução da divergência máxima", "Primeiras projeções da campanha · dados do CSV")
    ax, zeros = _faixa_nulos(fig, len(grupos))
    _log(ax, r"$\|\mathrm{div}_h\,q\|_\infty$")
    pos = np.arange(len(grupos))
    _pontos(ax, pos - 0.20, [r["div_antes"] for r in hibrido], "Antes · comum", "D", CINZA, zeros=zeros)
    _pontos(ax, pos, [r["div_depois"] for r in hibrido], "Depois · híbrido", "o", AZUL, zeros=zeros)
    _pontos(ax, pos + 0.20, [r["div_depois"] for r in fft2], "Depois · FFT2", "^", VERMELHO, zeros=zeros)
    ax.legend(loc="center right")
    zeros.set_xticks(pos, [_rotulo_csv(r) for r in hibrido])
    zeros.set_xlabel("Caso e malha · dimensões · Δt / Re")
    _salvar(fig, "06-reducao-divergente")


def _concordancia(contexto, linhas):
    hibrido, fft2, comparacao = (
        next(r for r in linhas if r["solver"] == solver and r["malha"] == "M03"
             and r["teste"] == teste and r["caso"] == "misto")
        for solver, teste in (("hibrido", "T04"), ("fft2", "T04"), ("hibrido-fft2", "T09"))
    )
    fig, ax = plt.subplots(figsize=(7.6, 4.6), layout="constrained")
    _cabecalho(fig, "Erros de referência e diferenças entre solvers", f"T09 · {contexto}")
    _log(ax, r"Diferença em norma $L_\infty$", subdividir=True)
    pos = np.arange(len(CAMPOS))
    for linha, chave, deslocamento, legenda, marcador, cor in (
        (hibrido, "erro", -0.19, "Híbrido × referência", "o", AZUL),
        (fft2, "erro", 0, "FFT2 × referência", "^", VERMELHO),
        (comparacao, "dif", 0.19, "Híbrido × FFT2", "D", VERDE),
    ):
        _pontos(ax, pos + deslocamento, [linha[f"{chave}_{campo}"] for campo in CAMPOS],
                legenda, marcador, cor)
    ax.legend(loc="upper left")
    ax.set_xticks(pos, ("$u$", "$v$", "$p$", r"$\phi$"))
    _salvar(fig, "07-comparacao-solvers")


def _identidade(projecoes):
    linhas = [linha for linha in projecoes if linha["teste"] == "T04"]
    fig, (ax, razao) = plt.subplots(2, 1, sharex=True, figsize=(9.4, 6), layout="constrained")
    _cabecalho(fig, "Identidade residual e tolerâncias", "Campo manufaturado T04 · registros do ensaio")
    _log(ax, "Norma máxima", subdividir=True)
    _log(razao, "Métrica / tolerância")
    pos = np.arange(len(linhas))
    for chave, deslocamento, legenda, marcador, cor in (
        ("div_depois", -0.20, r"$\|\mathrm{div}_h\,\mathbf{q}^{n+1}\|_\infty$", "o", AZUL),
        ("residuo_original", 0, r"$\delta t\,\|r_{\mathrm{orig}}\|_\infty$", "s", VERMELHO),
        ("erro_identidade", 0.20, "Erro da identidade", "^", VERDE),
    ):
        valores = [float(r[chave]) * (float(r["dt"]) if chave == "residuo_original" else 1.0)
                   for r in linhas]
        _pontos(ax, pos + deslocamento, valores, legenda, marcador, cor)
    for chave, deslocamento, legenda, marcador, cor in (
        ("div_depois", -0.24, "Divergência final", "o", AZUL),
        ("residuo_original", -0.08, "Resíduo original", "s", VERMELHO),
        ("residuo_efetivo", 0.08, "Resíduo efetivo", "D", CINZA),
        ("erro_identidade", 0.24, "Erro da identidade", "^", VERDE),
    ):
        valores = [float(r[chave]) / float(r[f"limite_{chave}"]) for r in linhas]
        _pontos(razao, pos + deslocamento, valores, legenda, marcador, cor)
    razao.axhline(1.0, color="#333333", linestyle="--", linewidth=1, label="Limite = 1")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=3, fontsize=10)
    razao.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncols=3, fontsize=10)
    rotulos = [f"{SOLVERS[r['solver']]}\n{r['nx']} × {r['ny']}\n"
               f"{_numero(r['dt'])} / {_numero(r['re'])}" for r in linhas]
    razao.set_xticks(pos, rotulos, fontsize=10)
    razao.set_xlabel(r"Solucionador, malha e valores de $\delta t$ / $Re$", fontsize=10)
    _salvar(fig, "08-identidade-residual")


def _modo_y(contexto, grid, entradas, hibrido, fft2, referencia):
    fig, ((mapa, perfil), vetores) = plt.subplots(2, 2, figsize=(9.7, 7.9), layout="constrained")
    _cabecalho(fig, r"Modo $k_x = 0$ com variação em $y$", contexto)
    _mapas(fig, [mapa], grid, [(r"$\phi$ recuperado · híbrido", hibrido[3])],
           r"$\phi$", escala="simetrica")
    x, y = grid["p"]
    i = len(x) // 2
    perfil.plot(y, referencia[3][i], color=CINZA, label="Referência")
    perfil.plot(y, hibrido[3][i], linestyle="none", marker="o", markerfacecolor="none",
                color=AZUL, label="Híbrido")
    perfil.plot(y, fft2[3][i], linestyle="none", marker="+", color=VERMELHO, label="FFT2")
    perfil.set(xlabel="$y$", ylabel=r"$\phi$", title=f"Perfil em x = {_numero(x[i])}")
    perfil.legend(loc="upper right")
    _vetores(vetores, grid, [("Intermediário", entradas), ("Corrigido · híbrido", hibrido)])
    maximo = max(np.max(np.abs(componente)) for componente in hibrido[:2])
    residual = f"{maximo:.2e}".replace(".", ",")
    vetores[1].text(0.5, 0.52, f"Maior módulo nas faces: {residual}\nEscala comum das setas",
                    transform=vetores[1].transAxes, ha="center", va="center", fontsize=9)
    _salvar(fig, "09-modo-kx-zero")


def _idempotencia(contexto, grid, primeira, segunda):
    fig, eixos = plt.subplots(2, 3, figsize=(10.5, 6.9), layout="constrained",
                              gridspec_kw={"width_ratios": (1, 1, 1.12)})
    _cabecalho(fig, "Idempotência da projeção de velocidades", contexto)
    for i, nome in enumerate(("u", "v")):
        _mapas(fig, eixos[i, :2], grid, [(f"{nome} · primeira projeção", primeira[i]),
                                        (f"{nome} · segunda projeção", segunda[i])],
               f"${nome}$", escala="simetrica", local=nome)
        _mapas(fig, eixos[i, 2:], grid, [(f"{nome} · erro absoluto", np.abs(segunda[i] - primeira[i]))],
               f"$|{nome}_2-{nome}_1|$", escala="erro", local=nome)
    _salvar(fig, "10-idempotencia")


def main():
    with CSV.open(newline="", encoding="utf-8") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    projecoes = [r for r in linhas if r["solver"] in SOLVERS and r["teste"] != "T10"]
    for formato in ("png", "pdf"):
        (FIGURES / formato).mkdir(parents=True, exist_ok=True)

    grid, dt, re, entradas, referencia = _caso("T04", "M03")
    preparados = preparar(grid)
    hibrido, fft2 = (project_velocity(*entradas, grid, dt, re, prep) for prep in preparados)
    segunda = project_velocity(*hibrido[:3], grid, dt, re, preparados[0])
    contexto = _parametros("T04", "M03", grid, dt, re)
    grid_p, dt_p, re_p, entradas_p, referencia_p = _caso("T07", "M01")
    pressao = project_velocity(*entradas_p, grid_p, dt_p, re_p, preparar(grid_p)[0])[2]
    grid_y, dt_y, re_y, entradas_y, referencia_y = _caso("T06", "M03")
    hibrido_y, fft2_y = (project_velocity(*entradas_y, grid_y, dt_y, re_y, prep) for prep in preparados)

    with plt.rc_context(ESTILO):
        _velocidades(contexto, grid, entradas, hibrido, fft2, referencia)
        _divergentes(contexto, grid, entradas, hibrido, fft2)
        contexto_p = _parametros("T07", "M01", grid_p, dt_p, re_p)
        _pressao(contexto_p, grid_p, entradas_p[2], pressao, referencia_p[2])
        _potencial(contexto, grid, referencia[3], hibrido[3], fft2[3])
        _linhas_corrente(contexto, grid, entradas, hibrido, referencia)
        _reducao(projecoes)
        _concordancia(contexto, linhas)
        _identidade(projecoes)
        contexto_y = _parametros("T06", "M03", grid_y, dt_y, re_y)
        _modo_y(contexto_y, grid_y, entradas_y, hibrido_y, fft2_y, referencia_y)
        contexto_t10 = _parametros("T10", "M03", grid, dt, re)
        _idempotencia(f"{contexto_t10} · Híbrido", grid, hibrido, segunda)
    print(f"Matplotlib {matplotlib.__version__} · NumPy {np.__version__} · backend {matplotlib.get_backend()}")


if __name__ == "__main__":
    main()
