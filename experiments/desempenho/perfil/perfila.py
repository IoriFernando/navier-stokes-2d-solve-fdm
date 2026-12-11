"""Identificação de gargalos por profiling (microetapa 13.7).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.desempenho.perfil.perfila

Executado separadamente dos benchmarks, porque os perfiladores alteram os
tempos. Usa as mesmas configurações do cenário de passos fixos.

- Python: cProfile (`python -m cProfile`) no mesmo processo medido
  (`executa_python`). Tempo inclusivo (cumtime) das rotinas do avanço e tempo
  exclusivo (tottime) agrupado por módulo.
- Fortran: gprof, com os mesmos fontes e flags do perfil Release mais `-pg`,
  compilados em `build/perfil` (fora do build Release usado nos benchmarks).
  A ligação desliga o ASLR (sem ele o gmon.out sai vazio no MinGW-w64). O gprof
  do PE só conhece símbolos globais: rotinas privadas otimizadas (por exemplo
  substitute e cyclic_correction, símbolos locais) são atribuídas ao símbolo
  global anterior do mesmo objeto (no exemplo, o finalizador de
  cyclic_factors), o que preserva a atribuição por módulo.
  O gprof amostra só o código do executável: o tempo gasto em DLLs
  (libgfortran e UCRT: malloc, free, memcpy, memset, E/S) não é atribuído a
  nenhuma rotina e aparece como a diferença entre o tempo amostrado e o tempo
  de parede. Com -O3, rotinas pequenas podem ser incorporadas (inlining) às
  chamadoras e não aparecer separadamente.

Também mede, sem perfilador, as falhas de página e o tempo de núcleo por passo
(`falhas_de_pagina`), para avaliar o custo das alocações repetidas.

Grava `perfil_python.csv`, `perfil_fortran.csv`, `gargalos.csv`,
`falhas_de_pagina.csv` e os relatórios
de texto do gprof em `resultados/perfil/`.
"""

import csv
import pstats
import re
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np

from experiments.desempenho.benchmarks.executa_benchmarks import preparar
from experiments.desempenho.comum import medicao, protocolo as pr

SAIDA = pr.RESULTADOS / "perfil"
BUILD = pr.ROOT / "build" / "perfil"
FONTES = pr.ROOT / "src" / "fortran"
CONFIGURACOES = (("taylor_green", 64), ("taylor_green", 256), ("caso1", 64), ("caso3_01", 64),
                 ("caso3_01", 256))

# Mesma ordem do CMakeLists.txt.
FFTPACK = ("rk", "zffti", "zfftf", "zfftb", "cffti1", "cfftf1", "cfftb1", "passf", "passf2", "passf3",
           "passf4", "passf5", "passb", "passb2", "passb3", "passb4", "passb5")
NUCLEO = ("precision", "linear_solvers", "grid", "operators", "heat_explicit", "adi", "heat_implicit",
          "reductions", "poisson_fft", "projection", "convection", "time_integration", "predictor",
          "navier_stokes", "passive_scalar", "case_diagnostics", "initial_conditions")
FLAGS_RELEASE = ("-std=f2008", "-O3")

# Categorias comuns às duas linguagens (tempo exclusivo).
CATEGORIAS_PYTHON = {
    "adi.py": "ADI e Thomas", "thomas.py": "ADI e Thomas", "poisson_fft.py": "Poisson FFT",
    "_pocketfft.py": "Poisson FFT", "projection.py": "Projeção", "convection.py": "Convecção",
    "predictor.py": "Preditor e AB2", "time_integration.py": "Preditor e AB2",
    "operators.py": "Operadores", "navier_stokes.py": "Avanço e diagnósticos NS",
    "passive_scalar.py": "Escalar passivo", "kelvin_helmholtz_common.py": "Diagnósticos dos casos",
    "executa_python.py": "Laço do caso (driver)",
}
CATEGORIAS_FORTRAN = (
    (r"adi_mod|linear_solvers_mod", "ADI e Thomas"),
    (r"poisson_fft_mod|^_?(pass[fb]\d?|cfft[fb]1|cffti1|zfft[fbi])_?$", "Poisson FFT"),
    (r"projection_mod", "Projeção"), (r"convection_mod", "Convecção"),
    (r"predictor_mod|time_integration_mod", "Preditor e AB2"), (r"operators_mod", "Operadores"),
    (r"navier_stokes_mod", "Avanço e diagnósticos NS"), (r"passive_scalar_mod", "Escalar passivo"),
    (r"case_diagnostics_mod", "Diagnósticos dos casos"), (r"reductions_mod", "Somas pairwise (reductions)"),
    (r"MAIN__|simulate|run_case|run_component|run_field_component", "Laço do caso (driver)"),
)
# Rotinas medidas pelo tempo inclusivo (mesmo nome nas duas linguagens).
INCLUSIVAS = ("advance_step", "predictor", "convective_terms", "solve_adi", "project_velocity",
              "solve_poisson_fft", "advance_scalar", "convective_flux", "measure", "_diagnostics",
              "ns_diagnostics", "scalar_diagnostics", "zero_mean", "_zero_mean")


def compilar_perfil():
    """Compila o núcleo, o fftpack e os drivers com as flags Release e -pg."""
    mod = BUILD / "mod"
    mod.mkdir(parents=True, exist_ok=True)
    objetos = []

    def compilar(fonte, flags):
        objeto = BUILD / (fonte.stem + ".o")
        subprocess.run(["gfortran", *flags, "-pg", f"-J{mod}", "-c", str(fonte), "-o", str(objeto)],
                       check=True, cwd=BUILD)
        objetos.append(objeto)

    for nome in FFTPACK:
        compilar(FONTES / "third_party" / "fftpack" / f"{nome}.f90", (*FLAGS_RELEASE, "-std=f2018", "-w"))
    for nome in NUCLEO:
        compilar(FONTES / f"{nome}.f90", FLAGS_RELEASE)
    for programa in ("run_case", "run_component"):
        principal = BUILD / f"{programa}_main.o"
        subprocess.run(["gfortran", *FLAGS_RELEASE, "-pg", f"-J{mod}", "-c",
                        str(FONTES / "app" / f"{programa}.f90"), "-o", str(principal)], check=True, cwd=BUILD)
        # Sem ASLR: com endereço base dinâmico, o gmon.out do MinGW-w64 não
        # registra amostras (o histograma fica vazio). Só a ligação muda.
        subprocess.run(["gfortran", "-pg", str(principal), *map(str, objetos),
                        "-Wl,--disable-dynamicbase", "-Wl,--disable-high-entropy-va", "-o",
                        str(BUILD / f"{programa}.exe")], check=True, cwd=BUILD)


def _categoria_fortran(nome):
    for padrao, categoria in CATEGORIAS_FORTRAN:
        if re.search(padrao, nome):
            return categoria
    return "Outros"


IMPORTACAO = ("importlib", "<frozen", "io.open_code", "nt.stat", "_imp.", "builtins.compile",
              "marshal.loads", "_io.", "builtins.exec", "builtins.__build_class__")


def _categoria_python(arquivo, funcao):
    """Categoria do tempo exclusivo de uma função do cProfile (arquivo = caminho completo)."""
    nome = Path(arquivo).name
    if "pocketfft" in arquivo or "pocketfft" in funcao:
        return "Poisson FFT"
    if nome in CATEGORIAS_PYTHON and "numpy" not in arquivo.lower():
        return CATEGORIAS_PYTHON[nome]
    if "numpy" in arquivo.lower() or "numpy" in funcao:
        return "NumPy: funções auxiliares, reduções e cópias"
    if any(chave in arquivo or chave in funcao for chave in IMPORTACAO):
        return "Importação e inicialização do interpretador"
    return "Outros"


def _nome_curto(simbolo):
    """__modulo_mod_MOD_rotina -> rotina."""
    return simbolo.split("_MOD_")[-1]


def gprof_fortran(config, pasta):
    comandos = preparar(config, pasta)
    executavel = Path(comandos["fortran"](pasta / "saida.bin")[0]).name
    argumentos = [str(BUILD / executavel), *comandos["fortran"](pasta / "saida.bin")[1:]]
    medidas, texto = medicao.executar(argumentos, pr.ambiente("fortran"), pasta)
    plano = subprocess.run(["gprof", "-b", "-p", str(BUILD / executavel), str(pasta / "gmon.out")],
                           capture_output=True, text=True, check=True).stdout
    grafo = subprocess.run(["gprof", "-b", "-q", str(BUILD / executavel), str(pasta / "gmon.out")],
                           capture_output=True, text=True, check=True).stdout
    identificador = pr.identificador(config)
    (SAIDA / f"gprof_{identificador}.txt").write_text(plano + "\n" + grafo, encoding="utf-8")
    exclusivo = {}
    for linha in plano.splitlines():
        partes = linha.split()
        # % time, cumulative s, self s, [calls, self ms/call, total ms/call], nome
        if len(partes) >= 4 and re.fullmatch(r"\d+\.\d+", partes[0]) and re.fullmatch(r"\d+\.\d+", partes[2]):
            exclusivo[partes[-1]] = float(partes[2])
    inclusivo = {}
    for linha in grafo.splitlines():
        m = re.match(r"\[\d+\]\s+[\d.]+\s+([\d.]+)\s+([\d.]+)\s+(?:[\d+]+\s+)?(\S+)", linha)
        if m:
            inclusivo[_nome_curto(m.group(3))] = float(m.group(1)) + float(m.group(2))
    return dict(tempo_parede_s=medidas["tempo_total_s"], tempo_solver_s=medicao.valor(texto, "tempo_solver_s"),
                exclusivo=exclusivo, inclusivo=inclusivo)


def cprofile_python(config, pasta):
    comandos = preparar(config, pasta)
    argumentos = comandos["python"](pasta / "saida.bin")
    arquivo = pasta / "perfil.prof"
    indice = argumentos.index("-m")
    argumentos = [*argumentos[:indice], "-m", "cProfile", "-o", str(arquivo), *argumentos[indice:]]
    medidas, texto = medicao.executar(argumentos, pr.ambiente("python"), pr.ROOT)
    estat = pstats.Stats(str(arquivo))
    exclusivo, inclusivo = defaultdict(float), defaultdict(float)
    for (arquivo_fonte, _, funcao), (_, _, tottime, cumtime, _) in estat.stats.items():
        nome = Path(arquivo_fonte).name
        exclusivo[(arquivo_fonte, funcao)] += tottime
        if funcao in INCLUSIVAS and nome != "~":
            inclusivo[funcao] = max(inclusivo[funcao], cumtime)
    return dict(tempo_parede_s=medidas["tempo_total_s"], tempo_solver_s=medicao.valor(texto, "tempo_solver_s"),
                exclusivo=exclusivo, inclusivo=dict(inclusivo))


def falhas_de_pagina(repeticoes=3):
    """Falhas de página e CPU de núcleo por passo, com os executáveis Release e o Python medido.

    Para cada configuração de passos fixos, executa a mesma configuração com
    PASSOS_FIXOS e com um passo (mesmos processos, sem perfilador; com zero
    passos o Python não tem histórico AB2 para gravar); a diferença das
    medianas, dividida por PASSOS_FIXOS - 1, isola o custo do laço temporal do
    custo de inicialização e da condição inicial.
    """
    linhas = []
    with tempfile.TemporaryDirectory(prefix="falhas_") as pasta:
        for config in pr.configuracoes(("passos_fixos",)):
            medianas = {}
            for passos in (1, config["n_passos"]):
                c = dict(config, n_passos=passos, passos_armazenados=[passos])
                comandos = preparar(c, Path(pasta) / f"{pr.identificador(c)}_{passos}")
                for ling in pr.LINGUAGENS:
                    amostras = [medicao.executar(comandos[ling](Path(pasta) / "saida.bin"),
                                                 pr.ambiente(ling), pr.ROOT)[0] for _ in range(repeticoes)]
                    medianas[(ling, passos)] = {k: float(np.median([a[k] for a in amostras]))
                                                for k in ("falhas_de_pagina", "cpu_nucleo_s", "cpu_usuario_s")}
            for ling in pr.LINGUAGENS:
                cheio, vazio = medianas[(ling, config["n_passos"])], medianas[(ling, 1)]
                k = config["n_passos"] - 1
                linhas.append(dict(configuracao=pr.identificador(config), caso=config["caso"], n=config["n"],
                                   linguagem=ling, passos=config["n_passos"],
                                   falhas_por_passo=(cheio["falhas_de_pagina"] - vazio["falhas_de_pagina"]) / k,
                                   cpu_nucleo_por_passo_ms=1e3 * (cheio["cpu_nucleo_s"] - vazio["cpu_nucleo_s"]) / k,
                                   cpu_usuario_por_passo_ms=1e3 * (cheio["cpu_usuario_s"] - vazio["cpu_usuario_s"]) / k,
                                   falhas_processo_completo=cheio["falhas_de_pagina"]))
            print(f"{pr.identificador(config)}: falhas de página medidas", flush=True)
    return linhas


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    _gravar(SAIDA / "falhas_de_pagina.csv", falhas_de_pagina())
    compilar_perfil()
    linhas_py, linhas_f, gargalos = [], [], []
    with tempfile.TemporaryDirectory(prefix="perfil_") as pasta:
        for caso, n in CONFIGURACOES:
            config = pr.configuracao(caso, n, "passos_fixos")
            identificador = pr.identificador(config)
            py = cprofile_python(config, Path(pasta) / f"{identificador}_py")
            fo = gprof_fortran(config, Path(pasta) / f"{identificador}_f")
            categorias = {"python": defaultdict(float), "fortran": defaultdict(float)}
            for (arquivo, funcao), t in py["exclusivo"].items():
                categoria = _categoria_python(arquivo, funcao)
                categorias["python"][categoria] += t
                if t > 0:
                    linhas_py.append(dict(configuracao=identificador, arquivo=Path(arquivo).name,
                                          categoria=categoria, funcao=funcao,
                                          tempo_exclusivo_s=t))
            amostrado = sum(fo["exclusivo"].values())
            for simbolo, t in fo["exclusivo"].items():
                categorias["fortran"][_categoria_fortran(simbolo)] += t
                linhas_f.append(dict(configuracao=identificador, simbolo=simbolo, tempo_exclusivo_s=t))
            categorias["fortran"]["Fora do executável (DLLs: alocação, cópia, E/S)"] = max(
                fo["tempo_parede_s"] - amostrado, 0.0)
            for ling, dados in (("python", py), ("fortran", fo)):
                total = sum(categorias[ling].values())
                for categoria, t in sorted(categorias[ling].items(), key=lambda kv: -kv[1]):
                    gargalos.append(dict(configuracao=identificador, linguagem=ling, tipo="exclusivo",
                                         item=categoria, tempo_s=t, fracao=t / total,
                                         tempo_parede_perfilado_s=dados["tempo_parede_s"],
                                         tempo_solver_perfilado_s=dados["tempo_solver_s"]))
                for rotina, t in sorted(dados["inclusivo"].items()):
                    if rotina.lstrip("_") in {r.lstrip("_") for r in INCLUSIVAS}:
                        gargalos.append(dict(configuracao=identificador, linguagem=ling, tipo="inclusivo",
                                             item=rotina, tempo_s=t, fracao=t / dados["tempo_solver_s"],
                                             tempo_parede_perfilado_s=dados["tempo_parede_s"],
                                             tempo_solver_perfilado_s=dados["tempo_solver_s"]))
            print(f"{identificador}: perfis Python e Fortran concluídos", flush=True)
    for nome, linhas in (("perfil_python.csv", linhas_py), ("perfil_fortran.csv", linhas_f),
                         ("gargalos.csv", gargalos)):
        _gravar(SAIDA / nome, linhas)


def _gravar(caminho, linhas):
    colunas = list(dict.fromkeys(c for linha in linhas for c in linha))
    with caminho.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        escritor.writerows(linhas)


if __name__ == "__main__":
    main()
