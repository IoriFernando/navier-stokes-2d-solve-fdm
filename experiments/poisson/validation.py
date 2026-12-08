"""Comparação reproduzível dos solvers de Poisson da microetapa 6.12."""

from math import fsum
from unittest.mock import patch

import numpy as np

from src.python import poisson_fft
from src.python.grid import create_grid
from src.python.operators import laplacian
from src.python.poisson import prepare_poisson, solve_poisson
from src.python.thomas import Thomas

DOMINIO = (2.3, 1.7)
TOLERANCIA = 1e-12
METODOS = (
    ("hibrido", prepare_poisson, solve_poisson, "fft", "ifft"),
    ("fft2", poisson_fft.prepare_poisson_fft, poisson_fft.solve_poisson_fft, "fft2", "ifft2"),
)


def _resolver_medido(resolver, rhs, preparado, fft, ifft):
    """Mede a correção constante e a parte imaginária nas transformadas usadas."""
    transformada, inversa = getattr(np.fft, fft), getattr(np.fft, ifft)
    correcoes, partes_imaginarias = [], []

    def medir_fft(*args, **kwargs):
        espectro = transformada(*args, **kwargs)
        constante = fsum(espectro[0].real) if fft == "fft" else espectro[0, 0].real
        correcoes.append(constante / rhs.size)
        return espectro

    def medir_ifft(*args, **kwargs):
        campo = inversa(*args, **kwargs)
        partes_imaginarias.append(np.max(np.abs(campo.imag)))
        return campo

    with patch.object(np.fft, fft, side_effect=medir_fft), patch.object(
        np.fft, ifft, side_effect=medir_ifft
    ):
        phi = resolver(rhs, preparado)
    (correcao,), (imaginaria,) = correcoes, partes_imaginarias
    return phi, correcao, imaginaria


def _comparar(caso, grid, rhs, campo, preparados, *, discreto):
    exato = campo - np.mean(campo)
    original = rhs.copy()
    escala = np.max(np.abs(rhs))
    limite_residuo = TOLERANCIA * (escala if escala else 1.0)
    nx, ny = grid["nx"], grid["ny"]
    solucoes = []
    erros = {}
    for (nome, _, resolver, fft, ifft), preparado in zip(METODOS, preparados):
        phi, correcao, imaginaria = _resolver_medido(resolver, rhs, preparado, fft, ifft)
        np.testing.assert_array_equal(rhs, original)
        erro = phi - exato
        erro_max = np.max(np.abs(erro))
        rms = np.sqrt(np.mean(erro**2))
        media = abs(np.mean(phi))
        delta_phi = laplacian(phi, grid)
        residuo = np.max(np.abs(delta_phi - original))
        residuo_corrigido = np.max(np.abs(delta_phi - (original - correcao)))
        residuo_relativo = residuo_corrigido / escala if escala else residuo_corrigido
        medidas = (
            erro_max, rms, residuo, residuo_corrigido, residuo_relativo, media, imaginaria,
            abs(correcao),
        )
        limite_imaginaria = 64 * np.finfo(np.float64).eps * np.max(np.abs(phi))
        if (
            not np.isfinite(medidas).all()
            or (discreto and erro_max > TOLERANCIA)
            or max(residuo, residuo_corrigido) > limite_residuo
            or media > TOLERANCIA
            or imaginaria > limite_imaginaria
        ):
            raise AssertionError(f"{caso} em {nx}x{ny}, {nome}, excedeu os limites. {medidas}")
        print(f"solucao {caso} {nx} {ny} {nome}", *(f"{valor:.12e}" for valor in medidas))
        solucoes.append(phi)
        erros[nome] = np.array([erro_max, rms])

    diferenca = np.max(np.abs(solucoes[0] - solucoes[1]))
    if diferenca > TOLERANCIA:
        raise AssertionError(f"{caso} em {nx}x{ny}, diferença entre solvers de {diferenca:.6e}.")
    print(f"comparacao {caso} {nx} {ny} {diferenca:.12e}")
    return erros


def _modos(grid):
    x, y = grid["p"]
    fx = 2 * np.pi / grid["lx"]
    fy = 2 * np.pi / grid["ly"]
    return np.sin(fx * x[:, None]), np.sin(fy * y), np.cos(fy * y)


def _preparar(grid):
    return tuple(
        preparar(grid["nx"], grid["ny"], grid["dx"], grid["dy"])
        for _, preparar, _, _, _ in METODOS
    )


def _validar_discreto():
    for nx, ny in ((11, 8), (8, 13)):
        grid = create_grid(*DOMINIO, nx, ny)
        forma = (nx, ny)
        preparados = _preparar(grid)
        hibrido, referencia = preparados
        coeficientes = [hibrido.k, *hibrido.zero_mode_system, referencia.eigenvalues]
        for fatores, z, _ in hibrido.regular_systems:
            coeficientes.extend((*fatores, z))
        copias = [array.copy() for array in coeficientes]
        seno_x, seno_y, cosseno_y = _modos(grid)
        campos = {
            "nulo": np.zeros(forma),
            "x": np.broadcast_to(seno_x, forma),
            "y": np.broadcast_to(seno_y, forma),
            "xy": seno_x * cosseno_y,
            "misto": 2.0 + seno_x + 0.5 * seno_y + seno_x * cosseno_y,
        }

        with patch.object(
            Thomas, "_factor_tridiagonal", side_effect=AssertionError("Refatoração do Thomas")
        ), patch.object(
            poisson_fft,
            "_direction_eigenvalues",
            side_effect=AssertionError("Recálculo de autovalores"),
        ):
            for nome, campo in campos.items():
                _comparar(nome, grid, laplacian(campo, grid), campo, preparados, discreto=True)
            campo = campos["misto"]
            rhs = laplacian(campo, grid)
            rhs += 32 * np.finfo(np.float64).eps * np.max(np.abs(rhs))
            _comparar("arredondamento", grid, rhs, campo, preparados, discreto=True)

        for (nome, _, resolver, _, _), preparado in zip(METODOS, preparados):
            try:
                resolver(np.ones(forma), preparado)
            except ValueError as erro:
                if "incompatível" not in str(erro):
                    raise
                print(f"incompativel {nx} {ny} {nome} rejeitado")
            else:
                raise AssertionError(f"{nome} aceitou Q=1 na malha {nx}x{ny}.")
        for array, original in zip(coeficientes, copias):
            np.testing.assert_array_equal(array, original)
        print(f"reutilizacao {nx} {ny} aprovada")


def _validar_malha_alongada():
    grid = create_grid(4.0, 16e-7, 4, 16)
    preparados = _preparar(grid)
    modo_x = np.array([1.0, 1.0, -1.0, -1.0])[:, None]
    rhs_constante_y = np.broadcast_to(modo_x, (4, 16))
    rhs_alternado_y = modo_x * (-1.0)**np.arange(16)
    _comparar("alongado_constante_y", grid, rhs_constante_y, -0.5 * rhs_constante_y,
              preparados, discreto=True)
    autovalor = -2.0 - 4.0 / grid["dy"]**2
    _comparar("alongado_alternado_y", grid, rhs_alternado_y, rhs_alternado_y / autovalor,
              preparados, discreto=True)


def _validar_refinamento():
    anteriores = None
    for nx, ny in ((16, 12), (32, 24), (64, 48)):
        grid = create_grid(*DOMINIO, nx, ny)
        seno_x, seno_y, cosseno_y = _modos(grid)
        fx2 = (2 * np.pi / grid["lx"])**2
        fy2 = (2 * np.pi / grid["ly"])**2
        produto = seno_x * cosseno_y
        campo = seno_x + 0.5 * seno_y + produto
        rhs = -fx2 * seno_x - 0.5 * fy2 * seno_y - (fx2 + fy2) * produto
        erros = _comparar("continuo", grid, rhs, campo, _preparar(grid), discreto=False)
        if anteriores is not None:
            for nome, atuais in erros.items():
                ordens = np.log2(anteriores[nome] / atuais)
                if not np.all((ordens >= 1.9) & (ordens <= 2.1)):
                    raise AssertionError(f"Ordem espacial inválida em {nx}x{ny}, {nome}. {ordens}")
                print(f"ordem {nx} {ny} {nome}", *(f"{p:.9f}" for p in ordens))
        anteriores = erros


def main():
    print(
        "solucao caso Nx Ny solver erro_Linf erro_RMS residuo_original "
        "residuo_corrigido residuo_relativo media_phi imaginaria correcao"
    )
    print("comparacao caso Nx Ny diferenca_Linf")
    print("ordem Nx Ny solver p_Linf p_RMS")
    _validar_discreto()
    _validar_malha_alongada()
    _validar_refinamento()
    print("Validação de Poisson aprovada.")


if __name__ == "__main__":
    main()
