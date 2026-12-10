"""Validação cruzada do Poisson periódico por FFT2: Python × Fortran (microetapa 10.8).

Critérios da 10.1 (seção 6):
- soma pairwise (reductions_mod): igualdade bit a bit com np.sum e np.mean;
- autovalores: ||F-P||_inf <= 64 eps max|P| (critério 1);
- FFT2 e IFFT2 (fftpack × pocketfft) e solução do Poisson (critério 2):
  ||F-P||_inf/||P||_inf <= 64 max(eps, s_ulp), com s_ulp a variação relativa
  da saída Python quando a entrada é deslocada de 1 ulp; no Poisson, também
  ||L_h F - (Q - média)||_inf <= 1e-12 max|Q|.
Entradas inválidas devem falhar nos dois códigos.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.valida_poisson
"""

import json
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from src.python.grid import create_grid
from src.python.operators import divergence, laplacian
from src.python.poisson_fft import prepare_poisson_fft, solve_poisson_fft

SAIDA = Path(__file__).parents[1] / "resultados" / "poisson"
SEMENTE = 20261209
MALHAS = [(2.0, 1.0, 64, 64), (1.0, 1.0, 64, 64), (2.3, 1.7, 11, 8), (0.7, 1.3, 17, 23),
          (2 * np.pi, 2 * np.pi, 128, 128), (1e155 * 4, 1e155 * 4, 4, 4)]


def _parametros(nome, malha, **extra):
    lx, ly, nx, ny = malha
    return dict(nome=nome, lx=lx, ly=ly, nx=nx, ny=ny, **extra)


def validar_somas(perfil):
    rng = np.random.default_rng(SEMENTE)
    linhas = []
    for forma in ((5, 7), (17, 23), (64, 64), (100, 100), (128, 128), (256, 256)):
        campo = rng.standard_normal(forma) * 10.0 ** rng.uniform(-3, 3, forma)
        stat, saidas = ponte.executar("run_component", perfil,
                                      _parametros("numpy_sum", (1.0, 1.0) + forma),
                                      entradas=(campo,), formas=[(2,)])
        iguais = stat == 0 and ponte.bits_iguais(saidas[0], [np.sum(campo), np.mean(campo)])
        linhas.append(dict(perfil=perfil, caso=f"numpy_sum {forma[0]}x{forma[1]}", stat=stat,
                           bits_iguais=iguais, aprovado=iguais))
    return linhas


def validar_autovalores(perfil):
    linhas = []
    for malha in MALHAS:
        grid = create_grid(*malha)
        python = prepare_poisson_fft(malha[2], malha[3], grid["dx"], grid["dy"]).eigenvalues
        stat, saidas = ponte.executar("run_component", perfil,
                                      _parametros("poisson_eigenvalues", malha),
                                      formas=[python.shape])
        if stat != 0:
            linhas.append(dict(perfil=perfil, caso=f"autovalores {malha}", stat=stat, aprovado=False))
            continue
        m = ponte.diferenca(saidas[0], python)
        linhas.append(dict(perfil=perfil, caso=f"autovalores {malha[2]}x{malha[3]}", stat=stat,
                           **m, aprovado=m["rel"] <= 64 * ponte.EPS))
    return linhas


def validar_fft(perfil):
    rng = np.random.default_rng(SEMENTE + 1)
    linhas = []
    for malha in MALHAS[:5]:
        nx, ny = malha[2], malha[3]
        re, im = rng.standard_normal((nx, ny)), rng.standard_normal((nx, ny))
        for nome, funcao in (("fft2", np.fft.fft2), ("ifft2", np.fft.ifft2)):
            python = funcao(re + 1j * im)
            deslocada = funcao(np.nextafter(re, np.inf) + 1j * np.nextafter(im, np.inf))
            s_ulp = np.max(np.abs(deslocada - python)) / np.max(np.abs(python))
            limite = 64 * max(ponte.EPS, s_ulp)
            stat, saidas = ponte.executar("run_component", perfil, _parametros(nome, malha),
                                          entradas=(re, im), formas=[(nx, ny), (nx, ny)])
            fortran = saidas[0] + 1j * saidas[1]
            rel = float(np.max(np.abs(fortran - python)) / np.max(np.abs(python)))
            linhas.append(dict(perfil=perfil, caso=f"{nome} {nx}x{ny}", stat=stat, rel=rel,
                               s_ulp=float(s_ulp), limite=limite,
                               bits_iguais=ponte.bits_iguais(saidas[0], python.real)
                               and ponte.bits_iguais(saidas[1], python.imag),
                               aprovado=stat == 0 and rel <= limite))
    return linhas


def rhs_casos(grid):
    """RHS compatíveis: aleatório centrado, manufaturado e divergência de campo dos casos."""
    rng = np.random.default_rng(SEMENTE + grid["nx"] * 7 + grid["ny"])
    aleatorio = rng.standard_normal((grid["nx"], grid["ny"]))
    x, y = grid["p"]
    campo = np.sin(2 * np.pi * x[:, None] / grid["lx"]) * np.cos(4 * np.pi * y / grid["ly"])
    u = rng.standard_normal((grid["nx"], grid["ny"]))
    v = rng.standard_normal((grid["nx"], grid["ny"]))
    return {"aleatorio centrado": aleatorio - np.mean(aleatorio),
            "manufaturado": laplacian(campo, grid),
            "divergencia": divergence(u, v, grid)}


def validar_solucoes(perfil):
    linhas = []
    for malha in MALHAS:
        grid = create_grid(*malha)
        prepared = prepare_poisson_fft(malha[2], malha[3], grid["dx"], grid["dy"])
        casos = rhs_casos(grid) if malha[0] < 1e100 else {
            "subnormal": -2e-310 * np.broadcast_to([0.0, 1.0, 0.0, -1.0], (4, 4)).T.copy().T}
        for nome, rhs in casos.items():
            python = solve_poisson_fft(rhs, prepared)
            s_ulp = (np.max(np.abs(solve_poisson_fft(np.nextafter(rhs, np.inf) - 0.0, prepared)
                                   - python)) / np.max(np.abs(python))) if nome != "subnormal" \
                else ponte.EPS
            limite = 64 * max(ponte.EPS, s_ulp)
            stat, saidas = ponte.executar("run_component", perfil,
                                          _parametros("solve_poisson_fft", malha),
                                          entradas=(rhs,), formas=[rhs.shape])
            if stat != 0:
                linhas.append(dict(perfil=perfil, caso=f"poisson {nome} {malha[2]}x{malha[3]}",
                                   stat=stat, aprovado=False))
                continue
            m = ponte.diferenca(saidas[0], python)
            escala = np.max(np.abs(rhs))
            residuo = float(np.max(np.abs(laplacian(saidas[0], grid) - (rhs - np.mean(rhs))))
                            / escala)
            linhas.append(dict(perfil=perfil, caso=f"poisson {nome} {malha[2]}x{malha[3]}",
                               stat=stat, **m, s_ulp=float(s_ulp), limite=limite,
                               residuo=residuo, media=float(abs(np.mean(saidas[0]))),
                               aprovado=m["rel"] <= limite and residuo <= 1e-12))
    return linhas


def validar_invalidos(perfil):
    linhas = []
    malha = (1.2, 2.5, 4, 5)
    for nome, rhs, esperado in (("media incompativel", np.ones((4, 5)), 5),
                                ("NaN", np.where(np.eye(4, 5) > 0, np.nan, 0.0), 4)):
        grid = create_grid(*malha)
        try:
            solve_poisson_fft(rhs, prepare_poisson_fft(4, 5, grid["dx"], grid["dy"]))
            python_falha = False
        except ValueError:
            python_falha = True
        stat, _ = ponte.executar("run_component", perfil, _parametros("solve_poisson_fft", malha),
                                 entradas=(rhs,))
        linhas.append(dict(perfil=perfil, caso=f"invalido {nome}", stat=stat,
                           aprovado=python_falha and stat == esperado))
    for nome, malha, esperado in (("dx 1e-200", (4e-200, 1.5, 4, 3), 3),
                                  ("dy 1e200", (1.2, 3e200, 4, 3), 3)):
        grid = create_grid(*malha)
        try:
            prepare_poisson_fft(4, 3, grid["dx"], grid["dy"])
            python_falha = False
        except ValueError:
            python_falha = True
        stat, _ = ponte.executar("run_component", perfil, _parametros("poisson_eigenvalues", malha))
        linhas.append(dict(perfil=perfil, caso=f"invalido {nome}", stat=stat,
                           aprovado=python_falha and stat == esperado))
    return linhas


def executar(perfis=ponte.PERFIS):
    linhas = []
    for perfil in perfis:
        linhas += validar_somas(perfil)
        linhas += validar_autovalores(perfil)
        linhas += validar_fft(perfil)
        linhas += validar_solucoes(perfil)
        linhas += validar_invalidos(perfil)
    return linhas


def main():
    linhas = executar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    resumo = dict(aprovados=sum(l["aprovado"] for l in linhas), total=len(linhas),
                  bits_iguais=sum(bool(l.get("bits_iguais")) for l in linhas), linhas=linhas)
    (SAIDA / "validacao_poisson.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    for l in linhas:
        print(f"{l['perfil']:8s} {l['caso']:42s} rel={l.get('rel', float('nan')):.2e} "
              f"lim={l.get('limite', float('nan')):.1e} res={l.get('residuo', float('nan')):.1e} "
              f"bits={l.get('bits_iguais')} {'aprovado' if l['aprovado'] else 'REPROVADO'}")
    print(f"aprovados {resumo['aprovados']}/{resumo['total']}")
    return resumo


if __name__ == "__main__":
    main()
