"""Compara as propriedades de real(dp) e complex(dp) com o NumPy (microetapa 10.2).

Executa build/<perfil>/test_precision.exe, interpreta as linhas "chave valor"
e confere cada propriedade com numpy.finfo(numpy.float64),
numpy.finfo(numpy.complex128) e numpy.iinfo. Os reais são comparados pelo
padrão de 64 bits impresso pelo Fortran, sem tolerância: são constantes do
formato binary64 e devem ser idênticas.
"""

import json
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np


ROOT = Path(__file__).parents[3]
BUILD = ROOT / "build"
SAIDA = Path(__file__).parents[1] / "resultados" / "precisao" / "validacao_precisao.json"
PERFIS = ("debug", "release")
REAIS = ("epsilon", "tiny", "huge", "epsilon_complex", "literal_0_1_dp", "menor_subnormal")
INTEIROS = ("storage_size_real_dp", "storage_size_complex_dp", "storage_size_int32",
            "storage_size_int64", "kind_complex_igual_dp", "radix", "digits", "precision",
            "range", "minexponent", "maxexponent", "precision_complex", "huge_int32",
            "huge_int64", "falhas")
LOGICOS = ("ieee_support_datatype", "ieee_support_inf", "ieee_support_nan",
           "ieee_support_denormal", "ieee_support_rounding_nearest", "ieee_support_sqrt",
           "rounding_mode_nearest", "inf_nao_finito", "nan_detectado", "ieee_support_standard")


def executavel(perfil):
    nome = "test_precision.exe" if sys.platform == "win32" else "test_precision"
    return BUILD / perfil / nome


def interpretar(texto):
    """Converte a saída do teste Fortran em dicionário; falha se faltar chave."""
    valores = {}
    for linha in texto.splitlines():
        partes = linha.split()
        if len(partes) < 2 or partes[0] == "FALHA":
            continue
        chave = partes[0]
        if chave in REAIS:
            if len(partes) != 3:
                raise ValueError(f"{chave}: esperado valor decimal e padrão de bits.")
            decimal = float(partes[1])
            bits = np.int64(int(partes[2])).view(np.float64)
            if not np.isfinite(decimal) or not np.isfinite(bits):
                raise ValueError(f"{chave}: valor não finito ({partes[1]}).")
            if decimal != bits:
                raise ValueError(f"{chave}: decimal {partes[1]} difere do padrão de bits.")
            valores[chave] = float(bits)
        elif chave in INTEIROS:
            valores[chave] = int(partes[1])
        elif chave in LOGICOS:
            if partes[1] not in ("T", "F"):
                raise ValueError(f"{chave}: lógico inválido {partes[1]}.")
            valores[chave] = partes[1] == "T"
    faltando = sorted(set(REAIS + INTEIROS + LOGICOS) - set(valores))
    if faltando:
        raise ValueError(f"Saída Fortran incompleta; faltam: {', '.join(faltando)}.")
    return valores


def referencias_numpy():
    """Valores esperados segundo o NumPy, nas convenções do Fortran."""
    f64 = np.finfo(np.float64)
    c128 = np.finfo(np.complex128)
    faixa = int(np.floor(min(np.log10(f64.max), -np.log10(f64.smallest_normal))))
    return {
        "storage_size_real_dp": np.dtype(np.float64).itemsize * 8,
        "storage_size_complex_dp": np.dtype(np.complex128).itemsize * 8,
        "storage_size_int32": np.iinfo(np.int32).bits,
        "storage_size_int64": np.iinfo(np.int64).bits,
        "kind_complex_igual_dp": 1,
        "radix": 2,  # IEEE 754 binary64: base binária por definição.
        "digits": f64.nmant + 1,  # NumPy conta só os bits armazenados.
        "precision": f64.precision,
        "range": faixa,
        # O modelo Fortran usa mantissa em [1/2, 1); o NumPy, em [1, 2).
        "minexponent": f64.minexp + 1,
        "maxexponent": f64.maxexp,
        "precision_complex": c128.precision,
        "huge_int32": int(np.iinfo(np.int32).max),
        "huge_int64": int(np.iinfo(np.int64).max),
        "falhas": 0,
        "epsilon": float(f64.eps),
        "tiny": float(f64.smallest_normal),
        "huge": float(f64.max),
        "epsilon_complex": float(c128.eps),
        "literal_0_1_dp": float(np.float64(0.1)),
        "menor_subnormal": float(f64.smallest_subnormal),
        **{chave: True for chave in LOGICOS},
    }


def comparar(valores):
    """Retorna as linhas de comparação; aprovada exige igualdade exata."""
    linhas = []
    for chave, esperado in referencias_numpy().items():
        observado = valores[chave]
        if chave in REAIS:
            # Igualdade dos 64 bits: as constantes do formato são exatas.
            aprovada = (np.float64(observado).view(np.int64)
                        == np.float64(esperado).view(np.int64))
        else:
            aprovada = observado == esperado
        linhas.append(dict(propriedade=chave, fortran=observado, numpy=esperado,
                           aprovada=bool(aprovada)))
    return linhas


def executar(perfil):
    caminho = executavel(perfil)
    if not caminho.exists():
        raise FileNotFoundError(f"Executável ausente: {caminho}. Compile o perfil {perfil}.")
    processo = subprocess.run([str(caminho)], capture_output=True, text=True, timeout=60)
    valores = interpretar(processo.stdout)
    return dict(perfil=perfil, codigo_saida=processo.returncode, valores=valores,
                comparacoes=comparar(valores))


def _versao_gfortran():
    try:
        saida = subprocess.run(["gfortran", "--version"], capture_output=True, text=True)
        return saida.stdout.splitlines()[0]
    except (OSError, IndexError):
        return None


def _flags(perfil):
    """Flags efetivas do comando que compilou precision.f90."""
    comandos = BUILD / perfil / "compile_commands.json"
    if not comandos.exists():
        return None
    for item in json.loads(comandos.read_text(encoding="utf-8")):
        if item["file"].endswith("precision.f90") and "test_" not in item["file"]:
            partes = item["command"].split()
            return " ".join(p for p in partes if p.startswith("-") and not p.startswith(("-o", "-J", "-I", "-c")))
    return None


def main():
    resultados = [executar(perfil) for perfil in PERFIS]
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                            cwd=ROOT).stdout.strip()
    registro = dict(
        experimento="10.2 — propriedades de real(dp) e complex(dp) contra NumPy",
        data=datetime.now().isoformat(timespec="seconds"),
        commit=commit, python=platform.python_version(), numpy=np.__version__,
        compilador=_versao_gfortran(),
        perfis=[dict(r, flags=_flags(r["perfil"])) for r in resultados],
        aprovado=all(r["codigo_saida"] == 0 and all(c["aprovada"] for c in r["comparacoes"])
                     for r in resultados),
    )
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(registro, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for r in resultados:
        reprovadas = [c["propriedade"] for c in r["comparacoes"] if not c["aprovada"]]
        print(f"{r['perfil']}: código {r['codigo_saida']}, {len(r['comparacoes'])} propriedades, "
              f"reprovadas: {reprovadas or 'nenhuma'}")
    print("aprovado:", registro["aprovado"])
    return 0 if registro["aprovado"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
