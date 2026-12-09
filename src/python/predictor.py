"""Preditor incremental de velocidades por AB2, Crank–Nicolson e ADI."""

import numpy as np

from src.python.adi import PreparedAdi, prepare_adi, solve_adi
from src.python.convection import convective_terms
from src.python.grid import _real_field
from src.python.operators import laplacian, pressure_gradient
from src.python.time_integration import adams_bashforth


def predictor(u, v, p, Hu_anterior, Hv_anterior, grid, dt, re, *, prepared=None):
    """Retorna (u_star, v_star, Hu, Hv) em float64 na malha periódica.

    Os dois históricos são campos da malha ou são ambos None, para a
    partida por Euler da convecção. Hu e Hv correspondem ao instante atual.
    A preparação opcional vem de prepare_adi(grid, dt, kappa=1/re) e é
    compartilhada pelos dois incrementos. Segue Danaila et al., cap. 12,
    equações (12.9) e (12.33)–(12.36), com p no instante atual.
    """
    if (Hu_anterior is None) != (Hv_anterior is None):
        raise ValueError("Forneça ambos os históricos convectivos ou ambos como None.")

    message = "dt e Re devem ser escalares reais, positivos e finitos."
    if any(np.ndim(value) != 0 or np.iscomplexobj(value) for value in (dt, re)):
        raise ValueError(message)
    try:
        dt, re = float(dt), float(re)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(message) from exc
    if not (np.isfinite(dt) and np.isfinite(re) and dt > 0.0 and re > 0.0):
        raise ValueError(message)

    u, v = _real_field(u), _real_field(v)
    hu, hv = convective_terms(u, v, grid)
    hu_ab2 = adams_bashforth(hu, Hu_anterior)
    hv_ab2 = adams_bashforth(hv, Hv_anterior)

    with np.errstate(over="raise", invalid="raise", divide="raise"):
        kappa = np.divide(1.0, re)
        if prepared is None:
            prepared = prepare_adi(grid, dt, kappa=kappa)
        elif not isinstance(prepared, PreparedAdi) or (
            prepared.shape, prepared.dx, prepared.dy, prepared.dt, prepared.kappa
        ) != (u.shape, grid["dx"], grid["dy"], dt, kappa):
            raise ValueError("A preparação do ADI é incompatível com a malha, dt ou Re.")

        gx, gy = pressure_gradient(p, grid)
        rhs_u = dt * (-gx + hu_ab2 + laplacian(u, grid) / re)
        rhs_v = dt * (-gy + hv_ab2 + laplacian(v, grid) / re)
        u_star = u + solve_adi(rhs_u, prepared)
        v_star = v + solve_adi(rhs_v, prepared)
    return u_star, v_star, hu, hv
