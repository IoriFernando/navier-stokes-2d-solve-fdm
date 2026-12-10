"""Validação cruzada do Thomas convencional e periódico: Python × Fortran (10.3).

Para cada caso, os mesmos dados (gerados pelo NumPy com semente fixa ou
copiados dos testes Python) são resolvidos por quatro caminhos:

1. solução conhecida x_exato, com d = M x_exato;
2. src/python/thomas.py;
3. numpy.linalg.solve sobre a matriz densa (montada só aqui, na validação);
4. build/<perfil>/run_thomas, que lê os dados em binário stream.

Critérios (tolerâncias de tests/test_thomas.py e test_cyclic_thomas.py e da 10.1):
- erro relativo L2 contra x_exato <= 1e-12;
- resíduo normalizado ||M x - d||_inf / (||M||_inf ||x||_inf + ||d||_inf) <= 1e-12;
- diferença Python × NumPy, relativa, <= 1e-12 (exceto coeficientes subnormais);
- diferença Python × Fortran, relativa em norma máxima, <= 64 max(eps, s_ulp),
  em que s_ulp é a variação relativa da solução Python quando d é deslocado
  de 1 ulp (critério 2 da microetapa 10.1);
- casos inválidos: mesma classe de erro (pivô ou denominador) nos dois códigos.
"""

import csv
import json
import platform
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import numpy as np

from src.python.thomas import Thomas


ROOT = Path(__file__).parents[3]
BUILD = ROOT / "build"
SAIDA = Path(__file__).parents[1] / "resultados" / "thomas"
PERFIS = ("debug", "release")
EPS = float(np.finfo(np.float64).eps)
TOL = 1e-12
STAT = dict(ok=0, dimensao=1, nao_finito=2, pivo=3, denominador=4, estouro=5)


def executavel(perfil):
    return BUILD / perfil / ("run_thomas.exe" if sys.platform == "win32" else "run_thomas")


def matriz_densa(algoritmo, a, b, c):
    """Matriz usada apenas na validação; o solver nunca a forma."""
    n = len(b)
    if algoritmo == "convencional":
        return np.diag(b) + np.diag(a, -1) + np.diag(c, 1)
    matriz = np.diag(b) + np.diag(a[1:], -1) + np.diag(c[:-1], 1)
    matriz[0, -1] += a[0]
    matriz[-1, 0] += c[-1]
    return matriz


def _diagonais_aleatorias(rng, algoritmo, n):
    """Diagonais não simétricas e diagonalmente dominantes por linha."""
    m = n - 1 if algoritmo == "convencional" else n
    a = rng.uniform(-1.0, 1.0, m)
    c = rng.uniform(-1.0, 1.0, m)
    b = 2.0 + rng.uniform(0.0, 1.0, n)
    return a, b, c


def casos():
    """Lista determinística de casos válidos e inválidos."""
    lista = []

    def adicionar(nome, algoritmo, a, b, c, x_exato=None, d=None, erro=None, numpy=True):
        a, b, c = (np.asarray(v, dtype=np.float64) for v in (a, b, c))
        if d is None:
            d = matriz_densa(algoritmo, a, b, c) @ x_exato
        lista.append(dict(nome=nome, algoritmo=algoritmo, a=a, b=b, c=c,
                          x_exato=x_exato, d=np.asarray(d), erro=erro, numpy=numpy))

    # Casos copiados de tests/test_thomas.py.
    adicionar("conv_uma_equacao", "convencional", [], [2.0], [], np.array([[3.0]]))
    adicionar("conv_python_complexo_n3", "convencional", [-1.0, -0.75], [4.0, 5.0, 6.0],
              [-0.5, -0.25], np.array([[1 + 2j, 0.5 - 1j], [-2 + 0.5j, 1 + 3j], [3 - 1j, -2 + 2j]]))
    for escala in (1e-200, 1e-13, 1e200):
        adicionar(f"conv_escala_{escala:.0e}", "convencional", [-escala], [4 * escala, 3 * escala],
                  [-escala], np.array([[1.0], [-2.0]]))
    adicionar("conv_pivo_nulo", "convencional", [1.0], [0.0, 2.0], [1.0],
              d=np.ones((2, 1)), erro="pivo")
    adicionar("conv_pivo_pequeno_para_a_escala", "convencional", [1.0], [1e-14, 2.0], [1.0],
              d=np.array([[1.0], [2.0]]), erro="pivo")

    # Casos copiados de tests/test_cyclic_thomas.py.
    adicionar("per_python_n4", "periodico", [-1.0] * 4, [4.0] * 4, [-1.0] * 4,
              np.array([[1.0], [2.0], [3.0], [4.0]]))
    adicionar("per_cantos_distintos_n3", "periodico", [-0.25, -1.0, -1.0], [4.0] * 3,
              [-1.0, -1.0, -0.5], np.array([[1.0], [2.0], [3.0]]))
    adicionar("per_python_complexo_n3", "periodico", [-0.25, -1.0, -0.75], [4.0, 5.0, 6.0],
              [-0.5, -0.25, -1.0],
              np.array([[1 + 2j, -2 + 1j], [2 - 1j, 0.5 + 2j], [3 + 0.5j, 4 - 3j]]))
    escala = 1e-160
    adicionar("per_escala_1e-160", "periodico", escala * np.array([-0.25, -1.0, -0.75]),
              escala * np.array([4.0, 5.0, 6.0]), escala * np.array([-0.5, -0.25, -1.0]),
              np.array([[1.0, -2.0], [2.0, 0.5], [3.0, 4.0]]))
    escala = 1e-310
    esperado = np.array([[1 + 2j, 2 - 1j], [-2 + 1j, 3j], [2 + 4j, 0.5 - 1j]])
    unitaria = np.full((3, 3), -1.0)
    np.fill_diagonal(unitaria, 4.0)
    # Como no Python: o RHS é escalado depois do produto pela matriz unitária.
    adicionar("per_subnormal_1e-310", "periodico", [-escala] * 3, [4 * escala] * 3, [-escala] * 3,
              esperado, d=escala * (unitaria @ esperado), numpy=False)
    adicionar("per_denominador_nulo", "periodico", [-1.0] * 3, [2.0] * 3, [-1.0] * 3,
              d=np.zeros((3, 1)), erro="denominador")
    adicionar("per_pivo_nulo_auxiliar", "periodico", [4.0, -1.0, -1.0], [4.0] * 3, [-1.0] * 3,
              d=np.ones((3, 1)), erro="pivo")

    # Formato do ADI: -beta, 1 + 2 beta, -beta (beta moderado e grande).
    for beta in (0.4, 40.0):
        n = 64
        i = np.arange(n)
        x = np.column_stack([np.sin(2 * np.pi * k * i / n) + 0.1 * k for k in (1, 2, 3)])
        adicionar(f"per_adi_beta_{beta:g}_n64", "periodico", [-beta] * n, [1 + 2 * beta] * n,
                  [-beta] * n, x)

    # Casos pseudoaleatórios com semente fixa; os dados são gravados para o Fortran.
    rng = np.random.default_rng(20261209)
    for algoritmo, tamanhos in (("convencional", (2, 10, 64, 257)), ("periodico", (3, 17, 64, 257))):
        for n in tamanhos:
            a, b, c = _diagonais_aleatorias(rng, algoritmo, n)
            x_real = rng.uniform(-1.0, 1.0, (n, 3))
            x_cplx = rng.uniform(-1.0, 1.0, (n, 2)) + 1j * rng.uniform(-1.0, 1.0, (n, 2))
            prefixo = "conv" if algoritmo == "convencional" else "per"
            adicionar(f"{prefixo}_aleatorio_real_n{n}", algoritmo, a, b, c, x_real)
            adicionar(f"{prefixo}_aleatorio_complexo_n{n}", algoritmo, a, b, c, x_cplx)
    return lista


def resolver_python(caso, d=None):
    """Mesma sequência do Fortran: prepara uma vez e resolve cada coluna."""
    a, b, c = caso["a"], caso["b"], caso["c"]
    d = caso["d"] if d is None else d
    if caso["algoritmo"] == "convencional":
        fatores = Thomas.prepare_thomas(a, b, c)
        return np.column_stack([Thomas.solve_thomas(fatores, d[:, j]) for j in range(d.shape[1])])
    return Thomas.solve_cyclic_thomas_batch(Thomas.prepare_cyclic_thomas(a, b, c), d)


def resolver_fortran(caso, perfil):
    """Grava namelist e binário, executa run_thomas e lê a solução."""
    a, b, c, d = caso["a"], caso["b"], caso["c"], caso["d"]
    complexo = np.iscomplexobj(d)
    with tempfile.TemporaryDirectory() as pasta:
        pasta = Path(pasta)
        (pasta / "sistema.nml").write_text(
            f"&sistema algoritmo='{caso['algoritmo']}', tipo='{'complexo' if complexo else 'real'}', "
            f"n={len(b)}, m={d.shape[1]} /\n", encoding="ascii")
        dados = d.astype(np.complex128 if complexo else np.float64)
        with open(pasta / "entrada.bin", "wb") as arquivo:
            for vetor in (a, b, c):
                vetor.astype(np.float64).tofile(arquivo)
            dados.ravel(order="F").tofile(arquivo)
        processo = subprocess.run(
            [str(executavel(perfil)), str(pasta / "sistema.nml"), str(pasta / "entrada.bin"),
             str(pasta / "saida.bin")], capture_output=True, text=True, timeout=60)
        if processo.returncode != 0:
            raise RuntimeError(f"run_thomas ({perfil}) terminou com código {processo.returncode}: "
                               f"{processo.stderr.strip()}")
        stat = int(processo.stdout.split()[1])
        if stat != STAT["ok"]:
            return stat, None
        x = np.fromfile(pasta / "saida.bin", dtype=dados.dtype).reshape(d.shape, order="F")
    return stat, x


def _norma(v, ordem=2):
    return float(np.linalg.norm(np.ravel(v), ordem))


def metricas_erro(x, referencia):
    """Erros absoluto máximo, L2 e relativo L2; relativo é None se a referência é nula."""
    erro = x - referencia
    l2 = _norma(erro)
    escala = _norma(referencia)
    return dict(erro_abs_max=_norma(erro, np.inf), erro_abs_l2=l2,
                erro_rel_l2=l2 / escala if escala > 0 else None)


def metricas_residuo(matriz, x, d):
    """Normas do resíduo r = M x - d e resíduo normalizado (erro regressivo)."""
    r = matriz @ x - d
    escala = (np.linalg.norm(matriz, np.inf) * _norma(x, np.inf) + _norma(d, np.inf))
    linf = _norma(r, np.inf)
    return dict(residuo_l2=_norma(r), residuo_linf=linf,
                residuo_normalizado=linf / escala if escala > 0 else linf)


def sensibilidade_ulp(caso, x_python):
    """Variação relativa da solução Python quando d é deslocado de 1 ulp."""
    d = caso["d"]
    if np.iscomplexobj(d):
        deslocado = (np.nextafter(d.real, np.inf) + 1j * np.nextafter(d.imag, np.inf))
    else:
        deslocado = np.nextafter(d, np.inf)
    variacao = resolver_python(caso, deslocado) - x_python
    return _norma(variacao, np.inf) / _norma(x_python, np.inf)


def validar_caso(caso, perfis=PERFIS):
    linha_base = dict(caso=caso["nome"], algoritmo=caso["algoritmo"], n=len(caso["b"]),
                      m=caso["d"].shape[1],
                      tipo="complex128" if np.iscomplexobj(caso["d"]) else "float64")
    linhas, solucoes = [], {}
    if caso["erro"] is not None:
        try:
            resolver_python(caso)
            erro_python = None
        except ZeroDivisionError as exc:
            erro_python = "denominador" if "Denominador" in str(exc) else "pivo"
        for perfil in perfis:
            stat, _ = resolver_fortran(caso, perfil)
            aprovado = erro_python == caso["erro"] and stat == STAT[caso["erro"]]
            linhas.append(dict(linha_base, perfil=perfil, erro_esperado=caso["erro"],
                               erro_python=erro_python, stat_fortran=stat, aprovado=aprovado))
        return linhas, solucoes

    matriz = matriz_densa(caso["algoritmo"], caso["a"], caso["b"], caso["c"])
    x_python = resolver_python(caso)
    x_numpy = np.linalg.solve(matriz, caso["d"]) if caso["numpy"] else None
    s_ulp = sensibilidade_ulp(caso, x_python)
    limite_pf = 64 * max(EPS, s_ulp)
    solucoes.update({f"{caso['nome']}__exata": caso["x_exato"], f"{caso['nome']}__python": x_python})
    if x_numpy is not None:
        solucoes[f"{caso['nome']}__numpy"] = x_numpy
    python_exato = metricas_erro(x_python, caso["x_exato"])
    python_numpy = metricas_erro(x_python, x_numpy)["erro_rel_l2"] if x_numpy is not None else None
    for perfil in perfis:
        stat, x_fortran = resolver_fortran(caso, perfil)
        linha = dict(linha_base, perfil=perfil, stat_fortran=stat, tolerancia=TOL,
                     python_erro_rel_l2=python_exato["erro_rel_l2"],
                     python_numpy_rel_l2=python_numpy, s_ulp=s_ulp, limite_python_fortran=limite_pf)
        if x_fortran is None:
            linhas.append(dict(linha, aprovado=False, observacao="Fortran retornou erro"))
            continue
        solucoes[f"{caso['nome']}__fortran_{perfil}"] = x_fortran
        linha.update(metricas_erro(x_fortran, caso["x_exato"]))
        linha.update(metricas_residuo(matriz, x_fortran, caso["d"]))
        dif = _norma(x_fortran - x_python, np.inf)
        linha.update(dif_python_fortran_max=dif,
                     dif_python_fortran_rel=dif / _norma(x_python, np.inf),
                     identico_bit_a_bit=bool(np.array_equal(
                         np.ascontiguousarray(x_fortran).view(np.int64),
                         np.ascontiguousarray(x_python).view(np.int64))))
        if x_numpy is not None:
            linha["dif_numpy_fortran_rel"] = metricas_erro(x_fortran, x_numpy)["erro_rel_l2"]
        linha["aprovado"] = bool(
            linha["erro_rel_l2"] <= TOL and python_exato["erro_rel_l2"] <= TOL
            and linha["residuo_normalizado"] <= TOL
            and (python_numpy is None or python_numpy <= TOL)
            and linha["dif_python_fortran_rel"] <= limite_pf)
        linha["observacao"] = "" if caso["numpy"] else "sem numpy.linalg.solve: coeficientes subnormais"
        linhas.append(linha)
    return linhas, solucoes


def main(perfis=PERFIS):
    for perfil in perfis:
        if not executavel(perfil).exists():
            raise FileNotFoundError(f"Compile o perfil {perfil}: {executavel(perfil)} ausente.")
    linhas, solucoes = [], {}
    for caso in casos():
        novas, sol = validar_caso(caso, perfis)
        linhas += novas
        solucoes.update(sol)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True, cwd=ROOT).stdout.strip()
    SAIDA.mkdir(parents=True, exist_ok=True)
    campos = sorted({chave for linha in linhas for chave in linha},
                    key=lambda k: list(linhas[0]).index(k) if k in linhas[0] else 99)
    with open(SAIDA / "validacao_thomas.csv", "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(linhas)
    np.savez(SAIDA / "solucoes_thomas.npz", **solucoes)
    resumo = dict(
        experimento="10.3 — Thomas convencional e periódico, Python × Fortran",
        data=datetime.now().isoformat(timespec="seconds"), commit=commit,
        python=platform.python_version(), numpy=np.__version__, perfis=list(perfis),
        casos=len({linha["caso"] for linha in linhas}), linhas=len(linhas),
        aprovadas=sum(linha["aprovado"] for linha in linhas),
        identicas_bit_a_bit=sum(bool(linha.get("identico_bit_a_bit")) for linha in linhas),
        maior_erro_rel_l2=max(linha.get("erro_rel_l2") or 0.0 for linha in linhas),
        maior_residuo_normalizado=max(linha.get("residuo_normalizado", 0.0) for linha in linhas),
        maior_dif_python_fortran_rel=max(linha.get("dif_python_fortran_rel", 0.0) for linha in linhas),
        tolerancias=dict(erro_rel_l2=TOL, residuo_normalizado=TOL, python_numpy=TOL,
                         python_fortran="64 max(eps, s_ulp)"),
        aprovado=all(linha["aprovado"] for linha in linhas),
    )
    (SAIDA / "validacao_thomas.json").write_text(
        json.dumps(resumo, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for linha in linhas:
        if not linha["aprovado"]:
            print("REPROVADO:", linha)
    print(json.dumps(resumo, indent=2, ensure_ascii=False))
    return 0 if resumo["aprovado"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
