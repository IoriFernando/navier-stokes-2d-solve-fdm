"""Execuções de Taylor–Green para o refinamento espacial (microetapa 11.4).

Cada execução chama `tg.executar` da etapa 9 (Python) ou `executar_fortran` da
10.13 (o mesmo `tg.executar` com o avanço feito por `run_component`). Assim,
condição inicial, critérios de divergência, momento e pressão média e cálculo
dos erros são os já validados. Esta camada só escolhe malha e passo, mede o
tempo de parede e grava campos finais e diagnósticos para retomada.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.refinamento.casos.taylor_green
"""

import time

import numpy as np

from experiments.fortran.validacao import valida_taylor_green as vtg
from experiments.refinamento.comum import execucoes, protocolo
from experiments.solver.validacao import valida_taylor_green as tg

LINGUAGENS = ("python", "fortran")


def parametros(linguagem, n, passos):
    return dict(caso="taylor_green", linguagem=linguagem,
                perfil=protocolo.PERFIL if linguagem == "fortran" else None,
                lx=tg.PERIODO, ly=tg.PERIODO, nx=n, ny=n, re=protocolo.TG_RE,
                dt=protocolo.TG_TEMPO_FINAL / passos, passos=passos)


def identificador(linguagem, n, passos):
    rotulo = f"fortran-{protocolo.PERFIL}" if linguagem == "fortran" else "python"
    return protocolo.identificador("tg", rotulo, f"n{n:03d}", f"p{passos:05d}")


def _tabela(dados):
    """Diagnósticos por passo como array (passos + 1, 13); None vira NaN."""
    return np.array([[np.nan if dado[c] is None else dado[c] for c in vtg.DIAGNOSTICOS]
                     for dado in dados], dtype=np.float64)


def _executar(linguagem, n, passos):
    p = parametros(linguagem, n, passos)
    inicio = time.perf_counter()
    if linguagem == "python":
        caso = tg.executar("A", n, p["re"], p["dt"], passos)
    else:
        caso = vtg.executar_fortran(protocolo.PERFIL, "A", n, p["re"], p["dt"], passos)
    duracao = time.perf_counter() - inicio
    final = caso["final"]["numerico"]
    registro = dict(
        versao=protocolo.versao_codigo(), status="concluido",
        tempo_parede_s=duracao,
        tempo_inclui=("amostragem inicial, integração e cálculo dos erros no processo Python"
                      if linguagem == "python" else
                      "amostragem inicial em Python, escrita e leitura dos binários, processo "
                      "run_component (inicialização e integração) e cálculo dos erros"),
        memoria="não medida", resumo=caso["resumo"], erro_l2_final=caso["final"]["erro"],
        erro_energia_max=float(np.max(caso["erro_energia"])))
    arrays = dict(u=final["u"], v=final["v"], p=final["p"], omega=final["omega"],
                  diagnosticos=_tabela(caso["diagnosticos"]))
    return registro, arrays


def obter(linguagem, n, passos, pasta=execucoes.PASTA):
    """Execução concluída (carregada ou nova): (registro, arrays, reaproveitada)."""
    return execucoes.obter(identificador(linguagem, n, passos), parametros(linguagem, n, passos),
                           lambda: _executar(linguagem, n, passos), pasta)


def executar_todas(malhas=protocolo.MALHAS, pasta=execucoes.PASTA):
    """Todas as execuções do protocolo, indexadas por (linguagem, n, fator de dt)."""
    resultado = {}
    for n in malhas:
        for fator in protocolo.TG_FATORES_DT:
            passos = protocolo.TG_PASSOS_BASE[n] * fator
            for linguagem in LINGUAGENS:
                registro, arrays, reaproveitada = obter(linguagem, n, passos, pasta)
                resultado[(linguagem, n, fator)] = (registro, arrays)
                estado = "reaproveitada" if reaproveitada else f"{registro['tempo_parede_s']:.1f} s"
                print(f"TG {linguagem:7s} N={n:3d} passos={passos:5d}: {estado}", flush=True)
    return resultado


if __name__ == "__main__":
    executar_todas()
