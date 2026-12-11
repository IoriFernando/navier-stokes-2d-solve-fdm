"""Protocolo dos benchmarks de desempenho (microetapa 13.2).

Fixa, antes das medições, as configurações, os cenários, as repetições e o
ambiente de execução. Não há cálculo numérico aqui: só parâmetros.

As configurações numéricas são as da etapa 11, lidas dos registros gravados
em `experiments/refinamento/resultados/execucoes/` (passo, número de passos,
passos armazenados, Re, Pe e domínio). Assim, Python e Fortran recebem a mesma
malha, condição inicial, passo e diagnósticos, e a saída Fortran do cenário de
tempo físico pode ser comparada bit a bit com a da etapa 11.

Cenários:
- "tempo_fisico": a integração completa da etapa 11 (Taylor–Green até t = 1;
  KH e dipolo até o último instante armazenado), com o mesmo dt;
- "passos_fixos": os mesmos dt, com PASSOS_FIXOS passos em todas as malhas e um
  único instante armazenado, o final. Mede o custo por passo sem depender do
  número de passos exigido pelo tempo físico.
"""

import json
import os
import platform
import subprocess
import sys
from pathlib import Path

from experiments.fortran.comum import ponte
from experiments.refinamento.comum import execucoes as execucoes_etapa11

ROOT = ponte.ROOT
PASTA = Path(__file__).parents[1]
RESULTADOS = PASTA / "resultados"
# No Windows, o python.exe de um venv é um lançador que inicia o interpretador
# base como processo filho; medir o lançador mediria só ele. O interpretador
# base é chamado diretamente, com __PYVENV_LAUNCHER__ apontando para o venv
# (o que o próprio lançador faz), para usar os mesmos pacotes.
PYTHON = Path(getattr(sys, "_base_executable", sys.executable))
PERFIL = "release"

CENARIOS = ("passos_fixos", "tempo_fisico")
PASSOS_FIXOS = 100
AQUECIMENTOS = 3
REPETICOES = 10
LINGUAGENS = ("python", "fortran")

# Malhas pedidas para a etapa 13. O KH fica em 16-64: o Python recusa a
# condição inicial a partir de 128^2 pelo critério de divergência da etapa 9.
MALHAS = {"taylor_green": (16, 32, 64, 128, 256), "caso1": (16, 32, 64),
          "caso3_01": (32, 64, 128, 256)}
ARGUMENTOS_ETAPA11 = {"caso1": 120, "caso3_01": 1607}
TG_PASSOS_ETAPA11 = {16: 160, 32: 160, 64: 160, 128: 160, 256: 320}

# Execução serial e determinística nas duas linguagens. O solver Python não
# usa BLAS/LAPACK (só operações elementares e numpy.fft/pocketfft); as
# variáveis fixam explicitamente uma thread para eventuais bibliotecas.
AMBIENTE = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
            "PYTHONHASHSEED": "0"}


def ambiente(linguagem):
    """Variáveis de ambiente do processo medido."""
    if linguagem == "python" and Path(sys.executable) != PYTHON:
        return dict(AMBIENTE, __PYVENV_LAUNCHER__=sys.executable)
    return dict(AMBIENTE)


def registro_etapa11(caso, n):
    """Registro JSON da execução Fortran Release da etapa 11 para a configuração."""
    if caso == "taylor_green":
        nome = f"tg_fortran-release_n{n:03d}_p{TG_PASSOS_ETAPA11[n]:05d}"
    else:
        nome = f"cf_{caso}_fortran-release_n{n:03d}_a{ARGUMENTOS_ETAPA11[caso]:05d}"
    caminho = execucoes_etapa11.PASTA / f"{nome}.json"
    return nome, json.loads(caminho.read_text(encoding="utf-8"))


def configuracao(caso, n, cenario):
    """Parâmetros de uma configuração: idênticos para as duas linguagens."""
    nome, registro = registro_etapa11(caso, n)
    p = registro["parametros"]
    if caso == "taylor_green":
        passos = p["passos"] if cenario == "tempo_fisico" else PASSOS_FIXOS
        return dict(caso=caso, cenario=cenario, n=n, lx=p["lx"], ly=p["ly"], re=p["re"],
                    dt=p["dt"], n_passos=passos, passos_armazenados=[passos],
                    referencia_etapa11=nome if cenario == "tempo_fisico" else None)
    if cenario == "tempo_fisico":
        passos, armazenados = p["n_passos"], p["passos_armazenados"]
    else:
        passos, armazenados = PASSOS_FIXOS, [PASSOS_FIXOS]
    return dict(caso=caso, cenario=cenario, n=n, lx=p["lx"], ly=p["ly"], re=p["re"], pe=p["pe"],
                psi0=p["psi0"], dt=p["dt"], n_passos=passos, passos_armazenados=armazenados,
                referencia_etapa11=nome if cenario == "tempo_fisico" else None)


def identificador(config):
    return f"{config['cenario']}_{config['caso']}_n{config['n']:03d}"


def configuracoes(cenarios=CENARIOS):
    """Todas as configurações, na ordem de execução."""
    return [configuracao(caso, n, cenario) for cenario in cenarios
            for caso, malhas in MALHAS.items() for n in malhas]


def ambiente_computacional():
    """Hardware, sistema, compiladores, bibliotecas, threads, flags e versão do código."""
    def comando(*argumentos):
        try:
            return subprocess.run(argumentos, capture_output=True, text=True, cwd=ROOT,
                                  timeout=60).stdout.strip()
        except OSError as erro:
            return f"indisponível ({erro})"

    def cim(classe, campos):
        script = f"Get-CimInstance {classe} | Select-Object {','.join(campos)} | ConvertTo-Json"
        texto = comando("powershell", "-NoProfile", "-Command", script)
        try:
            return json.loads(texto)
        except json.JSONDecodeError:
            return texto

    import numpy
    flags = sorted({linha.strip() for linha in
                    (ROOT / "build" / PERFIL / "build.ninja").read_text(encoding="utf-8").splitlines()
                    if linha.strip().startswith("FLAGS = ")})
    return dict(
        processador=cim("Win32_Processor", ["Name", "NumberOfCores", "NumberOfLogicalProcessors",
                                            "MaxClockSpeed", "L2CacheSize", "L3CacheSize"]),
        memoria_fisica_bytes=cim("Win32_ComputerSystem", ["TotalPhysicalMemory"]),
        sistema=cim("Win32_OperatingSystem", ["Caption", "Version", "BuildNumber"]),
        plano_energia=comando("powercfg", "/getactivescheme"),
        python=sys.version, executavel_python=str(PYTHON), venv=sys.prefix, numpy=numpy.__version__,
        numpy_fft="numpy.fft (pocketfft, embutido no NumPy)",
        gfortran=comando("gfortran", "--version").splitlines()[0],
        cmake=comando("cmake", "--version").splitlines()[0], ninja=comando("ninja", "--version"),
        fft_fortran="fftpack (fortran-lang, commit 0fffe7c), src/fortran/third_party/fftpack",
        perfil_fortran=PERFIL, flags_fortran=flags,
        dlls_fortran="libgfortran-5.dll (dinâmica) e UCRT do Windows",
        threads=AMBIENTE, plataforma=platform.platform(),
        commit=comando("git", "rev-parse", "--short", "HEAD"),
        src_alterados=comando("git", "status", "--porcelain", "--", "src").splitlines(),
        variaveis_definidas={k: os.environ.get(k) for k in AMBIENTE})
