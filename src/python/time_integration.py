"""Extrapolação explícita por Adams–Bashforth para passo constante."""

import numpy as np

from src.python.grid import _real_field


def _finite_field(values):
    with np.errstate(over="ignore"):
        field = _real_field(values)
    if not np.isfinite(field).all():
        raise ValueError("Os campos de Adams–Bashforth devem conter apenas valores finitos.")
    return field


def adams_bashforth(H_atual, H_anterior=None):
    """Retorna a contribuição AB2 em um array float64 independente.

    Os campos reais devem ter a mesma forma. Um escalar tem forma ().
    Sem histórico, retorna uma cópia de H_atual para a partida por Euler.
    O chamador mantém o histórico e aplica o passo temporal constante.
    """
    atual = _finite_field(H_atual)
    if H_anterior is None:
        return atual.copy()

    anterior = _finite_field(H_anterior)
    if atual.shape != anterior.shape:
        raise ValueError("Os campos atual e anterior devem ter a mesma forma.")

    # Escreve 3H_atual/2 - H_anterior/2 como H_atual mais meia diferença.
    # Escalar antes da diferença evita estouro intermediário com dados grandes.
    with np.errstate(over="raise", invalid="raise"):
        return np.asarray(atual + (0.5 * atual - 0.5 * anterior))
