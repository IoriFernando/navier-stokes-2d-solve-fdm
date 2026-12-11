"""Execução sequencial e retomável dos benchmarks (microetapas 13.3-13.5).

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.desempenho.benchmarks.executa_benchmarks [cenário ...]

Para cada configuração do protocolo: AQUECIMENTOS execuções de aquecimento e
REPETICOES medições por linguagem, alternando a linguagem que abre cada par
(Python-Fortran, Fortran-Python, ...). Cada execução é um processo novo,
medido externamente (`medicao.executar`): tempo total, CPU e pico de memória.
O tempo do solver vem do próprio processo ("tempo_solver_s").

Cada execução é acrescentada a `medicoes_brutas.csv` assim que termina, e nada
é apagado. Na retomada, uma configuração com medições incompletas recebe novos
aquecimentos (registrados como tais) e só as medições que faltam. As saídas do
último aquecimento de cada configuração (mesmos executáveis e parâmetros das
medições) são comparadas entre si e, no cenário de tempo físico, bit a bit com as saídas gravadas na
etapa 11 (`equivalencia.csv`).
"""

import csv
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import numpy as np

from experiments.desempenho.comum import medicao, protocolo as pr
from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_casos_fisicos as vcf
from experiments.refinamento.comum import execucoes as execucoes_etapa11
from experiments.solver.validacao import valida_taylor_green as tg
from src.python.grid import create_grid

BRUTAS = pr.RESULTADOS / "medicoes_brutas.csv"
EQUIVALENCIA = pr.RESULTADOS / "equivalencia.csv"
AMBIENTE = pr.RESULTADOS / "ambiente.json"
COLUNAS = ("sessao", "configuracao", "cenario", "caso", "n", "celulas", "passos", "linguagem",
           "tipo", "repeticao", "posicao_no_par", "tempo_total_s", "tempo_solver_s", "cpu_total_s",
           "cpu_usuario_s", "cpu_nucleo_s", "pico_memoria_residente_bytes",
           "pico_memoria_privada_bytes", "data_hora")
COLUNAS_EQUIVALENCIA = ("configuracao", "campo", "dif_abs_max_python_fortran",
                        "dif_rel_max_python_fortran", "bits_iguais_python_fortran",
                        "referencia_etapa11", "fortran_bits_iguais_etapa11",
                        "python_bits_iguais_etapa11", "registros_iguais_etapa11")
N_DIAGNOSTICOS_TG = 13  # NS_N_DIAGNOSTICOS de navier_stokes.f90
CONFIG_BASE = dict(caso="base", cenario="base", n=0, n_passos=0)


def _anexar(caminho, colunas, linhas):
    novo = not caminho.exists()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        if novo:
            escritor.writeheader()
        escritor.writerows(linhas)


def _ler(caminho):
    if not caminho.exists():
        return []
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


# --- Preparação dos arquivos de entrada de cada linguagem -------------------

def _namelist_fortran(config):
    n = config["n"]
    if config["caso"] == "base":
        # n_snapshots = 0 é recusado logo após a leitura do namelist (stat 1):
        # mede só o carregamento do executável.
        return "run_case", "caso_fisico", dict(caso=1, nx=3, ny=3, n_steps=0, n_snapshots=0)
    if config["caso"] == "taylor_green":
        return "run_component", "componente", dict(
            nome="solve_navier_stokes", lx=config["lx"], ly=config["ly"], nx=n, ny=n,
            dt=config["dt"], re=config["re"], n_steps=config["n_passos"])
    grid = create_grid(config["lx"], config["ly"], n, n)
    nml = vcf.parametros(config["caso"], grid, config["re"],
                         dict(dt=config["dt"], n_steps=config["n_passos"]),
                         config["passos_armazenados"])
    if nml["pe"] != config["pe"] or nml["psi0"] != (config["psi0"] or 0.0):
        raise AssertionError(f"{config['caso']}: Pe ou psi0 diferente do protocolo.")
    return "run_case", "caso_fisico", nml


def preparar(config, pasta):
    """Grava config.json (Python), o namelist (Fortran) e a entrada; devolve os comandos."""
    pasta.mkdir(parents=True, exist_ok=True)
    entrada = pasta / "entrada.bin"
    entrada.write_bytes(b"")
    if config["caso"] == "taylor_green":
        grid = create_grid(config["lx"], config["ly"], config["n"], config["n"])
        iniciais = tg.solucao_analitica(grid, 0, config["re"])
        with entrada.open("wb") as arquivo:
            for nome in tg.TEMPORAIS:
                np.asarray(iniciais[nome], dtype=np.float64).ravel(order="F").tofile(arquivo)
    dados = dict(config, colunas=list(vcf.REGISTROS))
    (pasta / "config.json").write_text(json.dumps(dados), encoding="utf-8")
    programa, grupo, nml = _namelist_fortran(config)
    (pasta / "caso.nml").write_text(ponte.namelist(grupo, nml), encoding="ascii")
    comandos = {
        "python": lambda saida: [str(pr.PYTHON), "-B", "-X", "utf8", "-m",
                                 "experiments.desempenho.execucao.executa_python",
                                 str(pasta / "config.json"), str(entrada), str(saida)],
        "fortran": lambda saida: [str(ponte.executavel(programa, pr.PERFIL)), str(pasta / "caso.nml"),
                                  str(entrada), str(saida)],
    }
    return comandos


# --- Leitura das saídas e verificação de equivalência -----------------------

def ler_saida(config, caminho):
    """Campos e registros de uma saída binária (mesmo leiaute nas duas linguagens)."""
    n, passos = config["n"], config["n_passos"]
    dados = np.fromfile(caminho, dtype=np.float64)
    if config["caso"] == "taylor_green":
        formas = [(n, n)] * 5 + [(N_DIAGNOSTICOS_TG, passos + 1)]
    else:
        formas = [(len(vcf.REGISTROS), passos + 1), (n, n, len(vcf.CAMPOS), len(config["passos_armazenados"]))]
    blocos, inicio = [], 0
    for forma in formas:
        tamanho = int(np.prod(forma))
        blocos.append(dados[inicio:inicio + tamanho].reshape(forma, order="F"))
        inicio += tamanho
    if inicio != dados.size:
        raise RuntimeError(f"{caminho}: {dados.size} valores; esperados {inicio}.")
    if config["caso"] == "taylor_green":
        campos = dict(u=blocos[0][None], v=blocos[1][None], p=blocos[2][None])
        return campos, blocos[5].T
    campos = {nome: np.moveaxis(blocos[1][:, :, k, :], -1, 0) for k, nome in enumerate(vcf.CAMPOS)}
    return campos, blocos[0].T


def _etapa11(config, linguagem):
    """Campos e registros gravados na etapa 11 para a mesma configuração."""
    nome = config["referencia_etapa11"].replace("fortran-release", "python" if linguagem == "python"
                                                else "fortran-release")
    with np.load(execucoes_etapa11.PASTA / f"{nome}.npz") as dados:
        arrays = {chave: dados[chave] for chave in dados.files}
    if config["caso"] == "taylor_green":
        return {c: arrays[c][None] for c in ("u", "v", "p")}, arrays["diagnosticos"]
    return {c: arrays[c] for c in vcf.CAMPOS}, arrays["registros"]


def verificar(config, saidas):
    """Linhas de equivalência: Python x Fortran e, no tempo físico, cada linguagem x etapa 11."""
    lidos = {ling: ler_saida(config, caminho) for ling, caminho in saidas.items()}
    (campos_p, reg_p), (campos_f, reg_f) = lidos["python"], lidos["fortran"]
    ref = {ling: _etapa11(config, ling) for ling in pr.LINGUAGENS} if config["referencia_etapa11"] else {}
    linhas = []
    for nome in campos_p:
        p, f = campos_p[nome], campos_f[nome]
        escala = float(np.max(np.abs(p)))
        dif = float(np.max(np.abs(f - p)))
        linha = dict(configuracao=pr.identificador(config), campo=nome, dif_abs_max_python_fortran=dif,
                     dif_rel_max_python_fortran=dif / escala if escala else dif,
                     bits_iguais_python_fortran=ponte.bits_iguais(f, p),
                     referencia_etapa11=config["referencia_etapa11"] or "não aplicável")
        if ref:
            linha["fortran_bits_iguais_etapa11"] = ponte.bits_iguais(f, ref["fortran"][0][nome])
            linha["python_bits_iguais_etapa11"] = ponte.bits_iguais(p, ref["python"][0][nome])
            linha["registros_iguais_etapa11"] = bool(
                np.array_equal(reg_f, ref["fortran"][1], equal_nan=True)
                and np.array_equal(reg_p, ref["python"][1], equal_nan=True))
        else:
            for chave in ("fortran_bits_iguais_etapa11", "python_bits_iguais_etapa11",
                          "registros_iguais_etapa11"):
                linha[chave] = "não aplicável"
        linhas.append(linha)
    return linhas


# --- Laço de medição ---------------------------------------------------------

def _medir(config, linguagem, comandos, saida, sessao, tipo, repeticao, posicao):
    medidas, texto = medicao.executar(comandos[linguagem](saida), pr.ambiente(linguagem), pr.ROOT)
    tempo_solver = medicao.valor(texto, "tempo_solver_s")
    if config["caso"] != "base" and tempo_solver is None:
        raise RuntimeError(f"{pr.identificador(config)} {linguagem}: tempo do solver ausente ({texto!r}).")
    if linguagem == "fortran" and medicao.valor(texto, "stat") != (1 if config["caso"] == "base" else 0):
        raise RuntimeError(f"{pr.identificador(config)} fortran: stat inesperado ({texto!r}).")
    linha = dict(sessao=sessao, configuracao=pr.identificador(config), cenario=config["cenario"],
                 caso=config["caso"], n=config["n"], celulas=config["n"] ** 2,
                 passos=config["n_passos"], linguagem=linguagem, tipo=tipo, repeticao=repeticao,
                 posicao_no_par=posicao,
                 tempo_solver_s="" if tempo_solver is None else tempo_solver,
                 data_hora=datetime.now().isoformat(timespec="seconds"),
                 **{k: v for k, v in medidas.items() if k in COLUNAS})
    _anexar(BRUTAS, COLUNAS, [linha])
    return linha


def medir_configuracao(config, pasta, sessao):
    identificador = pr.identificador(config)
    feitas = {ling: {int(l["repeticao"]) for l in _ler(BRUTAS)
                     if l["configuracao"] == identificador and l["linguagem"] == ling
                     and l["tipo"] == "medicao"} for ling in pr.LINGUAGENS}
    faltam = [r for r in range(pr.REPETICOES) if any(r not in feitas[l] for l in pr.LINGUAGENS)]
    verificada = any(l["configuracao"] == identificador for l in _ler(EQUIVALENCIA))
    if not faltam and (verificada or config["caso"] == "base"):
        print(f"{identificador}: completa", flush=True)
        return
    comandos = preparar(config, pasta / identificador)
    saidas = {ling: pasta / identificador / f"saida_{ling}.bin" for ling in pr.LINGUAGENS}
    for k in range(pr.AQUECIMENTOS):
        ordem = pr.LINGUAGENS if k % 2 == 0 else pr.LINGUAGENS[::-1]
        for posicao, ling in enumerate(ordem):
            _medir(config, ling, comandos, saidas[ling], sessao, "aquecimento", k, posicao)
    if not verificada and config["caso"] != "base":
        # Saídas do último aquecimento: mesma configuração e mesmo executável das medições.
        _anexar(EQUIVALENCIA, COLUNAS_EQUIVALENCIA, verificar(config, saidas))
    for r in faltam:
        ordem = pr.LINGUAGENS if r % 2 == 0 else pr.LINGUAGENS[::-1]
        for posicao, ling in enumerate(ordem):
            if r not in feitas[ling]:
                linha = _medir(config, ling, comandos, saidas[ling], sessao, "medicao", r, posicao)
                print(f"{identificador} {ling:7s} rep {r}: total {linha['tempo_total_s']:.3f} s, "
                      f"solver {linha['tempo_solver_s'] or '-'} s", flush=True)


def main(cenarios=pr.CENARIOS):
    sessao = datetime.now().strftime("%Y%m%dT%H%M%S")
    ambientes = json.loads(AMBIENTE.read_text(encoding="utf-8")) if AMBIENTE.exists() else {}
    ambientes[sessao] = pr.ambiente_computacional()
    AMBIENTE.parent.mkdir(parents=True, exist_ok=True)
    AMBIENTE.write_text(json.dumps(ambientes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="desempenho_") as pasta:
        pasta = Path(pasta)
        medir_configuracao(dict(CONFIG_BASE, referencia_etapa11=None), pasta, sessao)
        for config in pr.configuracoes(cenarios):
            medir_configuracao(config, pasta, sessao)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]) or pr.CENARIOS)
