"""Solver de referência de Poisson periódico com FFT bidimensional."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, eq=False)
class PreparedPoissonFFT:
    """Autovalores do Laplaciano discreto na ordem dos modos de fft2."""

    shape: tuple[int, int]
    dx: float
    dy: float
    eigenvalues: np.ndarray


def _direction_eigenvalues(n, spacing):
    """Calcula os autovalores da segunda diferença central periódica."""
    frequencies = np.fft.fftfreq(n)
    # cos(2t) - 1 = -2 sin(t)**2.
    return -np.square(2.0 * np.sin(np.pi * frequencies) / spacing)


def prepare_poisson_fft(nx, ny, dx, dy):
    """Prepara os autovalores para a malha periódica de forma (Nx, Ny)."""
    if any(not isinstance(n, (int, np.integer)) or n < 3 for n in (nx, ny)):
        raise ValueError("Nx e Ny devem ser inteiros maiores ou iguais a 3.")
    nx, ny = int(nx), int(ny)

    if any(np.ndim(h) != 0 or np.iscomplexobj(h) for h in (dx, dy)):
        raise ValueError("Os espaçamentos de Poisson devem ser escalares reais.")
    try:
        dx, dy = float(dx), float(dy)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Os espaçamentos de Poisson devem ser positivos e finitos.") from exc
    if not (np.isfinite(dx) and np.isfinite(dy) and dx > 0.0 and dy > 0.0):
        raise ValueError("Os espaçamentos de Poisson devem ser positivos e finitos.")

    try:
        with np.errstate(over="raise", invalid="raise", divide="raise", under="ignore"):
            kx = _direction_eigenvalues(nx, dx)
            ky = _direction_eigenvalues(ny, dy)
            eigenvalues = kx[:, None] + ky[None, :]
    except FloatingPointError as exc:
        raise ValueError("Os autovalores de Poisson excedem a faixa da precisão dupla.") from exc
    if np.any(kx[1:] == 0.0) or np.any(ky[1:] == 0.0):
        raise ValueError("Os autovalores de Poisson são pequenos demais para a precisão dupla.")
    eigenvalues[0, 0] = 0.0
    eigenvalues.setflags(write=False)
    return PreparedPoissonFFT((nx, ny), dx, dy, eigenvalues)


def solve_poisson_fft(rhs, prepared):
    """Resolve Poisson periódico por FFT2 e IFFT2, com solução de média nula.

    A preparação deve usar os mesmos Nx, Ny, dx e dy da malha do RHS.
    """
    if not isinstance(prepared, PreparedPoissonFFT):
        raise ValueError("O Poisson por FFT2 requer a preparação de prepare_poisson_fft.")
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
    scale = float(np.max(np.abs(rhs)))
    with np.errstate(under="ignore"):
        mean_scaled = float(np.mean(rhs / scale)) if scale else 0.0
    if abs(mean_scaled) > roundoff:
        raise ValueError(
            "RHS incompatível com Poisson periódico. "
            f"Média global {mean_scaled * scale:.6e} em módulo acima de "
            f"{roundoff * scale:.6e}."
        )

    with np.errstate(over="raise", invalid="raise", divide="raise"):
        spectrum = np.fft.fft2(rhs)
        if not np.isfinite(spectrum).all():
            raise FloatingPointError("A FFT2 produziu coeficientes não finitos no Poisson.")
        spectrum[0, 0] = 0.0
        eigenvalues = prepared.eigenvalues
        # Os dois blocos contêm todos os modos menos (0,0).
        for block, divisor in (
            (spectrum[1:, :], eigenvalues[1:, :]),
            (spectrum[0, 1:], eigenvalues[0, 1:]),
        ):
            # Um divisor subnormal pode estourar no recíproco da divisão complexa.
            block.real /= divisor
            block.imag /= divisor
        phi_complex = np.fft.ifft2(spectrum)

    if not np.isfinite(phi_complex).all():
        raise FloatingPointError("A IFFT2 produziu valores não finitos no Poisson.")
    phi_scale = float(np.max(np.abs(phi_complex.real)))
    if np.max(np.abs(phi_complex.imag)) > roundoff * phi_scale:
        raise FloatingPointError(
            "A parte imaginária residual da solução de Poisson por FFT2 excede a tolerância."
        )
    return phi_complex.real
