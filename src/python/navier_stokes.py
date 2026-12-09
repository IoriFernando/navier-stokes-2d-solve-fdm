"""Integração a passo constante de Navier–Stokes na malha periódica."""

import numpy as np

from src.python.adi import PreparedAdi, prepare_adi
from src.python.operators import _scalar_field, divergence, laplacian
from src.python.poisson_fft import PreparedPoissonFFT, prepare_poisson_fft
from src.python.predictor import predictor
from src.python.projection import _positive_scalar, project_velocity

_DIVERGENCIA_INICIAL_MAX = 1e-12


def prepare_navier_stokes(grid, dt, re):
    """Prepara, na ordem, o ADI e o Poisson FFT2 para a malha e o passo."""
    dt = _positive_scalar(dt, "O passo temporal")
    re = _positive_scalar(re, "O número de Reynolds")
    poisson = prepare_poisson_fft(grid["nx"], grid["ny"], grid["dx"], grid["dy"])
    with np.errstate(over="raise"):
        adi = prepare_adi(grid, dt, kappa=np.divide(1.0, re))
    return adi, poisson


def _zero_mean(p):
    scale = np.max(np.abs(p))
    mean = scale * np.mean(p / scale) if scale else 0.0
    return p - mean


def advance_step(estado, grid, dt, re, prepared):
    """Aplica os passos A–E e retorna um estado novo com pressão de média nula.

    O estado contém u, v, p, Hu_anterior, Hv_anterior, tempo e iteracao.
    A preparação de prepare_navier_stokes deve corresponder à mesma
    malha, passo e Re. O estado de entrada e seus históricos são preservados.
    """
    dt = _positive_scalar(dt, "O passo temporal")
    if (not isinstance(prepared, tuple) or len(prepared) != 2
            or not isinstance(prepared[0], PreparedAdi)
            or not isinstance(prepared[1], PreparedPoissonFFT)):
        raise ValueError("Use as preparações ADI e FFT2 retornadas por prepare_navier_stokes.")
    adi, poisson = prepared
    p = estado["p"]
    u_star, v_star, hu, hv = predictor(
        estado["u"], estado["v"], p, estado["Hu_anterior"], estado["Hv_anterior"],
        grid, dt, re, prepared=adi,
    )
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        div_star = divergence(u_star, v_star, grid)
        u, v, p_corrigida, phi = project_velocity(u_star, v_star, p, grid, dt, re, poisson)
        residuo = np.max(np.abs(div_star / dt - laplacian(phi, grid)))
        p = _zero_mean(p_corrigida)
        tempo = estado["tempo"] + dt

    if not (np.isfinite(tempo) and np.isfinite(residuo)) or any(
        not np.isfinite(field).all() for field in (u, v, p, hu, hv)
    ):
        raise FloatingPointError("O avanço de Navier–Stokes produziu valores não finitos.")

    return dict(u=u, v=v, p=p, Hu_anterior=hu, Hv_anterior=hv, tempo=tempo,
                iteracao=estado["iteracao"] + 1,
                divergencia_intermediaria=float(np.max(np.abs(div_star))), residuo_poisson=float(residuo))


def _diagnostics(estado, grid, dt):
    u, v = estado["u"], estado["v"]
    dx, dy = grid["dx"], grid["dy"]
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        area = np.multiply(dx, dy)
        u_max, v_max = np.max(np.abs(u)), np.max(np.abs(v))
        scale = u_max / dx + v_max / dy
        div_max = np.max(np.abs(divergence(u, v, grid)))
        valores = dict(
            divergencia_max=div_max,
            divergencia_normalizada=div_max / scale if scale else div_max,
            energia_cinetica=0.5 * area * np.sum(u**2 + v**2),
            momento_x=area * np.sum(u), momento_y=area * np.sum(v),
            cfl=dt * scale, pressao_media=np.mean(estado["p"]), u_max=u_max, v_max=v_max,
        )
    if not all(np.isfinite(value) for value in valores.values()):
        raise FloatingPointError("Os diagnósticos de Navier–Stokes devem ser finitos.")
    return dict(iteracao=estado["iteracao"], tempo=estado["tempo"],
                divergencia_intermediaria=estado["divergencia_intermediaria"],
                residuo_poisson=estado["residuo_poisson"],
                **{key: float(value) for key, value in valores.items()})


def solve_navier_stokes(u0, v0, p0, grid, dt, re, n_steps):
    """Retorna (estado_final, diagnosticos) após n_steps a passo constante.

    A divergência inicial máxima, normalizada por max(|u|)/dx + max(|v|)/dy,
    deve ser de até 1e-12. A pressão é centrada desde o estado inicial.
    Com zero passos, retorna o estado inicial copiado e seu diagnóstico.
    A lista contém um registro escalar para cada instante, incluindo t=0.
    """
    dt = _positive_scalar(dt, "O passo temporal")
    re = _positive_scalar(re, "O número de Reynolds")
    if (isinstance(n_steps, bool) or not isinstance(n_steps, (int, np.integer)) or n_steps < 0):
        raise ValueError("O número de passos deve ser um inteiro não negativo.")
    if any(not isinstance(n, (int, np.integer)) or n < 3 for n in (grid["nx"], grid["ny"])):
        raise ValueError("Nx e Ny devem ser inteiros maiores ou iguais a 3.")
    for direction in ("dx", "dy"):
        _positive_scalar(grid[direction], f"O espaçamento {direction}")

    u, v, p = (_scalar_field(field, grid) for field in (u0, v0, p0))
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        estado = dict(u=u.copy(), v=v.copy(), p=_zero_mean(p), Hu_anterior=None, Hv_anterior=None,
                      tempo=0.0, iteracao=0, divergencia_intermediaria=None, residuo_poisson=None)
    diagnosticos = [_diagnostics(estado, grid, dt)]
    if diagnosticos[0]["divergencia_normalizada"] > _DIVERGENCIA_INICIAL_MAX:
        raise ValueError("As velocidades iniciais devem ter divergência normalizada de até 1e-12.")
    if n_steps == 0:
        return estado, diagnosticos

    prepared = prepare_navier_stokes(grid, dt, re)
    for _ in range(n_steps):
        novo = advance_step(estado, grid, dt, re, prepared)
        diagnosticos.append(_diagnostics(novo, grid, dt))
        estado = novo
    return estado, diagnosticos
