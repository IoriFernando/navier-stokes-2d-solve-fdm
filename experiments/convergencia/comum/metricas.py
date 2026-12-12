"""Normas, ordens observadas e regressão log-log (etapa 12).

Funções puras sobre arrays e listas de números, sem leitura de arquivos.
Definições preservadas das etapas 9 e 11, numa malha uniforme de áreas
dx dy:

- L1 = dx dy sum |e| (forma integral, coerente com a L2 integral);
- L2 = sqrt(dx dy) ||e||_2, o `_l2` da etapa 9;
- Linf = max |e|;
- versões relativas: a mesma norma do erro dividida pela da referência.

Ordem local entre espaçamentos h1 > h2: p = log(E1/E2) / log(h1/h2), que se
reduz a log2(E1/E2) quando h1/h2 = 2. Erros nulos ou não finitos não têm
ordem definida: o resultado é None, nunca um valor substituto.
"""

import math

import numpy as np

MINIMO_PONTOS_REGRESSAO = 3


def normas(diferenca, referencia, dx, dy, media_nula=False):
    """L1, L2 e Linf absolutas e relativas de uma diferença de campos."""
    e = np.asarray(diferenca, dtype=np.float64)
    r = np.asarray(referencia, dtype=np.float64)
    if e.shape != r.shape:
        raise ValueError("Diferença e referência devem ter a mesma forma.")
    if not (np.isfinite(e).all() and np.isfinite(r).all()):
        raise FloatingPointError("Campo não finito na medida de erro.")
    if media_nula:
        e = e - np.mean(e)
    area = dx * dy
    absolutas = dict(l1=float(area * np.sum(np.abs(e))),
                     l2=float(math.sqrt(area) * np.linalg.norm(e.ravel())),
                     linf=float(np.max(np.abs(e))))
    escala = dict(l1=float(area * np.sum(np.abs(r))),
                  l2=float(math.sqrt(area) * np.linalg.norm(r.ravel())),
                  linf=float(np.max(np.abs(r))))
    relativas = {f"{k}_rel": (absolutas[k] / escala[k] if escala[k] > 0 else None) for k in absolutas}
    return dict(absolutas, **relativas)


def _positivo_finito(valor):
    return valor is not None and math.isfinite(valor) and valor > 0


def ordem_local(e1, e2, h1, h2):
    """Ordem observada entre (h1, e1) e (h2, e2); None se algum erro for nulo ou não finito."""
    if not (_positivo_finito(h1) and _positivo_finito(h2)) or h1 == h2:
        raise ValueError("Os espaçamentos devem ser positivos, finitos e distintos.")
    if not (_positivo_finito(e1) and _positivo_finito(e2)):
        return None
    return math.log(e1 / e2) / math.log(h1 / h2)


def ordens_locais(h, e):
    """Lista de ordens entre pontos consecutivos (len(h) - 1 valores)."""
    if len(h) != len(e):
        raise ValueError("h e e devem ter o mesmo tamanho.")
    return [ordem_local(e[i], e[i + 1], h[i], h[i + 1]) for i in range(len(h) - 1)]


def regressao_loglog(h, e):
    """Inclinação, intercepto e R^2 de log(e) = a + p log(h) por mínimos quadrados.

    Usa só pares com h e e positivos e finitos. Com menos de três pares
    válidos, devolve `suficiente=False` e inclinação None: dois pontos dão uma
    reta exata (R^2 = 1 trivial) e não medem a qualidade do ajuste.
    """
    pares = [(hi, ei) for hi, ei in zip(h, e) if _positivo_finito(hi) and _positivo_finito(ei)]
    resultado = dict(n_pontos=len(pares), descartados=len(h) - len(pares))
    if len(pares) < MINIMO_PONTOS_REGRESSAO:
        return dict(resultado, suficiente=False, inclinacao=None, intercepto=None, r2=None)
    x = np.log([p[0] for p in pares])
    y = np.log([p[1] for p in pares])
    inclinacao, intercepto = np.polyfit(x, y, 1)
    residuo = y - (intercepto + inclinacao * x)
    total = float(np.sum((y - np.mean(y))**2))
    r2 = 1.0 - float(np.sum(residuo**2)) / total if total > 0 else None
    return dict(resultado, suficiente=True, inclinacao=float(inclinacao), intercepto=float(intercepto), r2=r2)


def ordem_aparente(f_grossa, f_media, f_fina, razao=2.0):
    """Ordem aparente de uma grandeza escalar em três malhas com razão constante.

    p = log(|f_grossa - f_media| / |f_media - f_fina|) / log(razao). O
    indicador R = (f_media - f_fina) / (f_grossa - f_media) classifica:
    0 < R < 1 monotônica; R < 0 oscilatória; R >= 1 divergente. A ordem só é
    informada no caso monotônico; nos demais, ou com diferença nula, é None.
    """
    valores = (f_grossa, f_media, f_fina)
    if not all(v is not None and math.isfinite(v) for v in valores):
        return dict(ordem=None, R=None, classificacao="dado não finito")
    d1, d2 = f_grossa - f_media, f_media - f_fina
    if d1 == 0 or d2 == 0:
        return dict(ordem=None, R=None, classificacao="diferença nula")
    r = d2 / d1
    if r < 0:
        return dict(ordem=None, R=r, classificacao="oscilatória")
    if r >= 1:
        return dict(ordem=None, R=r, classificacao="divergente")
    return dict(ordem=math.log(abs(d1) / abs(d2)) / math.log(razao), R=r, classificacao="monotônica")
