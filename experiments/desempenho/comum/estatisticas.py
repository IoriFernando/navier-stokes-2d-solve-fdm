"""Estatísticas das medições de desempenho (microetapas 13.4-13.6).

A mediana é a estatística principal: é pouco sensível a execuções isoladas
perturbadas pelo sistema operacional. Média, desvio padrão amostral, mínimo,
máximo e coeficiente de variação (desvio / média) descrevem a dispersão.
"""

import math

import numpy as np

from experiments.convergencia.comum.metricas import ordem_local, regressao_loglog


def resumo(valores):
    """n, média, mediana, desvio padrão amostral, mínimo, máximo e CV de uma amostra."""
    x = np.asarray([float(v) for v in valores], dtype=np.float64)
    if x.size == 0 or not np.isfinite(x).all():
        raise ValueError("A amostra deve ser não vazia e finita.")
    media = float(np.mean(x))
    desvio = float(np.std(x, ddof=1)) if x.size > 1 else 0.0
    return dict(n=int(x.size), media=media, mediana=float(np.median(x)), desvio=desvio,
                minimo=float(np.min(x)), maximo=float(np.max(x)),
                cv=desvio / media if media > 0 else math.nan)


def razao(numerador, denominador):
    """Razão de duas medianas (speedup = T_python / T_fortran)."""
    if not (denominador > 0 and math.isfinite(numerador) and math.isfinite(denominador)):
        raise ValueError("A razão exige denominador positivo e valores finitos.")
    return numerador / denominador


def reducao_percentual(python, fortran):
    """Redução de python para fortran em %: 100 (1 - fortran / python)."""
    return 100.0 * (1.0 - razao(fortran, python))


def razoes_pareadas(python, fortran):
    """Razões por repetição (pares medidos em sequência): mediana, mínimo e máximo."""
    if set(python) != set(fortran):
        raise ValueError("As repetições das duas linguagens devem coincidir.")
    r = [razao(python[k], fortran[k]) for k in sorted(python)]
    return dict(mediana=float(np.median(r)), minimo=min(r), maximo=max(r))


def expoente_escala(celulas, tempos):
    """Expoentes locais e global (regressão log-log) de tempo ∝ células^alfa."""
    return dict(locais=[ordem_local(tempos[i + 1], tempos[i], celulas[i + 1], celulas[i])
                        for i in range(len(celulas) - 1)],
                regressao=regressao_loglog(celulas, tempos))
