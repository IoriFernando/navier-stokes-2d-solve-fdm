"""Ponte Python → Fortran para a validação cruzada dos componentes (etapa 10).

Grava o namelist &componente e as entradas float64 em ordem Fortran, executa
build/<perfil>/<programa>.exe e lê a saída como blocos float64 de formas
conhecidas. Não há cálculo numérico aqui: só intercâmbio de arquivos.
"""

import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[3]
BUILD = ROOT / "build"
PERFIS = ("debug", "release")
EPS = float(np.finfo(np.float64).eps)


def executavel(programa, perfil):
    """Caminho do executável de um perfil de compilação."""
    sufixo = ".exe" if (BUILD / perfil / f"{programa}.exe").exists() else ""
    return BUILD / perfil / f"{programa}{sufixo}"


def _valor_namelist(valor):
    if isinstance(valor, str):
        return f"'{valor}'"
    if isinstance(valor, bool):
        return ".true." if valor else ".false."
    if isinstance(valor, (int, np.integer)):
        return str(int(valor))
    if isinstance(valor, (list, tuple, np.ndarray)):
        return ", ".join(_valor_namelist(v) for v in valor)
    # repr de float64 tem ida e volta exata; o gfortran lê com arredondamento correto.
    return repr(float(valor))


def namelist(grupo, parametros):
    """Texto de um grupo de namelist com os parâmetros escalares."""
    itens = ", ".join(f"{chave}={_valor_namelist(valor)}" for chave, valor in parametros.items())
    return f"&{grupo} {itens} /\n"


def executar(programa, perfil, parametros, entradas=(), formas=(), grupo="componente",
             timeout=600):
    """Executa o programa e devolve (stat, lista de arrays de saída).

    As entradas são gravadas em ordem Fortran; cada forma de saída é lida na
    mesma ordem. Com stat diferente de zero, a lista de saídas é vazia.
    """
    with tempfile.TemporaryDirectory() as pasta:
        pasta = Path(pasta)
        (pasta / "componente.nml").write_text(namelist(grupo, parametros), encoding="ascii")
        with open(pasta / "entrada.bin", "wb") as arquivo:
            for valor in entradas:
                np.asarray(valor, dtype=np.float64).ravel(order="F").tofile(arquivo)
        processo = subprocess.run(
            [str(executavel(programa, perfil)), str(pasta / "componente.nml"),
             str(pasta / "entrada.bin"), str(pasta / "saida.bin")],
            capture_output=True, text=True, timeout=timeout)
        if processo.returncode != 0:
            raise RuntimeError(f"{programa} ({perfil}) terminou com código "
                               f"{processo.returncode}: {processo.stdout.strip()} "
                               f"{processo.stderr.strip()}")
        linhas = [linha.split() for linha in processo.stdout.splitlines()]
        stat = int(next(linha[1] for linha in linhas if linha and linha[0] == "stat"))
        if stat != 0:
            return stat, []
        dados = np.fromfile(pasta / "saida.bin", dtype=np.float64)
    saidas, inicio = [], 0
    for forma in formas:
        tamanho = int(np.prod(forma, dtype=np.int64))
        saidas.append(dados[inicio:inicio + tamanho].reshape(forma, order="F"))
        inicio += tamanho
    if inicio != dados.size:
        raise RuntimeError(f"{programa}: saída com {dados.size} valores; esperados {inicio}.")
    return stat, saidas


def bits_iguais(a, b):
    """Igualdade bit a bit de arrays float64 (distingue -0.0 e +0.0)."""
    a = np.ascontiguousarray(a, dtype=np.float64)
    b = np.ascontiguousarray(b, dtype=np.float64)
    return a.shape == b.shape and bool(np.array_equal(a.view(np.int64), b.view(np.int64)))


def diferenca(fortran, python, escala=None):
    """Métricas de ||F-P||: absoluta máxima, L2, relativa à escala e ULP máxima."""
    fortran = np.asarray(fortran, dtype=np.float64)
    python = np.asarray(python, dtype=np.float64)
    erro = fortran - python
    escala = float(np.max(np.abs(python))) if escala is None else float(escala)
    abs_max = float(np.max(np.abs(erro))) if erro.size else 0.0
    with np.errstate(divide="ignore", invalid="ignore"):
        ulp = np.where(erro == 0, 0.0, np.abs(erro) / np.spacing(np.abs(python)))
    return dict(abs_max=abs_max, l2=float(np.linalg.norm(erro.ravel())),
                rel=abs_max / escala if escala > 0 else abs_max,
                ulp_max=float(np.max(ulp)) if ulp.size else 0.0,
                bits_iguais=bits_iguais(fortran, python))
