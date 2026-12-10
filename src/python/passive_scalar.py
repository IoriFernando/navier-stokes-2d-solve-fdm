"""Transporte conservativo do escalar passivo na malha periódica escalonada."""

import numpy as np

from src.python.adi import PreparedAdi, prepare_adi, solve_adi
from src.python.operators import _scalar_field, laplacian
from src.python.time_integration import adams_bashforth


def convective_flux(chi, u, v, grid):
    """Calcula a divergência dos fluxos de chi nas faces u e v."""
    chi, u, v = (_scalar_field(field, grid) for field in (chi, u, v))
    chi_e = 0.5 * (chi + np.roll(chi, -1, axis=0))
    chi_w = 0.5 * (chi + np.roll(chi, 1, axis=0))
    chi_n = 0.5 * (chi + np.roll(chi, -1, axis=1))
    chi_s = 0.5 * (chi + np.roll(chi, 1, axis=1))
    u_e, u_w = np.roll(u, -1, axis=0), u
    v_n, v_s = np.roll(v, -1, axis=1), v
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        return ((u_e * chi_e - u_w * chi_w) / grid["dx"]
                + (v_n * chi_n - v_s * chi_s) / grid["dy"])


def prepare_passive_scalar(grid, dt, pe):
    """Prepara os sistemas ADI periódicos para difusividade 1/Pe."""
    if any(np.ndim(value) != 0 or np.iscomplexobj(value) for value in (dt, pe)):
        raise ValueError("dt e Pe devem ser escalares positivos e finitos.")
    dt, pe = float(dt), float(pe)
    if not (np.isfinite(dt) and np.isfinite(pe) and dt > 0 and pe > 0):
        raise ValueError("dt e Pe devem ser escalares positivos e finitos.")
    return prepare_adi(grid, dt, kappa=1.0 / pe)


def initial_scalar_state(chi, u, v, grid):
    """Guarda o escalar e seu fluxo no instante inicial."""
    chi = _scalar_field(chi, grid)
    return dict(chi=chi.copy(), H_current=convective_flux(chi, u, v, grid),
                H_previous=None, step=0)


def advance_scalar(state, u_new, v_new, grid, dt, pe, prepared):
    """Avança chi com AB2 na convecção e Crank–Nicolson/ADI na difusão.

    O estado traz H_current em t_n. As velocidades novas, já solenoidais,
    formam H_current em t_(n+1) somente após atualizar chi. A entrada não muda.
    """
    if not isinstance(prepared, PreparedAdi):
        raise ValueError("Use a preparação retornada por prepare_passive_scalar.")
    expected = (grid["nx"], grid["ny"]), grid["dx"], grid["dy"], float(dt), 1.0 / float(pe)
    if (prepared.shape, prepared.dx, prepared.dy, prepared.dt, prepared.kappa) != expected:
        raise ValueError("A preparação ADI é incompatível com malha, dt ou Pe.")
    chi = _scalar_field(state["chi"], grid)
    current = _scalar_field(state["H_current"], grid)
    previous = state["H_previous"]
    if previous is not None:
        previous = _scalar_field(previous, grid)
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        rhs = dt * (-adams_bashforth(current, previous) + laplacian(chi, grid) / pe)
        updated = chi + solve_adi(rhs, prepared)
    if not np.isfinite(updated).all():
        raise FloatingPointError("O escalar passivo produziu valores não finitos.")
    return dict(chi=updated, H_current=convective_flux(updated, u_new, v_new, grid),
                H_previous=current.copy(), step=state["step"] + 1)


def scalar_diagnostics(chi, grid, initial_range=None):
    """Retorna massa, média, variância, extremos e violações da faixa inicial."""
    chi = _scalar_field(chi, grid)
    mean = float(np.mean(chi))
    lower, upper = ((float(np.min(chi)), float(np.max(chi))) if initial_range is None
                    else initial_range)
    return dict(mass=float(np.sum(chi) * grid["dx"] * grid["dy"]), mean=mean,
                variance=float(np.mean((chi - mean)**2)),
                minimum=float(np.min(chi)), maximum=float(np.max(chi)),
                below_initial=float(max(0.0, lower - np.min(chi))),
                above_initial=float(max(0.0, np.max(chi) - upper)))
