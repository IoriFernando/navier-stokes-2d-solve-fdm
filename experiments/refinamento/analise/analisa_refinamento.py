"""Métricas e consolidação do refinamento de malha (microetapas 11.4–11.6).

Lê as execuções gravadas (ou as faz, se faltarem) e calcula:

- Taylor–Green: erros contra a solução analítica nas posições nativas de u, v,
  p e omega; pressão bruta e pressão alinhada no tempo 2 p(dt/2) - p(dt);
  fração temporal da etapa 9; divergência, energia e CFL; reprodução dos erros
  já registrados nas etapas 9 e 10.13; diferença Python × Fortran;
- casos físicos: diferenças contra a malha mais fina restrita e entre malhas
  sucessivas, energia, enstrofia, escalar, conservação, CFL, núcleos do
  dipolo, verificação temporal com dt/2 e diferença Python × Fortran contra o
  limite de trajetória da 10.1.

As razões entre erros de malhas sucessivas são preliminares: a análise das
ordens de convergência pertence à etapa 12.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.refinamento.analise.analisa_refinamento
"""

import csv
import json
from pathlib import Path

import numpy as np

from experiments.fortran.comum import ponte
from experiments.fortran.validacao import valida_casos_fisicos as vcf
from experiments.fortran.validacao import valida_taylor_green as vtg
from experiments.refinamento.casos import casos_fisicos as cf
from experiments.refinamento.casos import taylor_green as ctg
from experiments.refinamento.comum import protocolo
from experiments.refinamento.comum.transferencia import TIPOS, normas, restringir_para
from experiments.solver.comum import passive_scalar_common as psc
from experiments.solver.validacao import valida_taylor_green as tg
from src.python.grid import create_grid

SAIDA = Path(__file__).parents[1] / "resultados"
NA, NM = "não aplicável", "não medido"
EPS = ponte.EPS
TG_CAMPOS = ("u", "v", "omega", "p_bruta", "p_alinhada")
CSV_ETAPA9 = tg.CSV
CSV_10_13 = vtg.SAIDA / f"taylor_green_{protocolo.PERFIL}.csv"


def _malhas(label, linguagem):
    caso = protocolo.CASOS_FISICOS[label]
    return caso["malhas_python"] if linguagem == "python" else caso["malhas"]


def _razoes(valores):
    """log2(e_h / e_h/2) entre malhas sucessivas; None no primeiro elemento."""
    return [None] + [float(np.log2(a / b)) if a and b else None for a, b in zip(valores, valores[1:])]


# --- Taylor–Green -----------------------------------------------------------

def _erros_registrados(caminho):
    """Erros L2 finais das linhas A, A_dt2 e A_dt4 de um CSV de Taylor–Green, por (n, passos)."""
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        return {(int(linha["n"]), int(linha["passos"])):
                {c: float(linha[f"l2_cont_{c}"]) for c in tg.CAMPOS}
                for linha in csv.DictReader(arquivo)
                if linha["caso"].startswith("A") and linha["iteracao"] == linha["passos"]}


def analisar_tg(execucoes):
    erros, fracoes, py_fo, reproducao = [], [], [], []
    registrados = {"python": _erros_registrados(CSV_ETAPA9), "fortran": _erros_registrados(CSV_10_13)}
    for linguagem in ctg.LINGUAGENS:
        for n in protocolo.MALHAS:
            (r1, a1), (_, a2), (_, a4) = (execucoes[(linguagem, n, f)] for f in protocolo.TG_FATORES_DT)
            grid = create_grid(tg.PERIODO, tg.PERIODO, n, n)
            exato = tg.solucao_analitica(grid, protocolo.TG_TEMPO_FINAL, protocolo.TG_RE)
            dx, dy = grid["dx"], grid["dy"]
            p_al, p_al_fino = 2 * a2["p"] - a1["p"], 2 * a4["p"] - a2["p"]
            numerico = dict(u=a1["u"], v=a1["v"], omega=a1["omega"], p_bruta=a1["p"], p_alinhada=p_al)
            linha_fracao = dict(linguagem=linguagem, n=n)
            for campo in TG_CAMPOS:
                base = campo.split("_")[0]
                medida = normas(numerico[campo] - exato[base], exato[base], dx, dy,
                                media_nula=base == "p")
                erros.append(dict(linguagem=linguagem, n=n, h=dx, dt=r1["parametros"]["dt"],
                                  passos=r1["parametros"]["passos"], campo=campo, **medida))
                # Fração temporal da etapa 9: mudança ao reduzir dt à metade / erro espacial.
                if campo == "p_alinhada":
                    mudanca = normas(p_al - p_al_fino, p_al_fino, dx, dy)["l2"]
                elif campo == "p_bruta":
                    mudanca = normas(a1["p"] - a2["p"], a2["p"], dx, dy, media_nula=True)["l2"]
                else:
                    mudanca = normas(a1[base] - a2[base], a2[base], dx, dy)["l2"]
                linha_fracao[campo] = mudanca / medida["l2"]
            resumo = r1["resumo"]
            linha_fracao.update(div_max=resumo["div_max"], div_norm=resumo["div_norm"],
                                cfl_max=resumo["cfl_max"], erro_energia_max=r1["erro_energia_max"],
                                desvio_momento=max(resumo["desvio_mx"], resumo["desvio_my"]),
                                limite_momento=resumo["limite_momento"])
            fracoes.append(linha_fracao)
            for fator in protocolo.TG_FATORES_DT:
                registro = execucoes[(linguagem, n, fator)][0]
                chave = (n, registro["parametros"]["passos"])
                if chave in registrados[linguagem]:
                    antigo = registrados[linguagem][chave]
                    novo = registro["erro_l2_final"]
                    reproducao.append(dict(linguagem=linguagem, n=n, passos=chave[1],
                                           identicos=sum(antigo[c] == novo[c] for c in tg.CAMPOS),
                                           campos=len(tg.CAMPOS),
                                           dif_rel_max=max(abs(novo[c] - antigo[c]) / antigo[c]
                                                           for c in tg.CAMPOS)))
    for n in protocolo.MALHAS:
        for fator in protocolo.TG_FATORES_DT:
            (_, af), (rp, ap) = execucoes[("fortran", n, fator)], execucoes[("python", n, fator)]
            for campo in tg.CAMPOS:
                with np.errstate(over="ignore"):
                    d = ponte.diferenca(af[campo], ap[campo])
                py_fo.append(dict(n=n, passos=rp["parametros"]["passos"], campo=campo, dif_abs=d["abs_max"],
                                  dif_rel=d["rel"], bits_iguais=d["bits_iguais"]))
    for linguagem in ctg.LINGUAGENS:
        for campo in TG_CAMPOS:
            serie = [e for e in erros if e["linguagem"] == linguagem and e["campo"] == campo]
            for e, razao in zip(serie, _razoes([e["l2"] for e in serie])):
                e["razao_log2_preliminar"] = razao
    return dict(erros=erros, fracoes=fracoes, python_fortran=py_fo, reproducao=reproducao)


# --- Casos físicos ------------------------------------------------------------

def _grid(registro):
    p = registro["parametros"]
    return create_grid(p["lx"], p["ly"], p["nx"], p["ny"])


def _nucleos(omega, grid):
    """Centro do dipolo nos instantes armazenados (desenrolado entre instantes)."""
    anterior, saida = None, []
    for campo in omega:
        anterior = psc.case3.core_positions(campo, grid, anterior)
        saida.append({c: anterior[c] for c in ("x_dipole", "y_dipole", "omega_max", "omega_min")})
    return saida


def _diagnosticos(registro, arrays, label):
    k = {c: i for i, c in enumerate(vcf.REGISTROS)}
    final = arrays["registros"][-1]
    saida = dict(registro["resumo"], **{c: float(final[k[c]]) for c in
                                        ("kinetic_energy", "enstrophy", "chi_variance", "chi_minimum",
                                         "chi_maximum", "u_max", "v_max")})
    if psc.CASES[label][1] == 3:
        saida["nucleos"] = _nucleos(arrays["omega"], _grid(registro))
    return saida


def _python_fortran(label, n, rf, af, ap, limites):
    """Diferenças Python × Fortran em campos e diagnósticos, critério da 10.1."""
    n_passos = rf["parametros"]["n_passos"]
    g = limites[label]["G"]
    limite = 64 * n_passos * g * EPS
    campos = []
    for i, passo in enumerate(af["passos"]):
        for campo in vcf.CAMPOS:
            with np.errstate(over="ignore"):
                d = ponte.diferenca(af[campo][i], ap[campo][i])
            lim = 64 * EPS if passo == 0 else limite
            campos.append(dict(caso=label, n=n, passo=int(passo), campo=campo, dif_abs=d["abs_max"],
                               dif_rel=d["rel"], limite=lim, dentro=d["rel"] <= lim,
                               bits_iguais=d["bits_iguais"]))
    k = {c: i for i, c in enumerate(vcf.REGISTROS)}
    rf_, rp_ = af["registros"], ap["registros"]
    exatos = all(np.array_equal(rf_[:, k[c]], rp_[:, k[c]]) for c in vcf.EXATOS)
    diag = {}
    for c in vcf.FISICOS:
        escala = float(np.max(np.abs(rp_[:, k[c]])))
        dif = float(np.max(np.abs(rf_[:, k[c]] - rp_[:, k[c]])))
        diag[c] = dif / escala if escala else dif
    resumo = dict(caso=label, n=n, n_passos=n_passos, G_calibrado_64=g, limite=limite,
                  limite_extrapolado=n != 64,
                  dif_rel_max=max(c["dif_rel"] for c in campos if c["passo"] > 0),
                  condicao_inicial_rel_max=max(c["dif_rel"] for c in campos if c["passo"] == 0),
                  campos_dentro=sum(c["dentro"] for c in campos), campos_total=len(campos),
                  step_time_dt_identicos=exatos, diagnosticos_rel_max=max(diag.values()),
                  diagnosticos_dentro=all(v <= limite for v in diag.values()))
    resumo["equivalente"] = bool(resumo["campos_dentro"] == resumo["campos_total"]
                                 and exatos and resumo["diagnosticos_dentro"])
    return resumo, campos


def analisar_casos(execucoes, decisoes):
    limites = json.loads(vcf.CALIBRACAO.read_text(encoding="utf-8"))["limites_trajetoria"]
    diferencas, diagnosticos, py_fo, py_fo_campos, temporal, reaproveitamento = [], [], [], [], [], []
    for label, decisao in decisoes.items():
        n_ref = max(decisao["malhas"])
        campos_malhas = protocolo.CAMPOS_ENTRE_MALHAS[label]
        for linguagem in cf.LINGUAGENS:
            malhas = _malhas(label, linguagem)
            dados = {n: execucoes[(label, linguagem, n)] for n in malhas}
            for n in malhas:
                registro, arrays = dados[n]
                diagnosticos.append(dict(caso=label, linguagem=linguagem, n=n,
                                         **_diagnosticos(registro, arrays, label)))
            for n in malhas[:-1]:
                registro, arrays = dados[n]
                grid = _grid(registro)
                for i, passo in enumerate(arrays["passos"]):
                    for campo in campos_malhas:
                        for nome, outra in (("referencia", max(malhas)), ("sucessiva", 2 * n)):
                            ref = restringir_para(dados[outra][1][campo][i], TIPOS[campo], n)
                            medida = normas(arrays[campo][i] - ref, ref, grid["dx"], grid["dy"],
                                            media_nula=campo == "p")
                            diferencas.append(dict(caso=label, linguagem=linguagem, n=n, n_comparada=outra,
                                                   comparacao=nome, dx=grid["dx"], dy=grid["dy"],
                                                   passo=int(passo), tempo=float(arrays["tempos"][i]),
                                                   campo=campo, **medida))
        for n in _malhas(label, "python"):
            (rf, af), (_, ap) = execucoes[(label, "fortran", n)], execucoes[(label, "python", n)]
            resumo, campos = _python_fortran(label, n, rf, af, ap, limites)
            py_fo.append(resumo)
            py_fo_campos.extend(campos)
        # Verificação temporal na malha mais fina: dt contra dt/2 no instante final.
        (rv, av), (rf, af) = execucoes[(label, "fortran_dt2", n_ref)], execucoes[(label, "fortran", n_ref)]
        grid = _grid(rf)
        espacial = {d["campo"]: d["l2"] for d in diferencas
                    if d["caso"] == label and d["linguagem"] == "fortran" and d["comparacao"] == "referencia"
                    and d["n"] == n_ref // 2 and d["passo"] == af["passos"][-1]}
        for campo in campos_malhas:
            medida = normas(af[campo][-1] - av[campo][-1], av[campo][-1], grid["dx"], grid["dy"],
                            media_nula=campo == "p")
            temporal.append(dict(caso=label, n=n_ref, dt=rf["parametros"]["dt"], dt_verificacao=rv["parametros"]["dt"],
                                 campo=campo, **medida, dif_espacial_l2_n_meio=espacial[campo],
                                 fracao=medida["l2"] / espacial[campo]))
        # Execução de 64^2 da etapa 9 (outro dt) contra a de 64^2 com o dt do refinamento.
        if decisao["argumento"] != protocolo.CASOS_FISICOS[label]["argumento_64"] and 64 in _malhas(label, "python"):
            registro9, arrays9 = cf._reaproveitada(label, "python")
            registro, arrays = execucoes[(label, "python", 64)]
            grid = _grid(registro)
            # Escala espacial: 64^2 contra a malha mais fina do Fortran (no KH, o Python não passa de 64^2).
            espacial = {d["campo"]: d["l2"] for d in diferencas
                        if d["caso"] == label and d["linguagem"] == "fortran" and d["comparacao"] == "referencia"
                        and d["n"] == 64 and d["passo"] == arrays["passos"][-1]}
            for campo in campos_malhas:
                medida = normas(arrays9[campo][-1] - arrays[campo][-1], arrays[campo][-1],
                                grid["dx"], grid["dy"], media_nula=campo == "p")
                reaproveitamento.append(dict(caso=label, n=64, origem=registro9["origem"][0],
                                             dt_etapa9=float(arrays9["registros"][0, 2]),
                                             dt_refinamento=registro["parametros"]["dt"], campo=campo,
                                             **medida, dif_espacial_l2_ref=espacial[campo]))
    for label in decisoes:
        for linguagem in cf.LINGUAGENS:
            for campo in protocolo.CAMPOS_ENTRE_MALHAS[label]:
                for comparacao in ("referencia", "sucessiva"):
                    serie = [d for d in diferencas if (d["caso"], d["linguagem"], d["campo"], d["comparacao"])
                             == (label, linguagem, campo, comparacao)]
                    passos = sorted({d["passo"] for d in serie})
                    for passo in passos:
                        sub = sorted((d for d in serie if d["passo"] == passo), key=lambda d: d["n"])
                        for d, razao in zip(sub, _razoes([d["l2"] for d in sub])):
                            d["razao_log2_preliminar"] = razao
    return dict(diferencas=diferencas, diagnosticos=diagnosticos, python_fortran=py_fo,
                python_fortran_campos=py_fo_campos, verificacao_temporal=temporal,
                reaproveitamento_64=reaproveitamento)


def bloqueio_kelvin_helmholtz():
    """Divergência inicial projetada do KH por malha (Python) e resposta do run_case em 128^2."""
    from experiments.solver.comum import kelvin_helmholtz_common as kh
    from src.python.initial_conditions import kelvin_helmholtz, project_initial_velocity
    from src.python.operators import divergence

    config = psc.case1.CONFIG
    medidas = []
    for n in protocolo.MALHAS:
        grid = create_grid(config.lx, config.ly, n, n)
        u_star, v_star = kelvin_helmholtz(grid, config.u0, config.pj, config.rj, config.ax, config.lambda_x)
        u, v = project_initial_velocity(u_star, v_star, grid,
                                        kh.prepare_poisson_fft(n, n, grid["dx"], grid["dy"]))
        div = float(np.max(np.abs(divergence(u, v, grid))))
        escala = float(np.max(np.abs(u)) / grid["dx"] + np.max(np.abs(v)) / grid["dy"])
        medidas.append(dict(n=n, div_inicial=div, div_normalizada=div / escala,
                            div_normalizada_em_eps=div / escala / EPS,
                            admitida=div < config.initial_div_limit))
    grid = create_grid(config.lx, config.ly, 128, 128)
    try:
        vcf.executar_fortran("caso1", protocolo.PERFIL, grid, config.re,
                             dict(dt=0.0025, n_steps=420), [0, 60, 180, 420])
        fortran = "run_case executou 128^2"
    except AssertionError as erro:
        fortran = str(erro)
    return dict(limite=config.initial_div_limit, medidas=medidas, run_case_128=fortran)


# --- Registro por execução ----------------------------------------------------

def _registro_tg(linguagem, n, fator, registro, analise):
    p = registro["parametros"]
    linha = dict(identificador=registro["identificador"],
                 versao=f"{registro['versao']['commit']}" + (" + src alterado" if registro["versao"]["src_alterados"] else ""),
                 linguagem=linguagem, perfil=p["perfil"] or NA, caso="taylor_green",
                 nx=n, ny=n, celulas=n * n, dx=p["lx"] / n, dy=p["ly"] / n, dt=p["dt"], re=p["re"], pe=NA,
                 cfl_max=registro["resumo"]["cfl_max"], tempo_final=p["dt"] * p["passos"], passos=p["passos"])
    if fator == 1:
        for e in analise["erros"]:
            if (e["linguagem"], e["n"]) == (linguagem, n):
                linha[f"erro_l2_{e['campo']}"] = e["l2"]
                linha[f"erro_max_{e['campo']}"] = e["linf"]
                linha[f"erro_rel_{e['campo']}"] = e["l2_rel"]
        linha["referencia_erro"] = "solução analítica em t = 1"
    else:
        linha["referencia_erro"] = "verificação temporal (dt/2 ou dt/4); erro não tabelado nesta linha"
    linha.update(div_max=registro["resumo"]["div_max"], conservacao_massa=f"divergência discreta (div_max)",
                 diagnosticos=f"erro relativo máximo da energia {registro['erro_energia_max']:.3e}")
    difs = [d["dif_rel"] for d in analise["python_fortran"] if d["n"] == n and d["passos"] == p["passos"]]
    linha["dif_python_fortran_rel_max"] = max(difs)
    linha.update(tempo_parede_s=registro["tempo_parede_s"], tempo_inclui=registro["tempo_inclui"],
                 memoria=registro["memoria"], status=registro["status"], observacoes="")
    return linha


def _registro_cf(label, linguagem, n, registro, analise):
    p = registro["parametros"]
    resumo = registro["resumo"]
    rotulo = "fortran" if linguagem.startswith("fortran") else "python"
    n_ref = max(_malhas(label, rotulo))
    versao = registro.get("versao")
    linha = dict(identificador=registro["identificador"],
                 versao=(versao["commit"] + (" + src alterado" if versao["src_alterados"] else ""))
                 if versao else f"reaproveitada: {', '.join(registro['origem'])}",
                 linguagem=rotulo, perfil=p["perfil"] or NA, caso=label,
                 nx=n, ny=n, celulas=n * n, dx=p["lx"] / n, dy=p["ly"] / n, dt=p["dt"], re=p["re"], pe=p["pe"],
                 cfl_max=resumo["cfl_max"], tempo_final=resumo["tempo_final"], passos=p["n_passos"])
    final = [d for d in analise["diferencas"] if (d["caso"], d["linguagem"], d["n"], d["comparacao"])
             == (label, rotulo, n, "referencia") and d["passo"] == p["n_passos"]]
    if linguagem == "fortran_dt2":
        linha["referencia_erro"] = "verificação temporal (dt/2); ver verificacao_temporal"
    elif n == n_ref:
        linha["referencia_erro"] = f"{NA}: malha de referência {n_ref}^2"
    else:
        for d in final:
            linha[f"erro_l2_{d['campo']}"] = d["l2"]
            linha[f"erro_max_{d['campo']}"] = d["linf"]
            linha[f"erro_rel_{d['campo']}"] = d["l2_rel"]
        linha["referencia_erro"] = f"malha {n_ref}^2 restrita (referência numérica, não exata), t final"
    linha.update(div_max=resumo["div_max"], conservacao_massa=resumo["deriva_massa_chi"],
                 diagnosticos=f"deriva das médias u, v: {resumo['deriva_u_mean']:.3e}, {resumo['deriva_v_mean']:.3e}")
    pf = [d for d in analise["python_fortran"] if (d["caso"], d["n"]) == (label, n)]
    linha["dif_python_fortran_rel_max"] = pf[0]["dif_rel_max"] if pf and linguagem != "fortran_dt2" else NA
    tempo = registro["tempo_parede_s"]
    linha.update(tempo_parede_s=NM if tempo is None else tempo, tempo_inclui=registro["tempo_inclui"],
                 memoria=registro["memoria"], status=registro["status"],
                 observacoes=("psi0 = 0,1: hipótese experimental; chi inicial depende da malha (21 colunas)"
                              if label == "caso3_01" else ""))
    return linha


def tabela_execucoes(tg_exec, cf_exec, analise_tg, analise_cf):
    linhas = [_registro_tg(lng, n, f, r, analise_tg) for (lng, n, f), (r, _) in tg_exec.items()]
    linhas += [_registro_cf(label, lng, n, r, analise_cf) for (label, lng, n), (r, _) in cf_exec.items()]
    for label, caso in protocolo.CASOS_FISICOS.items():
        for n in caso["malhas"]:
            if n not in caso["malhas_python"]:
                linhas.append(dict(identificador=NA, linguagem="python", perfil=NA, caso=label, nx=n, ny=n,
                                   celulas=n * n, status="não executada",
                                   observacoes="condição inicial recusada por kh.prepare_case: divergência "
                                               "inicial projetada >= 1e-12 (critério da etapa 9)"))
    colunas = list(dict.fromkeys(c for linha in linhas for c in linha))
    for linha in linhas:
        for c in colunas:
            linha.setdefault(c, NA)
    return linhas, colunas


def _csv(caminho, linhas, colunas=None):
    colunas = colunas or list(dict.fromkeys(c for linha in linhas for c in linha))
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({c: ("" if linha.get(c) is None else linha.get(c)) for c in colunas})


def main():
    from experiments.refinamento.analise.visualiza_refinamento import gerar_figuras

    tg_exec = ctg.executar_todas()
    cf_exec, decisoes = cf.executar_todas()
    analise_tg = analisar_tg(tg_exec)
    analise_cf = analisar_casos(cf_exec, decisoes)
    bloqueio = bloqueio_kelvin_helmholtz()
    linhas, colunas = tabela_execucoes(tg_exec, cf_exec, analise_tg, analise_cf)
    SAIDA.mkdir(parents=True, exist_ok=True)
    _csv(SAIDA / "execucoes_refinamento.csv", linhas, colunas)
    _csv(SAIDA / "taylor_green_erros.csv", analise_tg["erros"])
    _csv(SAIDA / "taylor_green_python_fortran.csv", analise_tg["python_fortran"])
    _csv(SAIDA / "casos_diferencas_malhas.csv", analise_cf["diferencas"])
    _csv(SAIDA / "casos_python_fortran.csv", analise_cf["python_fortran_campos"])
    consolidado = dict(
        protocolo=dict(malhas=protocolo.MALHAS, perfil=protocolo.PERFIL, tg_re=protocolo.TG_RE,
                       tg_passos_base=protocolo.TG_PASSOS_BASE, tg_fatores_dt=protocolo.TG_FATORES_DT,
                       casos=protocolo.CASOS_FISICOS, campos_entre_malhas=protocolo.CAMPOS_ENTRE_MALHAS),
        versao=protocolo.versao_codigo(), decisoes_passo=decisoes, bloqueio_kelvin_helmholtz_128_256=bloqueio,
        taylor_green=dict(fracoes=analise_tg["fracoes"], reproducao=analise_tg["reproducao"],
                          python_fortran_rel_max=max(d["dif_rel"] for d in analise_tg["python_fortran"]),
                          python_fortran_bits_iguais=sum(d["bits_iguais"] for d in analise_tg["python_fortran"]),
                          python_fortran_total=len(analise_tg["python_fortran"])),
        casos=dict(diagnosticos=analise_cf["diagnosticos"], python_fortran=analise_cf["python_fortran"],
                   verificacao_temporal=analise_cf["verificacao_temporal"],
                   reaproveitamento_64=analise_cf["reaproveitamento_64"]),
        arquivos=["execucoes_refinamento.csv", "taylor_green_erros.csv", "taylor_green_python_fortran.csv",
                  "casos_diferencas_malhas.csv", "casos_python_fortran.csv", "execucoes/", "figuras/"],
        observacoes=["Razões log2 entre malhas sucessivas são preliminares; ordens definitivas: etapa 12.",
                     "Tempos de parede preliminares, sem repetição nem isolamento; não são benchmarks.",
                     "Memória não medida."])
    (SAIDA / "refinamento.json").write_text(
        json.dumps(consolidado, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    gerar_figuras(tg_exec, cf_exec, decisoes, analise_tg, analise_cf, SAIDA / "figuras")
    return consolidado


if __name__ == "__main__":
    main()
