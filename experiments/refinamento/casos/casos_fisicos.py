"""Execuções dos casos físicos selecionados para o refinamento (microetapa 11.5).

Python: `psc.simulate_case` da etapa 9, que integra Navier–Stokes e o escalar
passivo e interrompe a execução se a divergência ou a deriva de massa de chi
atingirem 1e-10. Fortran: `run_case` pela função `executar_fortran` da 10.14,
com as condições iniciais construídas em Fortran. As duas linguagens recebem o
mesmo domínio, malha, Re, Pe, dt, número de passos e passos armazenados.

O passo de cada caso é decidido uma vez, na malha mais fina admitida, pela
política CFL da etapa 9 (`psc.run_case`): começa no argumento de 64^2 escalado
pela razão de refinamento, nunca abaixo do mínimo do CFL inicial, e é aumentado
pela mesma regra se o CFL máximo da trajetória exceder o alvo. As execuções
Fortran Release dessa decisão ficam gravadas, e o passo aprovado é usado em
todas as malhas e nas duas linguagens.

Quando a malha é 64^2 e o argumento é o da etapa 9, a execução já existe: os
resultados Python da etapa 9 e os Fortran Release da 10.14 são lidos, sem
nova simulação e sem cópia.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.refinamento.casos.casos_fisicos
"""

import csv
import time
from math import ceil

import numpy as np

from experiments.fortran.validacao import valida_casos_fisicos as vcf
from experiments.refinamento.comum import execucoes, protocolo
from experiments.solver.comum import kelvin_helmholtz_common as kh
from experiments.solver.comum import passive_scalar_common as psc
from src.python.grid import create_grid
from src.python.initial_conditions import kelvin_helmholtz, project_initial_velocity

LINGUAGENS = ("fortran", "python")
NUCLEOS = ("x_dipole", "y_dipole", "x_dipole_wrapped", "y_dipole_wrapped", "omega_max", "omega_min")


def _velocidade_inicial(label, n):
    """Malha, u, v e Re iniciais, usados só para a agenda temporal.

    No KH, repete a construção de `kh.prepare_case` sem a verificação da
    divergência inicial: a velocidade máxima, que define o CFL, não depende do
    resíduo de arredondamento. A verificação continua sendo aplicada na
    execução de cada linguagem (`psc.simulate_case` e `run_case`).
    """
    if psc.CASES[label][1] in (1, 2):
        config = (psc.case1 if psc.CASES[label][1] == 1 else psc.case2).CONFIG
        grid = create_grid(config.lx, config.ly, n, n)
        u_star, v_star = kelvin_helmholtz(grid, config.u0, config.pj, config.rj, config.ax, config.lambda_x)
        u, v = project_initial_velocity(u_star, v_star, grid,
                                        kh.prepare_poisson_fft(n, n, grid["dx"], grid["dy"]))
        return grid, u, v, config.re
    grid, u, v, _, _, re, _, _ = psc.prepare_case(label, n, n)
    return grid, u, v, re


def agenda(label, n, argumento):
    """Malha, Re, dt, número de passos e passos armazenados de uma malha n x n."""
    grid, u, v, re = _velocidade_inicial(label, n)
    dt, n_passos, alvos, _ = psc.time_schedule(label, u, v, grid, argumento)
    return grid, re, dt, n_passos, sorted(alvos)


def argumento_minimo(label, n):
    """Menor argumento de `time_schedule` permitido pelo CFL inicial."""
    grid, u, v, _ = _velocidade_inicial(label, n)
    dt, n_passos, _, por_intervalo = psc.time_schedule(label, u, v, grid)
    return n_passos if por_intervalo is None else por_intervalo


def parametros(label, linguagem, n, argumento):
    grid, re, dt, n_passos, passos = agenda(label, n, argumento)
    return dict(caso=label, linguagem=linguagem,
                perfil=protocolo.PERFIL if linguagem == "fortran" else None,
                lx=grid["lx"], ly=grid["ly"], nx=n, ny=n, re=re, pe=psc.PE, dt=dt,
                n_passos=n_passos, argumento_time_schedule=argumento, passos_armazenados=passos,
                psi0=psc.CASES[label][2])


def identificador(label, linguagem, n, argumento):
    rotulo = f"fortran-{protocolo.PERFIL}" if linguagem == "fortran" else "python"
    return protocolo.identificador("cf", label, rotulo, f"n{n:03d}", f"a{argumento:05d}")


def _resumo(registros, cfl_alvo):
    k = {c: i for i, c in enumerate(vcf.REGISTROS)}
    return dict(
        tempo_final=float(registros[-1, k["time"]]),
        cfl_max=float(np.max(registros[:, k["cfl"]])), cfl_alvo=cfl_alvo,
        cfl_dentro_do_alvo=bool(np.max(registros[:, k["cfl"]]) <= cfl_alvo * (1 + 1e-12)),
        div_max=float(np.max(registros[:, k["div_max"]])),
        deriva_u_mean=float(np.max(np.abs(registros[:, k["u_mean"]] - registros[0, k["u_mean"]]))),
        deriva_v_mean=float(np.max(np.abs(registros[:, k["v_mean"]] - registros[0, k["v_mean"]]))),
        deriva_massa_chi=float(np.max(np.abs(registros[:, k["chi_mass_drift"]]))),
        finitos=bool(np.isfinite(registros).all()))


def _executar(label, linguagem, n, argumento):
    p = parametros(label, linguagem, n, argumento)
    grid, re, _, _, passos = agenda(label, n, argumento)
    config = dict(dt=p["dt"], n_steps=p["n_passos"])
    arrays = {}
    inicio = time.perf_counter()
    if linguagem == "fortran":
        registros, campos = vcf.executar_fortran(label, protocolo.PERFIL, grid, re, config, passos)
        duracao = time.perf_counter() - inicio
        inclui = ("escrita do namelist, processo run_case (condição inicial, integração, "
                  "diagnósticos por passo e escrita dos binários) e leitura no Python")
    else:
        resultado = psc.simulate_case(label, argumento, n, n)
        duracao = time.perf_counter() - inicio
        inclui = ("condição inicial, integração, diagnósticos e posição dos núcleos por passo "
                  "e cópia de até 80 quadros, no processo Python")
        if resultado["dt"] != p["dt"] or resultado["n_steps"] != p["n_passos"]:
            raise AssertionError(f"{label} {n}: dt ou passos do Python diferem do protocolo.")
        linhas = resultado["records"]
        registros = np.array([[linha[c] for c in vcf.REGISTROS] for linha in linhas], dtype=np.float64)
        snaps = list(resultado["snapshots"].values())
        if [s["step"] for s in snaps] != passos:
            raise AssertionError(f"{label} {n}: passos armazenados diferentes do protocolo.")
        campos = {nome: np.stack([s[nome] for s in snaps]) for nome in vcf.CAMPOS}
        if "x_dipole" in linhas[0]:
            arrays["nucleos"] = np.array([[linha[c] for c in NUCLEOS] for linha in linhas],
                                         dtype=np.float64)
    k = {c: i for i, c in enumerate(vcf.REGISTROS)}
    arrays.update(registros=registros, passos=np.array(passos),
                  tempos=registros[passos, k["time"]], **campos)
    registro = dict(versao=protocolo.versao_codigo(), status="concluido", tempo_parede_s=duracao,
                    tempo_inclui=inclui, memoria="não medida",
                    resumo=_resumo(registros, protocolo.CASOS_FISICOS[label]["cfl_alvo"]))
    return registro, arrays


def _reaproveitada(label, linguagem):
    """Execução de 64^2 da etapa 9 (Python) ou da 10.14 (Fortran Release), como (registro, arrays)."""
    config, campos_p, linhas = vcf.referencia(label)
    _, _, _, passos = vcf.agenda(label, config)
    pasta_caso, _, _, sufixo = psc.CASES[label]
    if linguagem == "python":
        origem = [psc.ROOT / pasta_caso / f"{nome}{sufixo}.{ext}"
                  for nome, ext in (("campos", "npz"), ("diagnosticos", "csv"))]
        campos = {nome: campos_p[nome] for nome in vcf.CAMPOS}
    else:
        base = vcf.SAIDA / "fortran"
        origem = [base / f"campos_{label}.npz", base / f"diagnosticos_{label}.csv"]
        with np.load(origem[0]) as dados:
            campos = {nome: dados[nome] for nome in vcf.CAMPOS}
            if list(dados["steps"]) != passos:
                raise AssertionError(f"{label}: passos da 10.14 diferentes da agenda.")
        with origem[1].open(encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))
    registros = np.array([[float(linha[c]) for c in vcf.REGISTROS] for linha in linhas])
    arrays = dict(registros=registros, passos=np.array(passos), tempos=registros[passos, 1], **campos)
    if linguagem == "python" and "x_dipole" in linhas[0]:
        arrays["nucleos"] = np.array([[float(linha[c]) for c in NUCLEOS] for linha in linhas])
    registro = dict(status="reaproveitado",
                    origem=[str(c.relative_to(protocolo.ponte.ROOT)).replace("\\", "/") for c in origem],
                    tempo_parede_s=None, tempo_inclui="não medido nesta etapa", memoria="não medida",
                    resumo=_resumo(registros, protocolo.CASOS_FISICOS[label]["cfl_alvo"]))
    return registro, arrays


def obter(label, linguagem, n, argumento, pasta=execucoes.PASTA):
    if n == 64 and argumento == protocolo.CASOS_FISICOS[label]["argumento_64"]:
        registro, arrays = _reaproveitada(label, linguagem)
        registro = dict(registro, identificador=identificador(label, linguagem, n, argumento),
                        parametros=parametros(label, linguagem, n, argumento))
        return registro, arrays, True
    return execucoes.obter(identificador(label, linguagem, n, argumento),
                           parametros(label, linguagem, n, argumento),
                           lambda: _executar(label, linguagem, n, argumento), pasta)


def definir_argumento(label, pasta=execucoes.PASTA):
    """Argumento de `time_schedule` aprovado na malha mais fina do caso pela política CFL,
    com as tentativas."""
    alvo = protocolo.CASOS_FISICOS[label]["cfl_alvo"]
    n = max(protocolo.CASOS_FISICOS[label]["malhas"])
    argumento = protocolo.argumento_inicial(label, argumento_minimo(label, n))
    tentativas = []
    for _ in range(protocolo.TENTATIVAS_CFL):
        registro, _, _ = obter(label, "fortran", n, argumento, pasta)
        cfl_max = registro["resumo"]["cfl_max"]
        tentativas.append(dict(argumento=argumento, cfl_max=cfl_max))
        if registro["resumo"]["cfl_dentro_do_alvo"]:
            return argumento, tentativas
        # Mesma regra de `psc.run_case`.
        argumento = ceil(argumento * cfl_max / alvo) + 1
    raise AssertionError(f"{label}: CFL não satisfeito em {protocolo.TENTATIVAS_CFL} tentativas.")


def executar_todas(labels=tuple(protocolo.CASOS_FISICOS), pasta=execucoes.PASTA):
    """Execuções por (label, linguagem, n) e a decisão do passo de cada caso."""
    resultado, decisoes = {}, {}
    for label in labels:
        malhas = protocolo.CASOS_FISICOS[label]["malhas"]
        argumento, tentativas = definir_argumento(label, pasta)
        decisoes[label] = dict(argumento=argumento, tentativas=tentativas, malhas=malhas)
        print(f"{label}: argumento {argumento} aprovado em {max(malhas)}^2; tentativas {tentativas}",
              flush=True)
        for n in malhas:
            for linguagem in LINGUAGENS:
                if linguagem == "python" and n not in protocolo.CASOS_FISICOS[label]["malhas_python"]:
                    print(f"{label} python  N={n:3d}: não executada (condição inicial recusada "
                          "pelo critério da etapa 9)", flush=True)
                    continue
                registro, arrays, reaproveitada = obter(label, linguagem, n, argumento, pasta)
                resultado[(label, linguagem, n)] = (registro, arrays)
                estado = "reaproveitada" if reaproveitada else f"{registro['tempo_parede_s']:.1f} s"
                print(f"{label} {linguagem:7s} N={n:3d}: {estado}", flush=True)
        # Verificação temporal: mesma malha mais fina com dt/2 (Fortran Release).
        n = max(malhas)
        registro, arrays, _ = obter(label, "fortran", n, 2 * argumento, pasta)
        resultado[(label, "fortran_dt2", n)] = (registro, arrays)
        print(f"{label} verificação dt/2 N={n:3d}: concluída", flush=True)
    return resultado, decisoes


if __name__ == "__main__":
    executar_todas()
