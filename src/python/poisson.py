"""Preparação e resolução de Poisson em uma malha periódica."""

from dataclasses import dataclass
from typing import NamedTuple

import numpy as np

from src.python.thomas import Thomas


@dataclass(frozen=True, eq=False)
class PreparedPoisson:
    """Guarda k na ordem da FFT e a fatoração do modo m em regular_systems[m-1].

    zero_mode_system corresponde às incógnitas com índices j de 1 a Ny-1.
    """

    shape: tuple[int, int]
    dx: float
    dy: float
    k: np.ndarray
    regular_systems: tuple
    zero_mode_system: tuple


class _MeanSplitSystem(NamedTuple):
    factors: tuple
    response: np.ndarray
    denominator: float


def _prepare_regular_mode(neighbors, diagonal, k):
    try:
        return Thomas.prepare_cyclic_thomas(neighbors, diagonal, neighbors)
    except ZeroDivisionError:
        # Para M = Dyy + kI, M @ ones = k * ones. Separar essa direção
        # evita o cancelamento do denominador cíclico quando k se aproxima de zero.
        factors = Thomas.prepare_thomas(neighbors[:-2], diagonal[1:], neighbors[:-2])
        response = Thomas.solve_thomas(factors, np.full(len(diagonal) - 1, k))
        denominator = 1.0 - np.sum(response) / len(diagonal)
        if denominator <= 0.0:
            raise ZeroDivisionError("Denominador inválido na resolução com média separada.")
        response.setflags(write=False)
        return _MeanSplitSystem(factors, response, denominator)


def prepare_poisson(nx, ny, dx, dy):
    """Prepara os sistemas em y para a malha periódica de forma (Nx, Ny)."""
    if any(not isinstance(n, (int, np.integer)) or n < 3 for n in (nx, ny)):
        raise ValueError("Nx e Ny devem ser inteiros maiores ou iguais a 3.")
    nx, ny = int(nx), int(ny)

    if any(np.ndim(h) != 0 or np.iscomplexobj(h) for h in (dx, dy)):
        raise ValueError("Os espaçamentos de Poisson devem ser escalares reais.")
    try:
        dx, dy = float(dx), float(dy)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Os espaçamentos de Poisson devem ser positivos e finitos.") from exc
    if not (np.isfinite(dx) and np.isfinite(dy) and dx > 0 and dy > 0):
        raise ValueError("Os espaçamentos de Poisson devem ser positivos e finitos.")

    modes = np.arange(nx)
    # cos(2t) - 1 = -2 sin(t)**2. Os modos m e Nx-m têm o mesmo autovalor.
    angle = np.pi * np.minimum(modes, nx - modes) / nx
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
            k = -np.square(2.0 * np.sin(angle) / dx)
            neighbor = np.square(np.float64(1.0) / dy)
            center = k - 2.0 * neighbor
    except FloatingPointError as exc:
        raise ValueError("Os coeficientes de Poisson excedem a faixa da precisão dupla.") from exc
    if neighbor == 0.0 or np.any(k[1:] == 0.0):
        raise ValueError("Os coeficientes de Poisson são pequenos demais para a precisão dupla.")
    k[0] = 0.0

    neighbors = np.full(ny, neighbor, dtype=np.float64)
    # Fixar a incógnita j=0 elimina os cantos e deixa Ny-1 incógnitas.
    reduced_neighbors = neighbors[:-2]
    reduced_center = np.full(ny - 1, center[0], dtype=np.float64)
    zero_mode_system = Thomas.prepare_thomas(reduced_neighbors, reduced_center, reduced_neighbors)

    regular_systems = []
    for m in range(1, nx):
        diagonal = np.full(ny, center[m], dtype=np.float64)
        try:
            system = _prepare_regular_mode(neighbors, diagonal, k[m])
        except ZeroDivisionError as exc:
            raise ZeroDivisionError(
                f"Falha na preparação do modo m={m} de Poisson. {exc}"
            ) from exc
        except FloatingPointError as exc:
            raise ValueError(
                f"Coeficientes auxiliares fora da faixa da precisão dupla no modo m={m}."
            ) from exc
        regular_systems.append(system)

    k.setflags(write=False)
    return PreparedPoisson((nx, ny), dx, dy, k, tuple(regular_systems), zero_mode_system)


def _normalized_mean(values):
    """Retorna a média dividida pelo módulo máximo e a escala usada."""
    scale = float(np.max(np.abs(values)))
    if scale == 0.0:
        return 0.0, 0.0
    with np.errstate(under="ignore"):
        return float(np.mean(values / scale)), scale


def _solve_mean_split(system, rhs, k):
    """Resolve um modo regular separando a média em y das flutuações."""
    solution = np.zeros_like(rhs)
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        for data, values in ((rhs.real, solution.real), (rhs.imag, solution.imag)):
            mean_scaled, scale = _normalized_mean(data)
            mean_rhs = mean_scaled * scale
            values[1:] = Thomas.solve_thomas(system.factors, data[1:] - mean_rhs)
            mean_scaled, scale = _normalized_mean(values)
            # Com z[0]=0 e média nula na solução final, z satisfaz
            # T z = rhs' + k * mean(z). A resposta guardada é T^{-1} k.
            mean_z = mean_scaled * scale / system.denominator
            values[1:] += mean_z * system.response
            values -= mean_z
            values += mean_rhs / k
    return solution


def solve_poisson(rhs, prepared):
    """Resolve Poisson periódico para um RHS real de forma (Nx, Ny).

    Retorna o campo em float64 com média nula e reutiliza as fatorações.
    A preparação deve usar os mesmos Nx, Ny, dx e dy da malha do RHS.
    Uma média incompatível do RHS gera ValueError. Uma média residual de
    arredondamento é removida exclusivamente do coeficiente constante.
    """
    if not isinstance(prepared, PreparedPoisson):
        raise ValueError("O Poisson requer os sistemas retornados por prepare_poisson.")
    rhs = np.asarray(rhs)
    if rhs.shape != prepared.shape:
        raise ValueError("O lado direito de Poisson deve ter a forma da malha preparada.")
    if rhs.dtype.kind not in "iuf":
        raise ValueError("O lado direito de Poisson deve conter valores reais numéricos.")
    with np.errstate(over="ignore"):
        rhs = rhs.astype(np.float64, copy=False)
    if not np.isfinite(rhs).all():
        raise ValueError("O lado direito de Poisson deve ser finito em precisão dupla.")

    roundoff = 64 * float(np.finfo(np.float64).eps)
    mean_scaled, q_scale = _normalized_mean(rhs)
    if abs(mean_scaled) > roundoff:
        raise ValueError(
            "RHS incompatível com Poisson periódico. "
            f"Média global {mean_scaled * q_scale:.6e} em módulo acima de "
            f"{roundoff * q_scale:.6e}."
        )

    with np.errstate(over="raise", invalid="raise"):
        q_hat = np.fft.fft(rhs, axis=0)
    if not np.isfinite(q_hat).all():
        raise FloatingPointError("A FFT produziu coeficientes não finitos no solver de Poisson.")

    phi_hat = np.zeros(q_hat.shape, dtype=np.complex128)
    zero_rhs = q_hat[0].real
    zero_mode = phi_hat[0].real
    # A média em y de Q_hat[0, :] é o coeficiente constante nas duas direções.
    with np.errstate(over="raise", invalid="raise"):
        mean_scaled, scale = _normalized_mean(zero_rhs)
        reduced_rhs = zero_rhs[1:] - mean_scaled * scale
        # A incógnita j=0 fica fixada durante a resolução do sistema reduzido.
        zero_mode[1:] = Thomas.solve_thomas(prepared.zero_mode_system, reduced_rhs)
        mean_scaled, scale = _normalized_mean(zero_mode)
        zero_mode -= mean_scaled * scale

    for m, system in enumerate(prepared.regular_systems, start=1):
        if isinstance(system, _MeanSplitSystem):
            phi_hat[m] = _solve_mean_split(system, q_hat[m], prepared.k[m])
        else:
            phi_hat[m] = Thomas.solve_cyclic_thomas(system, q_hat[m])

    with np.errstate(over="raise", invalid="raise"):
        phi_complex = np.fft.ifft(phi_hat, axis=0)
    if not np.isfinite(phi_complex).all():
        raise FloatingPointError("A IFFT produziu valores não finitos no solver de Poisson.")
    phi_scale = float(np.max(np.abs(phi_complex.real)))
    if np.max(np.abs(phi_complex.imag)) > roundoff * phi_scale:
        raise FloatingPointError(
            "A parte imaginária residual da solução de Poisson excede a tolerância."
        )
    return phi_complex.real
