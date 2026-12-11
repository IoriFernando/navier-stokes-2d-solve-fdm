"""Erro e convergência a partir das etapas 9, 10 e 11 (microetapas 12.1–12.7).

Lê as execuções gravadas da etapa 11 (`experiments/refinamento/resultados/
execucoes/`) e os CSVs de Taylor–Green das etapas 9 e 10.13. As únicas
execuções novas são as de Taylor–Green em 64^2 com 20, 40 e 80 passos, em
Python e Fortran Release. A etapa 9 não guardou campos, e sem elas a ordem
temporal da pressão alinhada não pode ser medida. Essas execuções ficam em
`experiments/convergencia/resultados/execucoes/`.

Distinções mantidas em todas as tabelas:

- erro contra a solução analítica (Taylor–Green);
- diferença contra a malha mais fina, que é referência numérica e não exata;
- diferença entre malhas sucessivas, base da ordem aparente;
- diferença entre linguagens.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.convergencia.analise.analisa_convergencia
"""

import csv
import json
import math
from pathlib import Path

import numpy as np

from experiments.convergencia.comum import metricas as m
from experiments.fortran.validacao import valida_casos_fisicos as vcf
from experiments.fortran.validacao import valida_taylor_green as vtg
from experiments.refinamento.casos import casos_fisicos as cf
from experiments.refinamento.casos import taylor_green as ctg
from experiments.refinamento.comum import execucoes as exec11
from experiments.refinamento.comum import protocolo
from experiments.refinamento.comum.transferencia import TIPOS, restringir_para
from experiments.solver.comum import passive_scalar_common as psc
from experiments.solver.validacao import valida_taylor_green as tg
from src.python.grid import create_grid

SAIDA = Path(__file__).parents[1] / "resultados"
PASTA_NOVAS = SAIDA / "execucoes"
RESULTADOS_11 = exec11.PASTA.parent
LINGUAGENS = ("python", "fortran")
NORMAS = ("l1", "l2", "linf")
TG_CAMPOS = ("u", "v", "omega", "p_bruta", "p_alinhada")
TG_N_TEMPORAL = 64
TG_PASSOS_TEMPORAIS = (20, 40, 80, 160, 320, 640)
NOVOS_PASSOS = (20, 40, 80)
# Séries espaciais de Taylor–Green: n -> (passos, passos com dt/2 para a pressão alinhada).
SERIES_TG = {
    "protocolo": {n: (protocolo.TG_PASSOS_BASE[n], 2 * protocolo.TG_PASSOS_BASE[n]) for n in protocolo.MALHAS},
    "dt_1_320": {n: (320, 640) for n in protocolo.MALHAS},
    "dt_1_640": {n: (640, 1280 if n == 256 else None) for n in protocolo.MALHAS},
}
# Parâmetros do jato do caso 1 (Danaila et al., eqs. 12.63–12.64): escala da tanh 2 Rj / Pj e
# pico de |omega| = |du/dy| do campo contínuo antes da projeção, (1 + Ax) U0 Pj / (4 Rj).
KH = psc.case1.CONFIG
KH_ESCALA_CAMADA = 2 * KH.rj / KH.pj
KH_PICO_VORTICIDADE = (1 + KH.ax) * KH.u0 * KH.pj / (4 * KH.rj)


# --- Carga dos dados ----------------------------------------------------------

def carregar_tg():
    """Campos finais de Taylor–Green por (linguagem, n, passos), da etapa 11 e das novas execuções."""
    dados = {}
    for (linguagem, n, _), (registro, arrays) in ctg.executar_todas().items():
        dados[(linguagem, n, registro["parametros"]["passos"])] = (registro, arrays)
    for passos in NOVOS_PASSOS:
        for linguagem in LINGUAGENS:
            registro, arrays, _ = ctg.obter(linguagem, TG_N_TEMPORAL, passos, PASTA_NOVAS)
            dados[(linguagem, TG_N_TEMPORAL, passos)] = (registro, arrays)
    return dados


def _grid_tg(n):
    return create_grid(tg.PERIODO, tg.PERIODO, n, n)


# --- 12.1 Auditoria -----------------------------------------------------------

def auditar(tg_dados, cf_dados, decisoes):
    verificacoes = []

    def registrar(item, aprovado, detalhe=""):
        verificacoes.append(dict(item=item, aprovado=bool(aprovado), detalhe=detalhe))

    erros_11 = {}
    with (RESULTADOS_11 / "taylor_green_erros.csv").open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            erros_11[(linha["linguagem"], int(linha["n"]), linha["campo"])] = float(linha["l2"])
    for (linguagem, n, passos), (registro, arrays) in sorted(tg_dados.items()):
        p = registro["parametros"]
        grid = _grid_tg(n)
        rotulo = f"TG {linguagem} {n}^2 {passos} passos"
        registrar(f"{rotulo}: formas (n, n) e malha", all(arrays[c].shape == (n, n) for c in tg.CAMPOS)
                  and (p["nx"], p["ny"]) == (n, n) and abs(p["lx"] / n - grid["dx"]) == 0)
        registrar(f"{rotulo}: dt * passos = 1", abs(p["dt"] * passos - protocolo.TG_TEMPO_FINAL) < 1e-12,
                  f"t_final = {arrays['diagnosticos'][-1, 1]!r}")
        registrar(f"{rotulo}: diagnósticos por passo", arrays["diagnosticos"].shape == (passos + 1, 13))
        # Erros recalculados dos campos guardados = erros gravados na execução.
        exato = tg.solucao_analitica(grid, protocolo.TG_TEMPO_FINAL, protocolo.TG_RE)
        recalculado = tg.erros_l2({c: arrays[c] for c in tg.CAMPOS}, exato, grid)
        registrar(f"{rotulo}: erros L2 recalculados dos campos", all(
            recalculado[c] == registro["erro_l2_final"][c] for c in tg.CAMPOS))
        if passos == protocolo.TG_PASSOS_BASE[n]:
            novo = m.normas(arrays["u"] - exato["u"], exato["u"], grid["dx"], grid["dy"])["l2"]
            antigo = erros_11[(linguagem, n, "u")]
            registrar(f"{rotulo}: L2(u) da etapa 12 = CSV da etapa 11", abs(novo - antigo) <= 1e-14 * antigo,
                      f"{novo!r} x {antigo!r}")
    for (label, linguagem, n), (registro, arrays) in sorted(cf_dados.items()):
        p = registro["parametros"]
        rotulo = f"{label} {linguagem} {n}^2"
        k = {c: i for i, c in enumerate(vcf.REGISTROS)}
        registrar(f"{rotulo}: formas (instantes, n, n)",
                  all(arrays[c].shape == (len(arrays["passos"]), n, n) for c in vcf.CAMPOS))
        registrar(f"{rotulo}: espaçamentos dx = Lx/N, dy = Ly/N",
                  math.isclose(_grid_cf(registro)["dx"], p["lx"] / n) and math.isclose(_grid_cf(registro)["dy"], p["ly"] / n))
        final = arrays["registros"][-1, k["time"]]
        esperado = p["dt"] * p["n_passos"]
        registrar(f"{rotulo}: tempo final = dt * passos", abs(final - esperado) < 1e-12, f"{final!r}")
        registrar(f"{rotulo}: critérios absolutos da etapa 9",
                  registro["resumo"]["div_max"] < 1e-10 and abs(registro["resumo"]["deriva_massa_chi"]) < 1e-10
                  and registro["resumo"]["cfl_dentro_do_alvo"])
    for label, decisao in decisoes.items():
        dts = {cf_dados[(label, lng, n)][0]["parametros"]["dt"]
               for lng in LINGUAGENS for n in _malhas(label, lng)}
        registrar(f"{label}: mesmo dt em todas as malhas e linguagens", len(dts) == 1, repr(dts))
    insuficientes = [
        "Ordem temporal da pressão alinhada: a etapa 9 não guardou campos; executadas 64^2 com 20, 40 e 80 passos.",
        "Kelvin–Helmholtz em Python acima de 64^2: condição inicial recusada (divergência inicial >= 1e-12).",
        "Kelvin–Helmholtz acima de 128^2: recusado também pelo run_case; sem terceira malha fina para 64-128.",
        "chi do dipolo: condição inicial depende da malha (21 colunas); excluído da convergência espacial.",
        "Série de Taylor–Green com dt = 1/640: sem dt/2 abaixo de 256^2; pressão alinhada indisponível nessa série.",
        "Referência temporal da etapa 9 (5120 e 10240 passos): só erros em CSV; sem campos para outras normas.",
    ]
    return dict(verificacoes=verificacoes, aprovadas=sum(v["aprovado"] for v in verificacoes),
                total=len(verificacoes), dados_insuficientes=insuficientes,
                posicoes=dict(u="(x_primary, y_secondary)", v="(x_secondary, y_primary)",
                              p="(x_secondary, y_secondary)", chi="(x_secondary, y_secondary)",
                              omega="(x_primary, y_primary)"),
                malha=("N células independentes por direção = N pontos primários sem duplicação periódica "
                       "= dimensão N dos arrays; x_primary = i dx, x_secondary = (i + 1/2) dx, i = 0..N-1"))


# --- 12.2 e 12.3 Taylor–Green: erros e ordens espaciais ------------------------

def _erros_tg(campos, campos_meio, n):
    grid = _grid_tg(n)
    exato = tg.solucao_analitica(grid, protocolo.TG_TEMPO_FINAL, protocolo.TG_RE)
    numerico = dict(u=campos["u"], v=campos["v"], omega=campos["omega"], p_bruta=campos["p"])
    if campos_meio is not None:
        numerico["p_alinhada"] = 2 * campos_meio["p"] - campos["p"]
    return {c: m.normas(q - exato[c.split("_")[0]], exato[c.split("_")[0]], grid["dx"], grid["dy"],
                        media_nula=c.startswith("p")) for c, q in numerico.items()}


def analisar_espacial_tg(tg_dados):
    erros, ordens, regressoes = [], [], []
    for serie, definicao in SERIES_TG.items():
        for linguagem in LINGUAGENS:
            for n, (passos, meio) in definicao.items():
                campos = tg_dados[(linguagem, n, passos)][1]
                campos_meio = tg_dados[(linguagem, n, meio)][1] if meio else None
                for campo, medida in _erros_tg(campos, campos_meio, n).items():
                    erros.append(dict(serie=serie, linguagem=linguagem, n=n, h=2 * math.pi / n,
                                      dt=1 / passos, campo=campo, **medida))
            for campo in TG_CAMPOS:
                linhas = [e for e in erros if (e["serie"], e["linguagem"], e["campo"]) == (serie, linguagem, campo)]
                if len(linhas) != len(definicao):
                    continue
                h = [e["h"] for e in linhas]
                for norma in NORMAS:
                    valores = [e[norma] for e in linhas]
                    for i, p in enumerate(m.ordens_locais(h, valores)):
                        ordens.append(dict(serie=serie, linguagem=linguagem, campo=campo, norma=norma,
                                           n_grossa=linhas[i]["n"], n_fina=linhas[i + 1]["n"], ordem=p))
                    for inicio in (16, 32, 64):
                        sub = [(hh, vv) for hh, vv, e in zip(h, valores, linhas) if e["n"] >= inicio]
                        reg = m.regressao_loglog([s[0] for s in sub], [s[1] for s in sub])
                        regressoes.append(dict(serie=serie, linguagem=linguagem, campo=campo, norma=norma,
                                               intervalo=f"{inicio}-256", **reg))
    return dict(erros=erros, ordens=ordens, regressoes=regressoes)


# --- 12.4 Convergência temporal -------------------------------------------------

def _csv_temporal(caminho):
    with caminho.open(encoding="utf-8", newline="") as arquivo:
        linhas = [l for l in csv.DictReader(arquivo) if l["caso"] == "B" and l["iteracao"] == l["passos"]]
    return [dict(passos=int(l["passos"]), **{c: float(l[f"erro_temporal_{c}"]) for c in ("u", "v", "p")})
            for l in linhas]


def analisar_temporal(tg_dados):
    resultado = dict(referencia_etapa9=[], autoconvergencia_64=[], tres_niveis=[], ordens=[], regressoes=[])
    # (a) Etapa 9 e 10.13: erro contra referência numérica de 5120/10240 passos em 64^2 (CSV).
    for linguagem, caminho in (("python", tg.CSV), ("fortran", vtg.SAIDA / "taylor_green_release.csv")):
        linhas = _csv_temporal(caminho)
        resultado["referencia_etapa9"].extend(dict(linguagem=linguagem, **l) for l in linhas)
        dt = [1 / l["passos"] for l in linhas]
        for campo, nome in (("u", "u"), ("v", "v"), ("p", "p_bruta")):
            valores = [l[campo] for l in linhas]
            for i, p in enumerate(m.ordens_locais(dt, valores)):
                resultado["ordens"].append(dict(metodo="referencia_etapa9", linguagem=linguagem, campo=nome,
                                                norma="l2", passos_grosso=linhas[i]["passos"],
                                                passos_fino=linhas[i + 1]["passos"], ordem=p))
            resultado["regressoes"].append(dict(metodo="referencia_etapa9", linguagem=linguagem, campo=nome,
                                                norma="l2", **m.regressao_loglog(dt, valores)))
    # (b) Autoconvergência em 64^2: d_k = ||q(dt_k) - q(dt_k / 2)||, mesma malha e mesmo t = 1.
    grid = _grid_tg(TG_N_TEMPORAL)
    for linguagem in LINGUAGENS:
        campos = {p: tg_dados[(linguagem, TG_N_TEMPORAL, p)][1] for p in TG_PASSOS_TEMPORAIS}
        alinhada = {p: 2 * campos[2 * p]["p"] - campos[p]["p"] for p in TG_PASSOS_TEMPORAIS[:-1]}
        series = {c: [(p, campos[p][c], campos[2 * p][c]) for p in TG_PASSOS_TEMPORAIS[:-1]]
                  for c in ("u", "v", "omega")}
        series["p_bruta"] = [(p, campos[p]["p"], campos[2 * p]["p"]) for p in TG_PASSOS_TEMPORAIS[:-1]]
        series["p_alinhada"] = [(p, alinhada[p], alinhada[2 * p]) for p in TG_PASSOS_TEMPORAIS[:-2]]
        for campo, pares in series.items():
            linhas = []
            for passos, grosso, fino in pares:
                medida = m.normas(grosso - fino, fino, grid["dx"], grid["dy"], media_nula=campo.startswith("p"))
                linhas.append(dict(linguagem=linguagem, campo=campo, passos=passos, dt=1 / passos, **medida))
            resultado["autoconvergencia_64"].extend(linhas)
            dt = [l["dt"] for l in linhas]
            for norma in NORMAS:
                valores = [l[norma] for l in linhas]
                for i, p in enumerate(m.ordens_locais(dt, valores)):
                    resultado["ordens"].append(dict(metodo="autoconvergencia_64", linguagem=linguagem,
                                                    campo=campo, norma=norma, passos_grosso=linhas[i]["passos"],
                                                    passos_fino=linhas[i + 1]["passos"], ordem=p))
                resultado["regressoes"].append(dict(metodo="autoconvergencia_64", linguagem=linguagem,
                                                    campo=campo, norma=norma, **m.regressao_loglog(dt, valores)))
    # (c) Três níveis por malha (etapa 11): log2(||q(dt)-q(dt/2)|| / ||q(dt/2)-q(dt/4)||).
    for linguagem in LINGUAGENS:
        for n in protocolo.MALHAS:
            base = protocolo.TG_PASSOS_BASE[n]
            q1, q2, q4 = (tg_dados[(linguagem, n, base * f)][1] for f in (1, 2, 4))
            g = _grid_tg(n)
            for campo, chave in (("u", "u"), ("v", "v"), ("omega", "omega"), ("p_bruta", "p")):
                media = campo == "p_bruta"
                d1 = m.normas(q1[chave] - q2[chave], q2[chave], g["dx"], g["dy"], media)["l2"]
                d2 = m.normas(q2[chave] - q4[chave], q4[chave], g["dx"], g["dy"], media)["l2"]
                resultado["tres_niveis"].append(dict(linguagem=linguagem, n=n, passos=base, campo=campo,
                                                     d_dt=d1, d_dt2=d2, ordem=m.ordem_local(d1, d2, 2.0, 1.0)))
    return resultado


# --- 12.5 Casos físicos --------------------------------------------------------

def _malhas(label, linguagem):
    caso = protocolo.CASOS_FISICOS[label]
    return caso["malhas_python"] if linguagem == "python" else caso["malhas"]


def _grid_cf(registro):
    p = registro["parametros"]
    return create_grid(p["lx"], p["ly"], p["nx"], p["ny"])


def analisar_casos(cf_dados, decisoes):
    diferencas, ordens, regressoes, escalares, ordens_escalares, kh = [], [], [], [], [], []
    k = {c: i for i, c in enumerate(vcf.REGISTROS)}
    for label in decisoes:
        campos_malhas = protocolo.CAMPOS_ENTRE_MALHAS[label]
        for linguagem in LINGUAGENS:
            malhas = _malhas(label, linguagem)
            dados = {n: cf_dados[(label, linguagem, n)] for n in malhas}
            n_ref = max(malhas)
            for n in malhas[:-1]:
                registro, arrays = dados[n]
                grid = _grid_cf(registro)
                for i, passo in enumerate(arrays["passos"]):
                    for campo in campos_malhas:
                        for tipo, outra in (("sucessiva", 2 * n), ("contra_mais_fina", n_ref)):
                            if tipo == "contra_mais_fina" and outra == 2 * n:
                                continue
                            ref = restringir_para(dados[outra][1][campo][i], TIPOS[campo], n)
                            medida = m.normas(arrays[campo][i] - ref, ref, grid["dx"], grid["dy"],
                                              media_nula=campo == "p")
                            diferencas.append(dict(caso=label, linguagem=linguagem, tipo=tipo, n=n,
                                                   n_comparada=outra, h=grid["dy"], passo=int(passo),
                                                   tempo=float(arrays["tempos"][i]), campo=campo, **medida))
            final = int(dados[n_ref][1]["passos"][-1])
            for campo in campos_malhas:
                linhas = sorted((d for d in diferencas if (d["caso"], d["linguagem"], d["tipo"], d["campo"], d["passo"])
                                 == (label, linguagem, "sucessiva", campo, final)), key=lambda d: d["n"])
                h = [d["h"] for d in linhas]
                for norma in NORMAS:
                    valores = [d[norma] for d in linhas]
                    for i, p in enumerate(m.ordens_locais(h, valores)):
                        ordens.append(dict(caso=label, linguagem=linguagem, campo=campo, norma=norma,
                                           malhas=f"{linhas[i]['n']}-{linhas[i]['n_comparada']}-{linhas[i + 1]['n_comparada']}",
                                           ordem_aparente=p))
                    regressoes.append(dict(caso=label, linguagem=linguagem, campo=campo, norma=norma,
                                           intervalo=f"{malhas[0]}-{n_ref}", **m.regressao_loglog(h, valores)))
            # Grandezas integrais e núcleos no instante final.
            for n in malhas:
                registro, arrays = dados[n]
                final_reg = arrays["registros"][-1]
                linha = dict(caso=label, linguagem=linguagem, n=n,
                             energia=float(final_reg[k["kinetic_energy"]]), enstrofia=float(final_reg[k["enstrophy"]]))
                if "chi" in campos_malhas:
                    linha["variancia_chi"] = float(final_reg[k["chi_variance"]])
                if psc.CASES[label][1] == 3:
                    grid = _grid_cf(registro)
                    anterior = None
                    for omega in arrays["omega"]:
                        anterior = psc.case3.core_positions(omega, grid, anterior)
                    linha.update(x_dipolo=anterior["x_dipole"], y_dipolo=anterior["y_dipole"], dx=grid["dx"])
                escalares.append(linha)
            sub = [e for e in escalares if (e["caso"], e["linguagem"]) == (label, linguagem)]
            for chave in ("energia", "enstrofia", "variancia_chi", "x_dipolo"):
                if chave not in sub[0]:
                    continue
                for a, b, c in zip(sub, sub[1:], sub[2:]):
                    ordens_escalares.append(dict(caso=label, linguagem=linguagem, grandeza=chave,
                                                 malhas=f"{a['n']}-{b['n']}-{c['n']}",
                                                 valores=[a[chave], b[chave], c[chave]],
                                                 **m.ordem_aparente(a[chave], b[chave], c[chave])))
    # Kelvin–Helmholtz: resolução da camada de cisalhamento e extremos de chi na trajetória.
    for linguagem in LINGUAGENS:
        for n in _malhas("caso1", linguagem):
            registro, arrays = cf_dados[("caso1", linguagem, n)]
            grid = _grid_cf(registro)
            reg = arrays["registros"]
            kh.append(dict(linguagem=linguagem, n=n, dy=grid["dy"],
                           celulas_por_escala_da_camada=KH_ESCALA_CAMADA / grid["dy"],
                           reynolds_celula=KH.u0 * grid["dy"] * KH.re,
                           peclet_celula=KH.u0 * grid["dy"] * psc.PE,
                           omega_max_t0=float(np.max(np.abs(arrays["omega"][0]))),
                           omega_pico_continuo=KH_PICO_VORTICIDADE,
                           chi_min_trajetoria=float(np.min(reg[:, k["chi_minimum"]])),
                           chi_max_trajetoria=float(np.max(reg[:, k["chi_maximum"]])),
                           chi_abaixo_max=float(np.max(reg[:, k["chi_below_initial"]])),
                           chi_acima_max=float(np.max(reg[:, k["chi_above_initial"]])),
                           somente_fortran=n not in protocolo.CASOS_FISICOS["caso1"]["malhas_python"]))
    series_kh = [dict(n=n, tempo=cf_dados[("caso1", "fortran", n)][1]["registros"][:, k["time"]],
                      chi_min=cf_dados[("caso1", "fortran", n)][1]["registros"][:, k["chi_minimum"]])
                 for n in _malhas("caso1", "fortran")]
    return dict(diferencas=diferencas, ordens=ordens, regressoes=regressoes, escalares=escalares,
                ordens_escalares=ordens_escalares, kelvin_helmholtz=kh, series_kh=series_kh)


# --- 12.6 Python × Fortran -----------------------------------------------------

def analisar_equivalencia(espacial, temporal, casos):
    tg_erros, tg_ordens, casos_dif = [], [], []
    for e in (e for e in espacial["erros"] if e["linguagem"] == "fortran"):
        p = next(x for x in espacial["erros"] if x["linguagem"] == "python"
                 and (x["serie"], x["n"], x["campo"]) == (e["serie"], e["n"], e["campo"]))
        tg_erros.append(dict(serie=e["serie"], n=e["n"], campo=e["campo"],
                             **{f"dif_rel_{k}": abs(e[k] - p[k]) / p[k] for k in NORMAS},
                             erro_rel_l2=p["l2_rel"]))
    for grupo, chave in ((espacial["ordens"], ("serie", "campo", "norma", "n_grossa")),
                         (temporal["ordens"], ("metodo", "campo", "norma", "passos_grosso"))):
        for o in (o for o in grupo if o["linguagem"] == "fortran" and o["ordem"] is not None):
            p = next(x for x in grupo if x["linguagem"] == "python" and all(x[c] == o[c] for c in chave))
            tg_ordens.append(dict(origem="espacial" if "serie" in o else "temporal",
                                  **{c: o[c] for c in chave}, dif_abs=abs(o["ordem"] - p["ordem"])))
    for d in (d for d in casos["diferencas"] if d["linguagem"] == "fortran"):
        p = [x for x in casos["diferencas"] if x["linguagem"] == "python"
             and all(x[c] == d[c] for c in ("caso", "tipo", "n", "n_comparada", "passo", "campo"))]
        if p:
            casos_dif.append(dict(caso=d["caso"], tipo=d["tipo"], n=d["n"], n_comparada=d["n_comparada"],
                                  passo=d["passo"], campo=d["campo"], l2_fortran=d["l2"], l2_python=p[0]["l2"],
                                  dif_rel_l2=(abs(d["l2"] - p[0]["l2"]) / p[0]["l2"] if p[0]["l2"] > 0
                                              else (0.0 if d["l2"] == 0 else None))))
    campos_11 = []
    with (RESULTADOS_11 / "taylor_green_python_fortran.csv").open(encoding="utf-8", newline="") as arquivo:
        campos_11 = [dict(n=int(l["n"]), passos=int(l["passos"]), campo=l["campo"], dif_rel=float(l["dif_rel"]),
                          bits_iguais=l["bits_iguais"] == "True") for l in csv.DictReader(arquivo)]
    consolidado_11 = json.loads((RESULTADOS_11 / "refinamento.json").read_text(encoding="utf-8"))
    # Escala: maior diferença relativa entre linguagens / menor erro relativo de discretização.
    por_n = []
    for n in protocolo.MALHAS:
        dif = max(c["dif_rel"] for c in campos_11 if c["n"] == n)
        erro = min(e["l2_rel"] for e in espacial["erros"] if e["serie"] == "protocolo" and e["n"] == n
                   and e["campo"] in ("u", "v", "omega", "p_alinhada"))
        por_n.append(dict(n=n, dif_rel_campos_max=dif, erro_rel_l2_min=erro, razao=dif / erro))
    return dict(tg_erros=tg_erros, tg_ordens=tg_ordens, casos_diferencas=casos_dif, tg_campos_etapa11=campos_11,
                casos_etapa11=consolidado_11["casos"]["python_fortran"], escala_tg=por_n)


# --- Saídas --------------------------------------------------------------------

def _csv(caminho, linhas):
    colunas = list(dict.fromkeys(c for linha in linhas for c in linha))
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=colunas)
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow({c: ("" if linha.get(c) is None else linha.get(c)) for c in colunas})


def main():
    from experiments.convergencia.analise.tabelas_convergencia import gerar_tabelas
    from experiments.convergencia.analise.visualiza_convergencia import gerar_figuras

    tg_dados = carregar_tg()
    cf_dados, decisoes = cf.executar_todas()
    auditoria = auditar(tg_dados, cf_dados, decisoes)
    print(f"Auditoria: {auditoria['aprovadas']}/{auditoria['total']} verificações aprovadas.", flush=True)
    espacial = analisar_espacial_tg(tg_dados)
    temporal = analisar_temporal(tg_dados)
    casos = analisar_casos(cf_dados, decisoes)
    equivalencia = analisar_equivalencia(espacial, temporal, casos)
    consolidado_11 = json.loads((RESULTADOS_11 / "refinamento.json").read_text(encoding="utf-8"))
    contribuicao = dict(taylor_green=consolidado_11["taylor_green"]["fracoes"],
                        casos=consolidado_11["casos"]["verificacao_temporal"],
                        casos_64_etapa9=consolidado_11["casos"]["reaproveitamento_64"])
    SAIDA.mkdir(parents=True, exist_ok=True)
    _csv(SAIDA / "auditoria.csv", auditoria["verificacoes"])
    _csv(SAIDA / "tg_erros.csv", espacial["erros"])
    _csv(SAIDA / "tg_ordens_espaciais.csv", espacial["ordens"])
    _csv(SAIDA / "tg_regressoes_espaciais.csv", espacial["regressoes"])
    _csv(SAIDA / "tg_temporal_autoconvergencia.csv", temporal["autoconvergencia_64"])
    _csv(SAIDA / "tg_ordens_temporais.csv", temporal["ordens"])
    _csv(SAIDA / "tg_regressoes_temporais.csv", temporal["regressoes"])
    _csv(SAIDA / "tg_temporal_tres_niveis.csv", temporal["tres_niveis"])
    _csv(SAIDA / "casos_diferencas.csv", casos["diferencas"])
    _csv(SAIDA / "casos_ordens_aparentes.csv", casos["ordens"])
    _csv(SAIDA / "casos_regressoes.csv", casos["regressoes"])
    _csv(SAIDA / "casos_escalares.csv", casos["escalares"])
    _csv(SAIDA / "casos_ordens_escalares.csv", casos["ordens_escalares"])
    _csv(SAIDA / "kelvin_helmholtz_resolucao.csv", casos["kelvin_helmholtz"])
    _csv(SAIDA / "python_fortran_erros_ordens.csv",
         [dict(registro="tg_erro", **l) for l in equivalencia["tg_erros"]]
         + [dict(registro="ordem", **l) for l in equivalencia["tg_ordens"]]
         + [dict(registro="caso_diferenca", **l) for l in equivalencia["casos_diferencas"]])
    consolidado = dict(auditoria=auditoria, espacial=dict(regressoes=espacial["regressoes"], ordens=espacial["ordens"]),
                       temporal=dict(ordens=temporal["ordens"], regressoes=temporal["regressoes"],
                                     tres_niveis=temporal["tres_niveis"],
                                     referencia_etapa9=temporal["referencia_etapa9"]),
                       casos=dict(ordens=casos["ordens"], regressoes=casos["regressoes"], escalares=casos["escalares"],
                                  ordens_escalares=casos["ordens_escalares"], kelvin_helmholtz=casos["kelvin_helmholtz"]),
                       equivalencia=dict(escala_tg=equivalencia["escala_tg"], casos_etapa11=equivalencia["casos_etapa11"],
                                         tg_erros_dif_max={k: max(l[f"dif_rel_{k}"] for l in equivalencia["tg_erros"])
                                                           for k in NORMAS},
                                         tg_ordens_dif_max=max(l["dif_abs"] for l in equivalencia["tg_ordens"]),
                                         casos_dif_l2_max=max(l["dif_rel_l2"] for l in equivalencia["casos_diferencas"]
                                                              if l["dif_rel_l2"] is not None),
                                         tg_campos_bits_iguais=sum(c["bits_iguais"] for c in equivalencia["tg_campos_etapa11"]),
                                         tg_campos_total=len(equivalencia["tg_campos_etapa11"])),
                       contribuicao_temporal=contribuicao,
                       fontes=["experiments/refinamento/resultados/", str(tg.CSV.relative_to(protocolo.ponte.ROOT)),
                               "experiments/fortran/resultados/taylor_green/taylor_green_release.csv"],
                       observacoes=["G da 10.1 calibrado em 64^2; limites em outras malhas são estimativas não recalibradas.",
                                    "Sem extrapolação de Richardson ou GCI (justificativa no registro 12.5)."])
    (SAIDA / "convergencia.json").write_text(json.dumps(consolidado, ensure_ascii=False, indent=2, default=float) + "\n",
                                             encoding="utf-8")
    gerar_tabelas(consolidado, espacial, temporal, casos, equivalencia, SAIDA / "tabelas_resultados.md")
    gerar_figuras(espacial, temporal, casos, equivalencia, contribuicao, SAIDA / "figuras")
    return consolidado


if __name__ == "__main__":
    main()
