"""Projeção de velocidades na malha escalonada periódica."""

import numpy as np

from src.python.grid import _real_field
from src.python.operators import _scalar_field, divergence, laplacian, pressure_gradient
from src.python.poisson import PreparedPoisson, solve_poisson
from src.python.poisson_fft import PreparedPoissonFFT, solve_poisson_fft


def _positive_scalar(value, name):
    message = f"{name} deve ser um escalar real positivo e finito."
    if np.ndim(value) != 0 or np.iscomplexobj(value):
        raise ValueError(message)
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(message) from exc
    if not np.isfinite(value) or value <= 0.0:
        raise ValueError(message)
    return value


def _projection_rhs(u_star, v_star, grid, dt):
    rhs = divergence(u_star, v_star, grid) / dt
    scale = np.max(np.abs(rhs))
    if scale == 0.0:
        return rhs

    roundoff = 64 * np.finfo(np.float64).eps
    with np.errstate(under="ignore"):
        mean_scaled = np.mean(rhs / scale)
    if abs(mean_scaled) > roundoff:
        # A soma das diferenças periódicas é zero. Para um campo quase
        # solenoidal, o arredondamento da média depende da escala das velocidades.
        mean = mean_scaled * scale
        bound = (
            np.max(np.abs(u_star)) * (roundoff / grid["dx"])
            + np.max(np.abs(v_star)) * (roundoff / grid["dy"])
        )
        if abs(mean) * dt <= bound:
            rhs -= mean
    return rhs


def project_velocity(u_star, v_star, p, grid, dt, re, prepared):
    """Retorna u_new, v_new, p_new e phi em float64 e preserva as entradas.

    u_star e v_star são as velocidades nas faces e p é a pressão anterior
    nos centros. Os campos têm forma (Nx, Ny) na malha de create_grid, com
    periodicidade em x e y tratada pelos operadores discretos e pelo Poisson.
    dt é o passo temporal e re é o número de Reynolds, positivos e finitos.

    O chamador prepara o Poisson uma vez por malha. A preparação retornada
    por prepare_poisson seleciona o solver híbrido e a retornada por
    prepare_poisson_fft seleciona a referência FFT2. A média do RHS pode
    ser ajustada dentro do erro de arredondamento da divergência periódica
    quando ultrapassa o limite relativo do solver, que fixa a média de phi.

    Segue os passos C, D e E do Algoritmo 12.1 de Danaila et al. (2006,
    cap. 12). Resolve laplacian(phi) = divergence(u_star, v_star) / dt
    (12.44, 12.49), subtrai dt * pressure_gradient(phi) das velocidades
    (12.53, 12.54) e calcula p_new = p + phi - dt/(2*re) * laplacian(phi)
    (12.55), com o Laplaciano avaliado diretamente em phi.
    """
    dt = _positive_scalar(dt, "O passo temporal")
    re = _positive_scalar(re, "O número de Reynolds")

    if isinstance(prepared, PreparedPoisson):
        solve = solve_poisson
    elif isinstance(prepared, PreparedPoissonFFT):
        solve = solve_poisson_fft
    else:
        raise ValueError("A projeção requer uma preparação do Poisson híbrido ou FFT2.")
    shape = (grid["nx"], grid["ny"])
    if (prepared.shape, prepared.dx, prepared.dy) != (shape, grid["dx"], grid["dy"]):
        raise ValueError("A preparação de Poisson é incompatível com a malha.")

    u_star = _real_field(u_star)
    v_star = _real_field(v_star)
    p = _scalar_field(p, grid)
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        rhs = _projection_rhs(u_star, v_star, grid, dt)
        phi = solve(rhs, prepared)
        gx, gy = pressure_gradient(phi, grid)
        u_new = u_star - dt * gx
        v_new = v_star - dt * gy

        lap_phi = laplacian(phi, grid)
        # Evita estouro em 2*re para re grande e preserva dt subnormal.
        pressure_factor = np.divide(dt, 2.0 * re) if re <= 1.0 else 0.5 * (dt / re)
        p_new = p + phi - pressure_factor * lap_phi

    return u_new, v_new, p_new, phi
