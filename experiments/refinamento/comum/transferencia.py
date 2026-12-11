"""Transferência entre malhas escalonadas periódicas e normas de diferença (11.3).

A malha fina tem o dobro de células em cada direção. Com x_primary = i dx e
x_secondary = (i + 1/2) dx, as posições grossas coincidem com posições finas
ou ficam no ponto médio de duas delas:

- p e chi (centros): média dos 2 x 2 centros finos da célula grossa;
- u em (x_primary, y_secondary): média das duas faces finas na mesma x,
  em y_secondary fino 2J e 2J + 1;
- v em (x_secondary, y_primary): média análoga em x;
- omega (vértices): injeção, pois o vértice grosso (I, J) é o vértice fino (2I, 2J).

As médias são de segunda ordem para valores pontuais suaves. A média 2 x 2
preserva a média de p e chi; nas faces, a média de duas faces finas preserva o
fluxo através da face grossa. A injeção não introduz erro de interpolação. A restrição de
256^2 para N^2 aplica a de razão 2 sucessivamente.
"""

import numpy as np

TIPOS = dict(u="u", v="v", p="centro", chi="centro", omega="vertice")


def restringir(campo, tipo):
    """Restrição de razão 2 de um campo (nx, ny) com nx e ny pares."""
    campo = np.asarray(campo, dtype=np.float64)
    if campo.ndim != 2 or campo.shape[0] % 2 or campo.shape[1] % 2:
        raise ValueError("A restrição exige campo 2D com dimensões pares.")
    if tipo == "centro":
        return 0.25 * (campo[0::2, 0::2] + campo[1::2, 0::2] + campo[0::2, 1::2] + campo[1::2, 1::2])
    if tipo == "u":
        return 0.5 * (campo[0::2, 0::2] + campo[0::2, 1::2])
    if tipo == "v":
        return 0.5 * (campo[0::2, 0::2] + campo[1::2, 0::2])
    if tipo == "vertice":
        return campo[0::2, 0::2].copy()
    raise ValueError(f"Tipo de posição desconhecido: {tipo}.")


def restringir_para(campo, tipo, n_destino):
    """Restrições sucessivas de razão 2 até nx = n_destino."""
    while campo.shape[0] > n_destino:
        campo = restringir(campo, tipo)
    if campo.shape[0] != n_destino:
        raise ValueError("A razão entre as malhas deve ser potência de 2.")
    return campo


def normas(diferenca, referencia, dx, dy, media_nula=False):
    """L2 integral, L-infinito e versões relativas de uma diferença de campos.

    L2 = sqrt(dx dy sum e^2), como `_l2` da etapa 9. Com `media_nula`, remove a
    média da diferença (pressão definida a menos de constante).
    """
    e = np.asarray(diferenca, dtype=np.float64)
    if media_nula:
        e = e - np.mean(e)
    r = np.asarray(referencia, dtype=np.float64)
    l2 = float(np.sqrt(dx * dy) * np.linalg.norm(e.ravel()))
    l2_ref = float(np.sqrt(dx * dy) * np.linalg.norm(r.ravel()))
    linf, linf_ref = float(np.max(np.abs(e))), float(np.max(np.abs(r)))
    return dict(l2=l2, linf=linf, l2_rel=l2 / l2_ref if l2_ref else None,
                linf_rel=linf / linf_ref if linf_ref else None)
