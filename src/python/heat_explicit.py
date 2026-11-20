"""Euler explícito para du/dt = Laplaciano(u) + fonte em malha periódica.

Os campos têm forma (Nx, Ny), com x no eixo 0 e y no eixo 1. A formulação
e o limite de estabilidade estão nas seções 2.4 e 2.7 da fundamentação.
"""

import numpy as np

from src.python.operators import laplacian


def stable_time_step(grid, cfl):
    """Retorna dt = cfl / [2(1/dx² + 1/dy²)], com 0 < cfl <= 1.

    cfl = 1 corresponde ao limite de estabilidade; nesse limite, o modo
    de maior frequência pode alternar de sinal sem perder amplitude.
    """
    cfl = float(cfl)
    if not np.isfinite(cfl) or not 0 < cfl <= 1:
        raise ValueError("O cfl deve ser finito e estar no intervalo (0, 1].")

    # A soma dos inversos quadráticos expressa o limite difusivo obtido
    # pelo fator de amplificação do Laplaciano central em duas dimensões.
    inverse_spacing = 1 / grid["dx"] ** 2 + 1 / grid["dy"] ** 2
    return cfl / (2 * inverse_spacing)


def heat_step(u, source, grid, dt):
    """Retorna u^(n+1) = u^n + dt * [Laplaciano_h(u^n) + fonte].

    Campo e fonte ocupam as mesmas posições periódicas; as entradas não
    são alteradas. O chamador fornece dt e o estado no instante n.
    """
    u = np.asarray(u, dtype=np.float64)
    source = np.asarray(source, dtype=np.float64)
    shape = (grid["nx"], grid["ny"])
    if u.shape != shape or source.shape != shape:
        raise ValueError("O campo e a fonte devem ter forma (Nx, Ny) da malha.")
    if not np.all(np.isfinite(u)) or not np.all(np.isfinite(source)):
        raise ValueError("O campo e a fonte devem conter apenas valores finitos.")

    # Um passo acima do limite pode amplificar modos da malha mesmo quando
    # campo e fonte são finitos.
    dt = float(dt)
    if not np.isfinite(dt) or dt <= 0 or dt > stable_time_step(grid, 1.0):
        raise ValueError("O passo temporal deve ser positivo e respeitar o limite estável.")

    # laplacian obtém os vizinhos periódicos; a expressão inteira usa u^n.
    # O novo array evita misturar valores de dois instantes no mesmo passo.
    u_next = u + dt * (laplacian(u, grid) + source)
    # Comunicar ao chamador qualquer resultado não finito produzido no passo.
    if not np.all(np.isfinite(u_next)):
        raise FloatingPointError("A atualização produziu valores não finitos.")
    return u_next
