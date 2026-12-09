"""Condições iniciais de Kelvin–Helmholtz e de dipolos na malha escalonada."""

from collections.abc import Mapping

import numpy as np

from src.python.operators import _scalar_field, divergence, pressure_gradient
from src.python.poisson_fft import PreparedPoissonFFT, prepare_poisson_fft, solve_poisson_fft


def _finite_real(value, name):
    """Converte dados reais finitos para precisão dupla."""
    array = np.asarray(value)
    if array.dtype.kind not in "iuf":
        raise ValueError(f"{name} deve conter valores reais numéricos.")
    with np.errstate(over="ignore"):
        array = array.astype(np.float64, copy=False)
    if not np.isfinite(array).all():
        raise ValueError(f"{name} deve conter apenas valores finitos.")
    return array


def _parameter(value, name, positive=False):
    array = _finite_real(value, name)
    if array.ndim != 0 or (positive and array <= 0):
        raise ValueError(f"{name} deve ser um escalar {'positivo' if positive else 'real'} finito.")
    return float(array)


def jet_profile(y, ly, U0, Pj, Rj):
    """Calcula o perfil médio transversal do jato da equação 12.63."""
    y = _finite_real(y, "y")
    ly = _parameter(ly, "Ly", positive=True)
    U0 = _parameter(U0, "U0", positive=True)
    Pj = _parameter(Pj, "Pj", positive=True)
    Rj = _parameter(Rj, "Rj", positive=True)
    with np.errstate(over="raise", invalid="raise"):
        profile = (U0 / 2.0) * (1.0 + np.tanh((Pj / 2.0) * (1.0 - np.abs(ly / 2.0 - y) / Rj)))
    if not np.isfinite(profile).all():
        raise FloatingPointError("O perfil do jato não é finito.")
    return profile


def jet_perturbation(x, Ax, lambda_x):
    """Calcula a perturbação senoidal adimensional da equação 12.64."""
    x = _finite_real(x, "x")
    Ax = _parameter(Ax, "Ax")
    lambda_x = _parameter(lambda_x, "lambda_x", positive=True)
    with np.errstate(over="raise", invalid="raise"):
        perturbation = Ax * np.sin(2.0 * np.pi * x / lambda_x)
    if not np.isfinite(perturbation).all():
        raise FloatingPointError("A perturbação do jato não é finita.")
    return perturbation


def kelvin_helmholtz(grid, U0, Pj, Rj, Ax, lambda_x):
    """Amostra u e v originais nas faces escalonadas, sem pontos duplicados."""
    lambda_x = _parameter(lambda_x, "lambda_x", positive=True)
    periods = grid["lx"] / lambda_x
    if not np.isfinite(periods) or not np.isclose(periods, np.rint(periods), rtol=1e-12, atol=0):
        raise ValueError("lambda_x deve conter um número inteiro de períodos em Lx.")
    x, y = grid["u"]
    if (len(x), len(y)) != (grid["nx"], grid["ny"]):
        raise ValueError("As coordenadas de u são incompatíveis com a malha.")
    u1 = jet_profile(y, grid["ly"], U0, Pj, Rj)
    u2 = jet_perturbation(x, Ax, lambda_x)
    with np.errstate(over="raise", invalid="raise"):
        u = (1.0 + u2[:, None]) * u1[None, :]
    if not np.isfinite(u).all():
        raise FloatingPointError("A velocidade inicial não é finita.")
    v = np.zeros_like(u)
    return u, v


def kelvin_helmholtz_scalar(grid, U0, Pj, Rj, Ax, lambda_x):
    """Amostra o perfil analítico inicial de u nos centros das células."""
    x, y = grid["p"]
    profile = jet_profile(y, grid["ly"], U0, Pj, Rj)
    perturbation = jet_perturbation(x, Ax, lambda_x)
    return (1.0 + perturbation[:, None]) * profile[None, :]


def vortex_dipole_scalar(grid):
    """Inicializa a faixa de 21 colunas centrais do Exercício 12.6."""
    if grid["nx"] < 21:
        raise ValueError("A faixa do escalar exige ao menos 21 colunas.")
    chi = np.zeros((grid["nx"], grid["ny"]), dtype=np.float64)
    start = grid["nx"] // 2 - 11
    chi[start:start + 21, :] = 1.0
    return chi


def vortex_length(xv, yv, lx, ly):
    """Calcula a escala gaussiana do vórtice do Exercício 12.6."""
    lx = _parameter(lx, "Lx", positive=True)
    ly = _parameter(ly, "Ly", positive=True)
    xv = _parameter(xv, "xv")
    yv = _parameter(yv, "yv")
    if not 0.0 < xv < lx or not 0.0 < yv < ly:
        raise ValueError("O centro do vórtice deve estar no interior do domínio.")
    lv = 0.4 * np.sqrt(2.0) * min(xv, yv, lx - xv, ly - yv)
    if not np.isfinite(lv) or lv <= 0.0:
        raise ValueError("A escala do vórtice deve ser positiva e finita.")
    return float(lv)


def vortex_streamfunction(x, y, psi0, xv, yv, lv):
    """Avalia a função corrente gaussiana da equação 12.65."""
    x = _finite_real(x, "x")
    y = _finite_real(y, "y")
    psi0 = _parameter(psi0, "psi0")
    xv = _parameter(xv, "xv")
    yv = _parameter(yv, "yv")
    lv = _parameter(lv, "lv", positive=True)
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        r2 = (x - xv) ** 2 + (y - yv) ** 2
        psi = psi0 * np.exp(-r2 / lv**2)
    if not np.isfinite(psi).all():
        raise FloatingPointError("A função corrente não é finita.")
    return psi


def vortex_velocity(x, y, psi0, xv, yv, lv):
    """Avalia as velocidades analíticas da equação 12.66."""
    x = _finite_real(x, "x")
    y = _finite_real(y, "y")
    psi = vortex_streamfunction(x, y, psi0, xv, yv, lv)
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        u = -2.0 * (y - yv) / lv**2 * psi
        v = 2.0 * (x - xv) / lv**2 * psi
    if not np.isfinite(u).all() or not np.isfinite(v).all():
        raise FloatingPointError("A velocidade do vórtice não é finita.")
    return u, v


def superpose_vortices(grid, vortices):
    """Soma vórtices nas faces próprias de u e v, sem projeção automática."""
    try:
        vortices = tuple(vortices)
    except TypeError as error:
        raise ValueError("A coleção de vórtices deve ser não vazia.") from error
    if not vortices:
        raise ValueError("A coleção de vórtices deve ser não vazia.")
    nx, ny = grid["nx"], grid["ny"]
    xu, yu = grid["u"]
    xv_grid, yv_grid = grid["v"]
    if (np.shape(xu), np.shape(yu), np.shape(xv_grid), np.shape(yv_grid)) != (
        (nx,), (ny,), (nx,), (ny,)
    ):
        raise ValueError("As coordenadas escalonadas são incompatíveis com a malha.")
    u = np.zeros((nx, ny), dtype=np.float64)
    v = np.zeros((nx, ny), dtype=np.float64)
    for vortex in vortices:
        if not isinstance(vortex, Mapping) or not {"psi0", "xv", "yv"} <= vortex.keys():
            raise ValueError("Cada vórtice deve fornecer psi0, xv e yv.")
        psi0 = _parameter(vortex["psi0"], "psi0")
        x_center = _parameter(vortex["xv"], "xv")
        y_center = _parameter(vortex["yv"], "yv")
        lv = vortex_length(x_center, y_center, grid["lx"], grid["ly"])
        u_vortex, _ = vortex_velocity(xu[:, None], yu[None, :], psi0,
                                       x_center, y_center, lv)
        _, v_vortex = vortex_velocity(xv_grid[:, None], yv_grid[None, :], psi0,
                                       x_center, y_center, lv)
        u += u_vortex
        v += v_vortex
    if not np.isfinite(u).all() or not np.isfinite(v).all():
        raise FloatingPointError("A velocidade superposta não é finita.")
    return u, v


def vortex_dipole(grid, case=3, psi0=0.01):
    """Constrói os casos 3 e 4 do dipolo no domínio unitário."""
    if isinstance(case, (bool, np.bool_)) or not isinstance(case, (int, np.integer)) or case not in (3, 4):
        raise ValueError("O caso físico deve ser 3 ou 4.")
    if grid["lx"] != 1.0 or grid["ly"] != 1.0:
        raise ValueError("Os dipolos de referência exigem domínio unitário.")
    psi0 = _parameter(psi0, "psi0", positive=True)
    vortices = [
        {"psi0": psi0, "xv": 0.25, "yv": 0.55},
        {"psi0": -psi0, "xv": 0.25, "yv": 0.45},
    ]
    if case == 4:
        vortices.extend((
            {"psi0": -psi0, "xv": 0.75, "yv": 0.55},
            {"psi0": psi0, "xv": 0.75, "yv": 0.45},
        ))
    return superpose_vortices(grid, vortices)


def project_initial_velocity(u, v, grid, prepared=None):
    """Projeta as velocidades iniciais por Poisson periódico, sem passo temporal."""
    u = _scalar_field(u, grid)
    v = _scalar_field(v, grid)
    if prepared is None:
        prepared = prepare_poisson_fft(grid["nx"], grid["ny"], grid["dx"], grid["dy"])
    if not isinstance(prepared, PreparedPoissonFFT) or (
        prepared.shape, prepared.dx, prepared.dy
    ) != ((grid["nx"], grid["ny"]), grid["dx"], grid["dy"]):
        raise ValueError("A preparação de Poisson FFT2 é incompatível com a malha.")
    rhs = divergence(u, v, grid)
    psi = solve_poisson_fft(rhs, prepared)
    gx, gy = pressure_gradient(psi, grid)
    return u - gx, v - gy
