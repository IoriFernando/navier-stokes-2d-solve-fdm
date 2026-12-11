"""Auditoria de integridade da etapa 10 (microetapa 10.15).

Só lê arquivos e o histórico Git; não executa simulações nem altera nada fora
de `resultados/auditoria_final/`. Verifica:

1. os 15 módulos de `src/python/`: SHA-256 atual × tabela da 10.1 × conteúdo no
   commit `b2ed867` (baseline da etapa 9);
2. os testes Python que já existiam em `b2ed867`: conteúdo atual idêntico;
3. as evidências da etapa 9: bytes e SHA-256 de cada arquivo do
   `inventario_evidencias.csv` da consolidação;
4. as evidências da etapa 10 já registradas em commit (`experiments/fortran/`,
   `src/fortran/`, `tests/fortran/`): sem modificação em relação a HEAD;
5. os registros técnicos 10.1–10.14 e as pastas de resultados citadas.

Uso: .venv\\Scripts\\python.exe -B -X utf8 -m experiments.fortran.validacao.audita_integridade
"""

import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[3]
BASELINE = "b2ed867"
REGISTRO_10_1 = ROOT / "experiments" / "fortran" / "registros" / "resultado-auditoria-planejamento-10-1.md"
INVENTARIO = ROOT / "experiments" / "solver" / "resultados" / "consolidacao_etapa09" / "inventario_evidencias.csv"
SAIDA = ROOT / "experiments" / "fortran" / "resultados" / "auditoria_final"
REGISTROS = {
    "10.1": "resultado-auditoria-planejamento-10-1.md", "10.2": "resultado-ambiente-precisao-10-2.md",
    "10.3": "resultado-thomas-10-3.md", "10.4": "resultado-grid-10-4.md",
    "10.5": "resultado-operadores-10-5.md", "10.6": "resultado-calor-explicito-10-6.md",
    "10.7": "resultado-adi-calor-implicito-10-7.md", "10.8": "resultado-poisson-fft-10-8.md",
    "10.9": "resultado-projecao-10-9.md", "10.10": "resultado-conveccao-preditor-10-10.md",
    "10.11": "resultado-solver-navier-stokes-10-11.md", "10.12": "resultado-escalar-passivo-10-12.md",
    "10.13": "resultado-taylor-green-10-13.md", "10.14": "resultado-casos-fisicos-10-14.md",
}


def sha256(dados):
    return hashlib.sha256(dados).hexdigest()


def sha256_lf(dados):
    """SHA-256 com fins de linha LF: core.autocrlf=true grava LF no Git e CRLF na árvore."""
    return sha256(dados.replace(b"\r\n", b"\n"))


def git(*argumentos):
    return subprocess.run(["git", *argumentos], cwd=ROOT, capture_output=True, check=True).stdout


def modulos_python():
    tabela = dict(re.findall(r"^\| (\w+\.py) \| ([0-9a-f]{64}) \|$",
                             REGISTRO_10_1.read_text(encoding="utf-8"), flags=re.MULTILINE))
    linhas = []
    for nome, esperado in sorted(tabela.items()):
        atual = sha256((ROOT / "src" / "python" / nome).read_bytes())
        dados = (ROOT / "src" / "python" / nome).read_bytes()
        no_commit = git("show", f"{BASELINE}:src/python/{nome}")
        linhas.append(dict(modulo=nome, sha256_atual=atual, igual_10_1=atual == esperado,
                           igual_b2ed867=sha256_lf(dados) == sha256_lf(no_commit)))
    atuais = sorted(p.name for p in (ROOT / "src" / "python").glob("*.py") if p.name != "__init__.py")
    return dict(total=len(linhas), modulos_na_tabela=len(tabela), modulos_no_diretorio=atuais,
                todos_iguais=len(linhas) == 15 and all(l["igual_10_1"] and l["igual_b2ed867"] for l in linhas),
                linhas=linhas)


def testes_base():
    nomes = git("ls-tree", "--name-only", f"{BASELINE}", "tests/").decode().split()
    nomes = [n for n in nomes if n.endswith(".py")]
    alterados = [n for n in nomes
                 if not (ROOT / n).exists() or sha256_lf((ROOT / n).read_bytes()) != sha256_lf(git("show", f"{BASELINE}:{n}"))]
    novos = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "tests").glob("*.py")
                   if str(p.relative_to(ROOT)).replace("\\", "/") not in nomes)
    return dict(arquivos_base=len(nomes), alterados_ou_ausentes=alterados, novos=novos)


def evidencias_etapa9():
    base = INVENTARIO.parent.parent
    with INVENTARIO.open(encoding="utf-8", newline="") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    # README.md: a nota de 09/12/2026 sobre o zip apagado (linha 35) foi escrita na
    # 10.1, depois do inventário, e entrou no commit b2ed867. Divergência documental.
    explicadas = {"README.md": "nota da 10.1 sobre o zip apagado, posterior ao inventário; igual ao b2ed867"}
    divergentes, ausentes = [], []
    for linha in linhas:
        caminho = base / linha["arquivo"]
        if not caminho.exists():
            ausentes.append(linha["arquivo"])
            continue
        dados = caminho.read_bytes()
        if len(dados) != int(linha["bytes"]) or sha256(dados) != linha["sha256"]:
            divergentes.append(linha["arquivo"])
    alterados_git = git("status", "--porcelain", "--", "experiments/solver").decode().split("\n")
    return dict(arquivos_inventario=len(linhas), ausentes=ausentes, divergentes=divergentes,
                divergentes_explicados={d: explicadas[d] for d in divergentes if d in explicadas},
                divergentes_nao_explicados=[d for d in divergentes if d not in explicadas],
                inventario_sha256=sha256(INVENTARIO.read_bytes()),
                alteracoes_git_experiments_solver=[l for l in alterados_git if l.strip()],
                diff_desde_b2ed867=git("diff", "--name-only", BASELINE, "--", "experiments/solver",
                                       "src/python").decode().split())


def evidencias_etapa10():
    rastreados = git("ls-files", "experiments/fortran", "src/fortran", "tests/fortran").decode().split("\n")
    modificados = git("diff", "--name-only", "HEAD", "--", "experiments/fortran", "src/fortran",
                      "tests/fortran").decode().split()
    registros = {etapa: (ROOT / "experiments" / "fortran" / "registros" / nome).exists()
                 for etapa, nome in REGISTROS.items()}
    return dict(arquivos_em_commit=len([r for r in rastreados if r]), modificados_desde_head=modificados,
                registros_presentes=registros, todos_registros=all(registros.values()))


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    resultado = dict(baseline=BASELINE, head=git("rev-parse", "HEAD").decode().strip(),
                     modulos_python=modulos_python(), testes_python_base=testes_base(),
                     evidencias_etapa9=evidencias_etapa9(), evidencias_etapa10=evidencias_etapa10())
    (SAIDA / "integridade.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n",
                                            encoding="utf-8")
    m, t, e9, e10 = (resultado[k] for k in ("modulos_python", "testes_python_base", "evidencias_etapa9",
                                            "evidencias_etapa10"))
    print(f"módulos Python: {m['total']} na tabela da 10.1; iguais à 10.1 e a {BASELINE}: {m['todos_iguais']}")
    print(f"testes Python da baseline: {t['arquivos_base']}; alterados ou ausentes: {t['alterados_ou_ausentes']}; "
          f"novos: {len(t['novos'])}")
    print(f"evidências da etapa 9: {e9['arquivos_inventario']} arquivos; ausentes {e9['ausentes']}; "
          f"divergentes {e9['divergentes']}; git {e9['alteracoes_git_experiments_solver']}; "
          f"diff desde {BASELINE}: {e9['diff_desde_b2ed867']}")
    print(f"etapa 10: {e10['arquivos_em_commit']} arquivos em commit; modificados desde HEAD: "
          f"{e10['modificados_desde_head']}; registros 10.1–10.14 presentes: {e10['todos_registros']}")
    return resultado


if __name__ == "__main__":
    main()
